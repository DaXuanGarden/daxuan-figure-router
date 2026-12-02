#!/usr/bin/env python3
"""Pinned GitHub archive transport for the existing verified file installer.

No GitHub API quota, credentials, extraction or source execution. ZIP contents
remain in memory; the installer verifies identity, declared SHA-256, Git blob
hashes and licence-file presence before publishing a new directory.
"""
from __future__ import annotations

import hashlib
import io
import json
import stat
import threading
import urllib.parse
import urllib.request
import zipfile
import zlib

import skill_bundle as bundle


class ArchiveRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        value = urllib.parse.urlsplit(newurl)
        if value.scheme != 'https' or value.hostname != 'codeload.github.com' or value.username or value.password:
            raise bundle.BundleError('unsafe_redirect', 'Pinned archives must remain on GitHub codeload HTTPS')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class PinnedArchiveTransport:
    def __init__(self, timeout=15, max_archive_bytes=64 * 1024 * 1024, fetch_archive=None):
        self.timeout = timeout
        self.max_archive_bytes = max_archive_bytes
        self.fetch_archive = fetch_archive or self._download
        self.archives = {}
        self.attempt_count = 0
        self.receipts = []
        self.lock = threading.Lock()

    def _download(self, repository, ref):
        url = f'https://codeload.github.com/{repository}/zip/{ref}'
        request = urllib.request.Request(url, headers={'User-Agent': 'daxuan-figure-router/pinned-bootstrap'})
        try:
            with urllib.request.build_opener(ArchiveRedirect()).open(request, timeout=self.timeout) as response:
                result = response.read(self.max_archive_bytes + 1)
        except (OSError, ValueError) as exc:
            raise bundle.BundleError('download_failed', 'Could not retrieve the pinned GitHub archive', attempts=1) from exc
        if len(result) > self.max_archive_bytes:
            raise bundle.BundleError('download_limit', 'Pinned archive exceeds the compressed-byte budget')
        return result

    def _get(self, repository, ref):
        if not bundle.REPOSITORY.fullmatch(repository) or not bundle.HEX40.fullmatch(ref):
            raise bundle.BundleError('unpinned_source', 'Archive source must be owner/repo plus an immutable commit')
        key = (repository, ref)
        with self.lock:
            if key in self.archives:
                return self.archives[key]
            self.attempt_count += 1
            data = self.fetch_archive(repository, ref)
            if not isinstance(data, bytes) or len(data) > self.max_archive_bytes:
                raise bundle.BundleError('download_limit', 'Invalid or oversized pinned archive')
            try:
                z = zipfile.ZipFile(io.BytesIO(data))
                entries = z.infolist()
                if len(entries) > bundle.MAX_TREE_ENTRIES:
                    raise bundle.BundleError('download_limit', 'Archive has too many members')
                if sum(x.file_size for x in entries) > bundle.MAX_BUNDLE_BYTES:
                    raise bundle.BundleError('download_limit', 'Archive expansion exceeds the byte budget')
                files, tree, roots = {}, [], set()
                for info in entries:
                    root, separator, path = info.filename.partition('/')
                    roots.add(root)
                    if not root.endswith('-' + ref) or not separator:
                        raise bundle.BundleError('unpinned_source', 'Archive root does not match the requested commit')
                    if not path or info.is_dir():
                        continue
                    bundle.repository_path(path)
                    if path in files or info.flag_bits & 1:
                        raise bundle.BundleError('invalid_archive', 'Duplicate or encrypted archive member')
                    if info.file_size > bundle.MAX_FILE_BYTES:
                        raise bundle.BundleError('download_limit', 'Archive member exceeds the byte budget')
                    mode = info.external_attr >> 16
                    is_link = stat.S_ISLNK(mode)
                    content = z.read(info)
                    files[path] = content
                    tree.append({'path': path, 'type': 'blob', 'mode': '120000' if is_link else '100755' if mode & 0o111 else '100644',
                                 'size': len(content), 'sha': bundle.git_blob(content)})
                if len(roots) != 1:
                    raise bundle.BundleError('invalid_archive', 'Archive has multiple roots')
            except (zipfile.BadZipFile, RuntimeError, EOFError, zlib.error, NotImplementedError) as exc:
                raise bundle.BundleError('invalid_archive', 'Pinned archive is corrupt or unsupported') from exc
            result = {'files': files, 'tree': tree}
            self.archives[key] = result
            self.receipts.append({'repository': repository, 'ref': ref, 'archive_sha256': hashlib.sha256(data).hexdigest(),
                                  'files': len(files), 'transport': 'pinned_github_codeload_archive'})
            return result

    def fetch(self, url, limit):
        value = urllib.parse.urlsplit(url)
        if value.scheme != 'https' or value.username or value.password or value.fragment or value.port:
            raise bundle.BundleError('unsupported_source', 'Only pinned public GitHub URLs are supported')
        parts = value.path.strip('/').split('/')
        if value.hostname == 'api.github.com' and len(parts) == 6 and parts[0] == 'repos' and parts[3:5] == ['git', 'trees']:
            repository, ref = '/'.join(parts[1:3]), parts[5]
            result = self._get(repository, ref)
            content = json.dumps({'truncated': False, 'tree': result['tree']}).encode()
        elif value.hostname == 'raw.githubusercontent.com' and len(parts) >= 4:
            if value.query:
                raise bundle.BundleError('unsupported_source', 'Raw source URL must not have a query')
            repository, ref = '/'.join(parts[:2]), parts[2]
            path = urllib.parse.unquote('/'.join(parts[3:]))
            bundle.repository_path(path)
            result = self._get(repository, ref)
            if path not in result['files']:
                raise bundle.BundleError('missing_source', 'Requested file is absent from the pinned archive')
            content = result['files'][path]
        else:
            raise bundle.BundleError('unsupported_source', 'Unexpected archive-adapter URL')
        if len(content) > limit:
            raise bundle.BundleError('download_limit', 'Archive-adapter response exceeds the requested limit')
        return content


