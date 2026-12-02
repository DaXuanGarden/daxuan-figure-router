"""Pinned ZIP transport and installer integration; all downloads are byte fixtures."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib
import io
import json
from pathlib import Path
import stat
import struct
import sys
import unittest
from unittest import mock
import urllib.request
import warnings
import zipfile


HERE = Path(__file__).resolve().parent
with mock.patch.object(sys, "path", [str(HERE.parent / "scripts"), str(HERE), *sys.path]):
    archive = importlib.import_module("pinned_archive")
    fixtures = importlib.import_module("test_skill_bundle")

bundle = archive.bundle
REF = fixtures.REF
REPO = fixtures.REPO
ROOT = "figures-" + REF


def archive_bytes(members, *, compression=zipfile.ZIP_STORED):
    """Members are (archive path, bytes[, UNIX mode]); no extraction occurs."""
    output = io.BytesIO()
    with warnings.catch_warnings(), zipfile.ZipFile(output, "w", compression=compression) as z:
        warnings.simplefilter("ignore", UserWarning)  # Deliberate duplicate adversarial members.
        for member in members:
            path, content, *mode = member
            info = zipfile.ZipInfo(path)
            info.create_system = 3
            info.compress_type = compression
            info.external_attr = (mode[0] if mode else stat.S_IFREG | 0o644) << 16
            z.writestr(info, content)
    return output.getvalue()


def raw_url(path, ref=REF, repository=REPO):
    return f"https://raw.githubusercontent.com/{repository}/{ref}/{path}"


def tree_url(ref=REF, repository=REPO):
    return f"https://api.github.com/repos/{repository}/git/trees/{ref}?recursive=1"


class PinnedArchiveTests(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch("urllib.request.OpenerDirector.open", side_effect=AssertionError("network forbidden"))
        self.network = patcher.start()
        self.addCleanup(patcher.stop)

    def transport(self, members=None, **options):
        data = archive_bytes(members or [(ROOT + "/SKILL.md", fixtures.source_text("alpha"))])
        fetch = mock.Mock(return_value=data)
        return archive.PinnedArchiveTransport(fetch_archive=fetch, **options), fetch, data

    def assert_rejected(self, data, code=None, **options):
        fetch = mock.Mock(return_value=data)
        transport = archive.PinnedArchiveTransport(fetch_archive=fetch, **options)
        with self.assertRaises(bundle.BundleError) as error:
            transport.fetch(tree_url(), 1_000_000)
        if code:
            self.assertEqual(error.exception.code, code)
        self.assertEqual(transport.archives, {})
        self.assertEqual(transport.receipts, [])
        return error.exception

    def test_tree_and_raw_files_retain_exact_binary_bytes_and_git_blob_hashes(self):
        files = {"SKILL.md": fixtures.source_text("alpha"), "data/binary.dat": b"\x00\xff\r\n\x80", "draw.py": b"raise RuntimeError('must never execute')\n"}
        transport, fetch, data = self.transport([(ROOT + "/", b"", stat.S_IFDIR | 0o755),
                                                *[(ROOT + "/" + path, content, stat.S_IFREG | (0o755 if path == "draw.py" else 0o644)) for path, content in files.items()]])
        tree = json.loads(transport.fetch(tree_url(), 1_000_000))
        self.assertFalse(tree["truncated"])
        self.assertEqual(len(tree["tree"]), len(files))
        for node in tree["tree"]:
            content = files[node["path"]]
            expected = hashlib.sha1(b"blob " + str(len(content)).encode() + b"\0" + content).hexdigest()
            self.assertEqual(node["sha"], expected)
            self.assertEqual(node["size"], len(content))
            self.assertEqual(node["mode"], "100755" if node["path"] == "draw.py" else "100644")
            self.assertEqual(transport.fetch(raw_url(node["path"]), len(content)), content)
        fetch.assert_called_once_with(REPO, REF)
        self.assertEqual(transport.attempt_count, 1)
        self.assertEqual(transport.receipts[0]["archive_sha256"], hashlib.sha256(data).hexdigest())
        self.assertEqual(transport.receipts[0]["ref"], REF)
        self.network.assert_not_called()

    def test_same_repository_and_commit_are_cached_across_concurrent_requests(self):
        transport, fetch, _ = self.transport()
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda _: transport.fetch(raw_url("SKILL.md"), 1024), range(16)))
        self.assertEqual(results, [fixtures.source_text("alpha")] * 16)
        fetch.assert_called_once_with(REPO, REF)
        self.assertEqual(len(transport.receipts), 1)

    def test_cache_is_keyed_by_both_repository_and_commit(self):
        other_ref = "b" * 40
        def fetch(repository, ref):
            return archive_bytes([(repository.split("/")[1] + "-" + ref + "/SKILL.md", fixtures.source_text(repository.replace("/", "-")))])
        download = mock.Mock(side_effect=fetch)
        transport = archive.PinnedArchiveTransport(fetch_archive=download)
        for repository, ref in [(REPO, REF), (REPO, other_ref), ("other/repo", REF), (REPO, REF)]:
            transport.fetch(tree_url(ref, repository), 10_000)
        self.assertEqual(download.call_count, 3)
        self.assertEqual(len(transport.archives), 3)

    def test_mutable_refs_invalid_repositories_and_unsupported_hosts_stay_offline(self):
        transport, fetch, _ = self.transport()
        for url in (tree_url("main"), raw_url("SKILL.md", "v1.0"), tree_url(repository="bad owner/repo"),
                    "http://raw.githubusercontent.com/example/figures/" + REF + "/SKILL.md",
                    "https://user:password@raw.githubusercontent.com/example/figures/" + REF + "/SKILL.md",
                    "https://example.test/example/figures/" + REF + "/SKILL.md"):
            with self.subTest(url=url), self.assertRaises(bundle.BundleError):
                transport.fetch(url, 1000)
        fetch.assert_not_called()
        self.assertEqual(transport.attempt_count, 0)

    def test_archive_root_must_use_exact_requested_commit(self):
        for root in ("figures-main", "figures-" + "b" * 40, "figures-" + REF + "-extra"):
            with self.subTest(root=root):
                self.assert_rejected(archive_bytes([(root + "/SKILL.md", b"x")]), "unpinned_source")
        self.assert_rejected(archive_bytes([("SKILL.md", b"x")]), "unpinned_source")

    def test_multiple_commit_matching_roots_and_duplicate_files_are_rejected(self):
        self.assert_rejected(archive_bytes([(ROOT + "/SKILL.md", b"x"), ("other-" + REF + "/different.txt", b"y")]), "invalid_archive")
        self.assert_rejected(archive_bytes([(ROOT + "/SKILL.md", b"x"), (ROOT + "/SKILL.md", b"y")]), "invalid_archive")

    def test_archive_traversal_absolute_and_backslash_paths_are_rejected(self):
        for path in ("../escape", "nested/../../escape", "/absolute", "nested/./file", "nested\\file"):
            with self.subTest(path=path):
                self.assert_rejected(archive_bytes([(ROOT + "/" + path, b"untrusted")]))

    def test_corrupt_zip_is_a_structured_failure(self):
        self.assert_rejected(b"not a ZIP archive", "invalid_archive")
        valid = archive_bytes([(ROOT + "/SKILL.md", b"x")])
        self.assert_rejected(valid[:20], "invalid_archive")

    def test_malformed_compressed_members_are_structured_rejections(self):
        valid = archive_bytes([(ROOT + "/SKILL.md", b"compress me" * 20)], compression=zipfile.ZIP_DEFLATED)
        payload_offset = 30 + struct.unpack_from("<H", valid, 26)[0] + struct.unpack_from("<H", valid, 28)[0]
        invalid_deflate = bytearray(valid)
        invalid_deflate[payload_offset] = 0x07  # BFINAL=1, reserved/invalid BTYPE=3.
        unsupported_method = bytearray(valid)
        struct.pack_into("<H", unsupported_method, 8, 99)
        central = unsupported_method.index(b"PK\x01\x02")
        struct.pack_into("<H", unsupported_method, central + 10, 99)
        for mutation in (invalid_deflate, unsupported_method):
            with self.subTest(mutation="deflate" if mutation is invalid_deflate else "compression-method"):
                self.assert_rejected(bytes(mutation), "invalid_archive")

    def test_encrypted_member_is_rejected_before_decompression(self):
        data = bytearray(archive_bytes([(ROOT + "/SKILL.md", b"x")]))
        struct.pack_into("<H", data, 6, 1)
        struct.pack_into("<H", data, data.index(b"PK\x01\x02") + 8, 1)
        self.assert_rejected(bytes(data), "invalid_archive")

    def test_compressed_expanded_member_and_entry_budgets_are_enforced(self):
        data = archive_bytes([(ROOT + "/SKILL.md", b"abc"), (ROOT + "/another", b"de")])
        self.assert_rejected(data, "download_limit", max_archive_bytes=len(data) - 1)
        for constant, budget in (("MAX_BUNDLE_BYTES", 4), ("MAX_FILE_BYTES", 2), ("MAX_TREE_ENTRIES", 1)):
            with self.subTest(constant=constant), mock.patch.object(bundle, constant, budget):
                self.assert_rejected(data, "download_limit")
        self.assert_rejected("not bytes", "download_limit")

    def test_response_budget_and_missing_raw_file_are_not_false_successes(self):
        transport, _, _ = self.transport()
        for url, limit, code in ((tree_url(), 1, "download_limit"),
                                 (raw_url("SKILL.md"), 1, "download_limit"),
                                 (raw_url("absent.txt"), 1000, "missing_source")):
            with self.subTest(url=url), self.assertRaises(bundle.BundleError) as error:
                transport.fetch(url, limit)
            self.assertEqual(error.exception.code, code)

    def test_download_is_bounded_and_uses_only_codeload_https(self):
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = b"zip"
        opener = mock.Mock()
        opener.open.return_value = response
        transport = archive.PinnedArchiveTransport(timeout=2, max_archive_bytes=10)
        with mock.patch.object(archive.urllib.request, "build_opener", return_value=opener):
            self.assertEqual(transport._download(REPO, REF), b"zip")
        request = opener.open.call_args.args[0]
        self.assertEqual(request.full_url, f"https://codeload.github.com/{REPO}/zip/{REF}")
        self.assertEqual(opener.open.call_args.kwargs["timeout"], 2)
        response.__enter__.return_value.read.assert_called_once_with(11)
        response.__enter__.return_value.read.return_value = b"x" * 11
        with mock.patch.object(archive.urllib.request, "build_opener", return_value=opener), self.assertRaises(bundle.BundleError) as error:
            transport._download(REPO, REF)
        self.assertEqual(error.exception.code, "download_limit")

    def test_redirect_rejects_host_scheme_and_credentials_without_network(self):
        handler = archive.ArchiveRedirect()
        request = urllib.request.Request(f"https://codeload.github.com/{REPO}/zip/{REF}")
        for destination in ("https://evil.test/archive.zip", "http://codeload.github.com/archive", "https://user:password@codeload.github.com/archive"):
            with self.subTest(destination=destination), self.assertRaises(bundle.BundleError) as error:
                handler.redirect_request(request, None, 302, "Found", {}, destination)
            self.assertEqual(error.exception.code, "unsafe_redirect")
        self.network.assert_not_called()


class PortableSourceTransportTests(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch("urllib.request.OpenerDirector.open", side_effect=AssertionError("network forbidden"))
        self.network = patcher.start()
        self.addCleanup(patcher.stop)

    def test_api_success_never_downloads_a_whole_archive(self):
        content = fixtures.source_text("alpha")
        primary = mock.Mock(attempt_count=2)
        primary.fetch.side_effect = [b'{"truncated": false, "tree": []}', content]
        fallback = mock.Mock(attempt_count=0, receipts=[])
        fallback.fetch.side_effect = AssertionError("API success must not fetch ZIP")
        transport = archive.PortableSourceTransport(primary=primary, archive=fallback)
        self.assertEqual(transport.fetch(tree_url(), 1000), b'{"truncated": false, "tree": []}')
        self.assertEqual(transport.fetch(raw_url("SKILL.md"), len(content)), content)
        self.assertEqual(primary.fetch.call_args_list, [mock.call(tree_url(), 1000), mock.call(raw_url("SKILL.md"), len(content))])
        fallback.fetch.assert_not_called()
        self.assertEqual(transport.fallbacks, [])
        self.assertEqual(transport.receipts, [])

    def test_api_failure_falls_back_to_fixed_archive_and_raw_uses_same_cache(self):
        content = fixtures.source_text("alpha")
        data = archive_bytes([(ROOT + "/SKILL.md", content)])
        primary = mock.Mock(attempt_count=1)
        primary.fetch.side_effect = bundle.BundleError("download_failed", "fixture API unavailable", attempts=1)
        download = mock.Mock(return_value=data)
        fallback = archive.PinnedArchiveTransport(fetch_archive=download)
        transport = archive.PortableSourceTransport(primary=primary, archive=fallback)
        tree = json.loads(transport.fetch(tree_url(), 1000))
        self.assertEqual(tree["tree"][0]["path"], "SKILL.md")
        self.assertEqual(transport.fetch(raw_url("SKILL.md"), len(content)), content)
        self.assertEqual(transport.fetch(raw_url("SKILL.md"), len(content)), content)
        primary.fetch.assert_called_once_with(tree_url(), 1000)
        download.assert_called_once_with(REPO, REF)
        self.assertEqual(transport.attempt_count, 2)
        self.assertEqual(transport.fallbacks, [{"repository": REPO, "ref": REF, "reason": "download_failed"}])
        self.assertEqual(transport.receipts[0]["ref"], REF)
        self.network.assert_not_called()

    def test_failed_archive_source_is_not_downloaded_again_for_tree_or_raw(self):
        primary = mock.Mock(attempt_count=1)
        primary.fetch.side_effect = bundle.BundleError("download_failed", "fixture API unavailable", attempts=1)
        download = mock.Mock(side_effect=bundle.BundleError("download_failed", "fixture archive unavailable", attempts=1))
        fallback = archive.PinnedArchiveTransport(fetch_archive=download)
        transport = archive.PortableSourceTransport(primary=primary, archive=fallback)
        for url in (tree_url(), tree_url(), raw_url("SKILL.md"), raw_url("assets/data.csv")):
            with self.subTest(url=url), self.assertRaises(bundle.BundleError) as error:
                transport.fetch(url, 1000)
            self.assertEqual(error.exception.code, "download_failed")
        primary.fetch.assert_called_once_with(tree_url(), 1000)
        download.assert_called_once_with(REPO, REF)
        self.assertEqual(transport.fallbacks, [])
        self.assertEqual(transport.receipts, [])

    def test_raw_failure_and_validation_errors_do_not_bypass_primary_checks(self):
        for url, code in ((raw_url("SKILL.md"), "download_failed"), (tree_url(), "content_mismatch")):
            with self.subTest(url=url, code=code):
                primary = mock.Mock(attempt_count=1)
                primary.fetch.side_effect = bundle.BundleError(code, "fixture failure")
                fallback = mock.Mock()
                transport = archive.PortableSourceTransport(primary=primary, archive=fallback)
                with self.assertRaises(bundle.BundleError) as error:
                    transport.fetch(url, 1000)
                self.assertEqual(error.exception.code, code)
                fallback.fetch.assert_not_called()


class ArchiveInstallerIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.SkillBundleTests("runTest")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.public()
        patcher = mock.patch("urllib.request.OpenerDirector.open", side_effect=AssertionError("network forbidden"))
        self.network = patcher.start()
        self.addCleanup(patcher.stop)

    def install(self, transport, **options):
        return bundle.execute("install", self.fixture.manifest, target=self.fixture.target,
                              scan_roots=[self.fixture.scan], transport=transport, **options)

    def test_two_skills_from_one_repo_share_archive_and_preserve_verified_bytes(self):
        self.fixture.public("beta")
        data = archive_bytes([(ROOT + "/" + path, content) for path, content in self.fixture.files.items()])
        fetch = mock.Mock(return_value=data)
        transport = archive.PinnedArchiveTransport(fetch_archive=fetch)
        result = self.install(transport)
        self.assertTrue(result["ok"])
        self.assertEqual(result["summary"], {"installed": 2})
        fetch.assert_called_once_with(REPO, REF)
        for name in ("alpha", "beta"):
            root = self.fixture.target / name
            self.assertEqual((root / "SKILL.md").read_bytes(), self.fixture.files[f"skills/{name}/SKILL.md"])
            self.assertEqual((root / "scripts/draw.py").read_bytes(), self.fixture.files[f"skills/{name}/scripts/draw.py"])
            self.assertEqual(bundle.receipt_state(root)["integrity"], "verified")
        self.network.assert_not_called()

    def test_symlink_mode_is_preserved_in_tree_then_rejected_by_installer(self):
        path = "skills/alpha/scripts/draw.py"
        members = [(ROOT + "/" + p, b"../../outside" if p == path else content,
                    stat.S_IFLNK | 0o777 if p == path else stat.S_IFREG | 0o644)
                   for p, content in self.fixture.files.items()]
        data = archive_bytes(members)
        transport = archive.PinnedArchiveTransport(fetch_archive=mock.Mock(return_value=data))
        tree = json.loads(transport.fetch(tree_url(), 1_000_000))
        self.assertEqual(next(node for node in tree["tree"] if node["path"] == path)["mode"], "120000")
        result = self.install(transport)
        self.assertFalse(result["ok"])
        self.assertEqual(result["skills"][0]["reason"], "unsupported_source")
        self.assertFalse(self.fixture.target.exists())
        self.assertFalse((self.fixture.target.parent / bundle.STAGING_DIR).exists())

    def test_archive_content_cannot_override_manifest_skill_hash(self):
        self.fixture.files["skills/alpha/SKILL.md"] = fixtures.source_text("alpha") + b"unapproved change\n"
        data = archive_bytes([(ROOT + "/" + path, content) for path, content in self.fixture.files.items()])
        transport = archive.PinnedArchiveTransport(fetch_archive=mock.Mock(return_value=data))
        result = self.install(transport)
        self.assertFalse(result["ok"])
        self.assertEqual(result["skills"][0]["reason"], "skill_hash_mismatch")
        self.assertFalse(self.fixture.target.exists())


if __name__ == "__main__":
    unittest.main()