class PortableSourceTransport:
    """Use small pinned trees/files; fall back to bounded ZIPs on API failure.

    A monorepository can contain gigabytes of unrelated data. API-first avoids
    downloading all of it to install one small Skill. No fallback relaxes size,
    source identity, path, licence or content-hash checks.
    """
    def __init__(self, primary=None, archive=None):
        self.primary = primary or bundle.GitHubTransport(timeout=12, max_attempts=1)
        self.archive = archive or PinnedArchiveTransport(timeout=12)
        self.archive_sources = set()
        self.failed_archive_sources = {}
        self.fallbacks = []

    @property
    def attempt_count(self):
        return self.primary.attempt_count + self.archive.attempt_count

    @property
    def receipts(self):
        return self.archive.receipts

    def fetch(self, url, limit):
        value = urllib.parse.urlsplit(url)
        parts = value.path.strip('/').split('/')
        tree = value.hostname == 'api.github.com' and len(parts) == 6 and parts[0] == 'repos' and parts[3:5] == ['git', 'trees']
        raw = value.hostname == 'raw.githubusercontent.com' and len(parts) >= 4
        key = ('/'.join(parts[1:3]), parts[5]) if tree else (('/'.join(parts[:2]), parts[2]) if raw else None)
        if key in self.archive_sources:
            return self.archive.fetch(url, limit)
        if key in self.failed_archive_sources:
            raise self.failed_archive_sources[key]
        try:
            return self.primary.fetch(url, limit)
        except bundle.BundleError as exc:
            if not tree or exc.code != 'download_failed':
                raise
            try:
                content = self.archive.fetch(url, limit)
            except bundle.BundleError as fallback:
                self.failed_archive_sources[key] = fallback
                raise fallback from exc
            self.archive_sources.add(key)
            self.fallbacks.append({'repository': key[0], 'ref': key[1], 'reason': exc.code})
            return content
