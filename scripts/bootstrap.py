#!/usr/bin/env python3
"""One explicit setup command for pinned Skill files and per-server adaptation.

Plan/status are read-only. Install skips existing identities, writes a host
report, and prepares isolated Python/R libraries only when explicitly selected.
It never calls downloaded Skill scripts, installs system packages, supplies API
credentials or treats file installation as successful drawing execution.
"""
from __future__ import annotations

import argparse
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import venv

import skill_bundle as bundle
import skill_index as index
import skill_inventory
from pinned_archive import PortableSourceTransport

ROOT = Path(__file__).resolve().parents[1]
RUNTIME_PROFILES = ROOT / 'references/runtime-profiles.json'
PYTHON_MODULES = ['numpy', 'matplotlib', 'pandas', 'scipy', 'seaborn', 'PIL', 'pymupdf', 'plotly', 'pptx']
R_PROBE = '''p <- strsplit(Sys.getenv("FIGURE_ROUTER_R_PACKAGES"), ",", fixed=TRUE)[[1]]
local <- Sys.getenv("FIGURE_ROUTER_R_LIBRARY")
if (nzchar(local)) .libPaths(c(local, .libPaths()))
for (x in p) { f <- find.package(x, quiet=TRUE); cat(x, if (length(f)) as.character(packageVersion(x, lib.loc=dirname(f))) else "missing", sep="\\t"); cat("\\n") }
'''
R_INSTALL = '''local <- Sys.getenv("FIGURE_ROUTER_R_LIBRARY")
dir.create(local, recursive=TRUE, showWarnings=FALSE); .libPaths(c(local,.libPaths()))
p <- strsplit(Sys.getenv("FIGURE_ROUTER_R_PACKAGES"), ",", fixed=TRUE)[[1]]
missing <- p[!vapply(p,function(x) length(find.package(x,quiet=TRUE))>0,logical(1))]
if(length(missing)) install.packages(missing, repos="https://cloud.r-project.org", lib=local)
if(any(!vapply(p,function(x) length(find.package(x,quiet=TRUE))>0,logical(1)))) quit(status=2)
'''


def run(command, *, timeout=180, env=None):
    try:
        value = subprocess.run(command, capture_output=True, text=True, timeout=timeout, env=env)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise bundle.BundleError('runtime_command_failed', f'{Path(command[0]).name} could not complete within its runtime budget') from exc
    if value.returncode:
        raise bundle.BundleError('runtime_command_failed', f'{Path(command[0]).name} returned exit code {value.returncode}; inspect the selected runtime/profile requirements')
    return value.stdout


def python_probe(executable):
    code = ('import sys,json,importlib.util,importlib.metadata as m; '
            f'names={PYTHON_MODULES!r}; '
            'print(json.dumps({"executable":sys.executable,"prefix":sys.prefix,"version":sys.version.split()[0],'
            '"modules":{n:importlib.util.find_spec(n) is not None for n in names},'
            '"distributions":{d.metadata["Name"].lower():d.version for d in m.distributions() if d.metadata["Name"]}}))')
    return json.loads(run([str(executable), '-I', '-c', code], timeout=30))


def r_probe(executable, packages, library=None):
    if not executable:
        return {'state': 'missing_Rscript', 'packages': {p: 'unknown' for p in packages}}
    env = dict(os.environ, FIGURE_ROUTER_R_PACKAGES=','.join(packages), FIGURE_ROUTER_R_LIBRARY=str(library or ''))
    output = run([str(executable), '--vanilla', '-e', R_PROBE], timeout=30, env=env)
    versions = dict(line.split('\t', 1) for line in output.splitlines() if '\t' in line)
    return {'state': 'present', 'executable': str(executable), 'packages': versions,
            'all_packages_present': all(versions.get(p) not in {None, 'missing'} for p in packages)}


def profiles(path=RUNTIME_PROFILES):
    value = json.loads(Path(path).read_text())
    if value.get('schema_version') != 1 or not all(isinstance(value.get(k), dict) for k in ('python', 'r')):
        raise bundle.BundleError('invalid_runtime_profile', 'Invalid runtime profiles')
    for entry in value['python'].values():
        if not entry.get('requirements') or not all(re.fullmatch(r'[A-Za-z0-9._-]+(?:[<>=!,0-9.*]+)?', s) for s in entry['requirements']):
            raise bundle.BundleError('invalid_runtime_profile', 'Python requirements must be package constraints, not URLs or commands')
    for entry in value['r'].values():
        if not entry.get('packages') or not all(re.fullmatch(r'[A-Za-z][A-Za-z0-9.]*', s) for s in entry['packages']):
            raise bundle.BundleError('invalid_runtime_profile', 'R profile contains an invalid package name')
    return value


def prepare_python(directory, profile, definition, *, timeout=240, wheelhouse=None):
    directory = bundle.absolute(directory)
    if bundle.has_symlink_component(directory):
        raise bundle.BundleError('unsafe_runtime_path', 'Runtime environment directory must not traverse symlink directories')
    if directory.exists() and not (directory / 'pyvenv.cfg').is_file():
        raise bundle.BundleError('runtime_destination_conflict', 'Existing runtime destination is not a virtual environment')
    if not directory.exists():
        try:
            venv.EnvBuilder(with_pip=True).create(directory)
        except (OSError, subprocess.SubprocessError) as exc:
            raise bundle.BundleError('runtime_creation_failed', 'Could not create an isolated Python environment; check Python venv/ensurepip support') from exc
    executable = directory / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    before = python_probe(executable)
    if Path(before['prefix']).resolve() != directory.resolve():
        raise bundle.BundleError('unsafe_runtime_path', 'Refusing to install packages outside the selected isolated environment')
    receipt = directory / 'figure-router-runtime.json'
    key = bundle.digest(json.dumps(definition, sort_keys=True).encode())
    old = json.loads(receipt.read_text()) if receipt.is_file() else {}
    satisfied = (old.get('profile_sha256') == key and old.get('distributions') == before['distributions']
                 and all(before['modules'].get(n) for n in definition['modules']))
    if not satisfied:
        offline = ['--no-index', '--find-links', str(wheelhouse)] if wheelhouse else []
        # Ignore inherited pip destination/configuration overrides. A correct
        # sys.prefix alone does not stop PIP_TARGET or pip.conf escaping a venv.
        env = {k: v for k, v in os.environ.items() if not k.startswith('PIP_') and k not in {'PYTHONPATH', 'PYTHONHOME', 'PYTHONUSERBASE'}}
        env['PIP_CONFIG_FILE'] = os.devnull
        run([str(executable), '-I', '-m', 'pip', 'install', '--disable-pip-version-check', '--only-binary=:all:',
             '--timeout', '15', '--retries', '1', '--cache-dir', str(directory.parent / 'pip-cache'), *offline,
             *definition['requirements']], timeout=timeout, env=env)
    after = python_probe(executable)
    if not all(after['modules'].get(n) for n in definition['modules']):
        raise bundle.BundleError('runtime_incomplete', 'Python package installation did not satisfy the requested profile')
    result = {'profile': profile, 'profile_sha256': key, 'executable': str(executable),
              'distributions': after['distributions'], 'modules': after['modules'],
              'state': 'already_satisfied' if satisfied else 'prepared', 'actual_drawing_executed': False}
    if not satisfied:
        receipt.write_text(json.dumps(result, indent=2) + '\n')
    return result


def inspect_runtime(state_dir, definitions):
    """Probe prior environments without creating directories or trusting paths
    stored in receipts as executable commands. Installation history is retained
    across status and subsequent file-only initialization.
    """
    result = {'python': 'not_prepared', 'r': 'not_prepared'}
    for kind, dirname in [('python', 'python'), ('r', 'R-library')]:
        directory = state_dir / dirname
        receipt = directory / 'figure-router-runtime.json'
        if not receipt.is_file():
            if directory.exists():
                result[kind] = {'state': 'existing_environment_unverified'}
            continue
        try:
            if bundle.has_symlink_component(directory) or receipt.is_symlink():
                raise ValueError('unsafe runtime receipt')
            old = json.loads(receipt.read_text())
            profile = old['profile']
            definition = definitions[kind][profile]
            if kind == 'python':
                executable = directory / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
                current = python_probe(executable)
                valid = (Path(current['prefix']).resolve() == directory.resolve()
                         and old.get('profile_sha256') == bundle.digest(json.dumps(definition, sort_keys=True).encode())
                         and current['distributions'] == old.get('distributions')
                         and all(current['modules'].get(n) for n in definition['modules']))
            else:
                current = r_probe(shutil.which('Rscript'), definition['packages'], directory)
                valid = current.get('all_packages_present', False)
            result[kind] = {**old, 'state': 'available' if valid else 'existing_environment_changed',
                            'current_probe': current, 'actual_drawing_executed': False}
        except (bundle.BundleError, ValueError, OSError, KeyError, TypeError):
            result[kind] = {'state': 'existing_environment_unverified'}
    return result


def prepare_r(directory, profile, definition, *, timeout=600):
    executable = shutil.which('Rscript')
    if not executable:
        raise bundle.BundleError('missing_Rscript', 'Install a working R runtime before preparing an R library')
    directory = bundle.absolute(directory)
    if bundle.has_symlink_component(directory):
        raise bundle.BundleError('unsafe_runtime_path', 'R library directory must not traverse symlinks')
    before = r_probe(executable, definition['packages'], directory)
    if not before['all_packages_present']:
        env = dict(os.environ, FIGURE_ROUTER_R_PACKAGES=','.join(definition['packages']), FIGURE_ROUTER_R_LIBRARY=str(directory))
        run([executable, '--vanilla', '-e', R_INSTALL], timeout=timeout, env=env)
    result = r_probe(executable, definition['packages'], directory)
    if not result['all_packages_present']:
        raise bundle.BundleError('runtime_incomplete', 'R package installation did not satisfy the requested profile')
    result.update(profile=profile, library=str(directory), state='already_satisfied' if before['all_packages_present'] else 'prepared', actual_drawing_executed=False)
    return result


def capabilities(roots, catalog):
    candidates, warnings = index.discover(roots, catalog, True)
    scope = skill_inventory.load_scope(ROOT / 'references/figure-scope.json')
    excluded = {r['skill_sha256'] for r in scope['decisions'] if r['decision'] == 'excluded'}
    queue = [c for c in candidates if not c['verified_entries'] and
             (c['catalog_entries'] or (c['content_sha256'] not in excluded and
              skill_inventory.PATTERN.search(c['name'] + ' ' + c['description'])))]
    return {'installed_unique_contents': len(candidates), 'installations': sum(len(c['installations']) for c in candidates),
            'reviewed_routes': sum(bool(c['verified_entries']) for c in candidates),
            'source_review_required': len(queue),
            'review_queue': [{'name': c['name'], 'paths': c['skill_paths'],
                              'reason': 'changed_or_unregistered_source; read current SKILL and selected entry before routing'}
                             for c in queue],
            'resources_missing': [{'name': c['name'], 'paths': [r['path'] for i in c['installations'] if i['resource_declarations'] == 'reviewed_source' for r in i['resources'] if r['required'] and not r['exists']]}
                                  for c in candidates if any(i['resource_declarations'] == 'reviewed_source' and i['resource_state'] == 'missing_required' for i in c['installations'])],
            'warnings': warnings, 'runtime_certified_by_catalog': False}


def onboarding_status(manifest, target, roots, installation):
    settings = manifest.get('onboarding')
    if not settings:
        return None
    ids = settings['priority_skills']
    # Recheck the priority identities after installation. Existing authorized
    # local copies count as present without pretending they are public sources.
    plan = bundle.make_plan(manifest, ids, ids, target, roots)
    installed = {r['id']: r for r in installation['skills']}
    entries = {s['id']: s for s in manifest['skills']}
    rows = []
    for row in plan['skills']:
        attempted = installed.get(row['id'])
        effective = row if row['state'] == 'present' or not attempted else attempted
        entry = entries[row['id']]
        rows.append({'id': row['id'], 'name': row['name'], 'state': effective['state'],
                     'public_installable': entry['status'] == 'verified_public',
                     'action': effective['action'], 'reason': effective['reason'],
                     'manual_install': entry.get('manual_install')})
    count = sum(r['state'] in {'present', 'installed'} for r in rows)
    return {'default_profile': settings['default_profile'], 'priority_count': len(rows),
            'installed_count': count, 'installation_complete': count == len(rows),
            'runtime_verified': False, 'skills': rows}


def execute(command, *, manifest=bundle.DEFAULT_MANIFEST, catalog=ROOT / 'references/capabilities.json', profile=None,
            skill_ids=None, target=None, roots=None, state_dir=None, python_profile=None, r_profile=None,
            transport=None, runtime_definitions=None, runtime_timeout=None, wheelhouse=None):
    if command not in {'plan', 'status', 'install'}:
        raise bundle.BundleError('invalid_command', 'Use plan, status or install')
    target = bundle.absolute(target or bundle.default_target())
    roots = list(dict.fromkeys([bundle.absolute(p) for p in roots])) if roots is not None else bundle.default_roots(target)
    if target not in roots:
        roots.append(target)
    state_dir = bundle.absolute(state_dir or target.parent / 'figure-router')
    if runtime_timeout is not None and (type(runtime_timeout) is not int or not 30 <= runtime_timeout <= 3600):
        raise bundle.BundleError('invalid_runtime_budget', 'Runtime timeout must be 30–3600 seconds per package-manager command')
    if wheelhouse is not None:
        wheelhouse = bundle.absolute(wheelhouse)
        if not python_profile or not wheelhouse.is_dir() or bundle.has_symlink_component(wheelhouse):
            raise bundle.BundleError('invalid_wheelhouse', 'Select a Python profile and an existing non-symlink wheel directory')
    if command == 'install' and bundle.has_symlink_component(state_dir):
        raise bundle.BundleError('unsafe_runtime_path', 'Host state directory must not traverse symlinks')
    definition = runtime_definitions or profiles()
    if python_profile and python_profile not in definition['python'] or r_profile and r_profile not in definition['r']:
        raise bundle.BundleError('unknown_runtime_profile', 'Unknown Python or R runtime profile')
    source_manifest = bundle.load_manifest(Path(manifest))
    default_profile = source_manifest.get('onboarding', {}).get('default_profile', 'all_public')
    profile = profile if profile is not None else (None if skill_ids else default_profile)
    public = sum(s['status'] == 'verified_public' for s in source_manifest['skills'])
    result = {'schema_version': 1, 'command': command, 'read_only': command != 'install',
              'platform': {'system': platform.system(), 'machine': platform.machine(), 'python': platform.python_version()},
              'source_registry': {'total': len(source_manifest['skills']), 'verified_public': public,
                                  'other': [{'id': s['id'], 'status': s['status'], 'reason': s['reason']} for s in source_manifest['skills'] if s['status'] != 'verified_public']},
              'runtime_plan': {'python': python_profile, 'r': r_profile, 'state_dir': str(state_dir),
                               'timeout_override': runtime_timeout, 'wheelhouse': str(wheelhouse) if wheelhouse else None,
                               'python_install_mode': 'offline_wheels_only' if wheelhouse else 'configured_package_index'},
              'system_tools': {name: shutil.which(name) for name in ['Rscript','git','fc-match','inkscape','libreoffice','ffmpeg','sumo']},
              'host_services': {'image_generation': 'requires_actual_host_tool_check', 'inline_visualization': 'requires_actual_host_tool_check'},
              'drawing_execution_verified': False}
    active_transport = transport or PortableSourceTransport()
    result['skill_files'] = bundle.execute(command, Path(manifest), profile=profile, skill_ids=skill_ids,
                                           target=target, scan_roots=roots, transport=active_transport)
    result['ok'] = result['skill_files']['ok']
    result['onboarding'] = onboarding_status(source_manifest, target, roots, result['skill_files'])
    result['runtime'] = inspect_runtime(state_dir, definition)
    if command == 'install':
        state_dir.mkdir(parents=True, exist_ok=True)
        for kind, requested in [('python', python_profile), ('r', r_profile)]:
            if not requested:
                continue
            try:
                options = {'timeout': runtime_timeout} if runtime_timeout is not None else {}
                if kind == 'python' and wheelhouse is not None:
                    options['wheelhouse'] = wheelhouse
                result['runtime'][kind] = prepare_python(state_dir / 'python', requested, definition['python'][requested], **options) if kind == 'python' else prepare_r(state_dir / 'R-library', requested, definition['r'][requested], **options)
                if kind == 'r':
                    library = state_dir / 'R-library'
                    library.mkdir(parents=True, exist_ok=True)
                    (library / 'figure-router-runtime.json').write_text(json.dumps(result['runtime'][kind], indent=2) + '\n')
            except bundle.BundleError as exc:
                result['runtime'][kind] = {'state': 'blocked_environment', 'reason': exc.code, 'detail': str(exc),
                                          'recovery': 'Keep this environment and retry with --runtime-timeout 900; Python can use --wheelhouse with compatible trusted wheels.'}
                result['ok'] = False
        result['archive_receipts'] = getattr(active_transport, 'receipts', [])
        result['transport_fallbacks'] = getattr(active_transport, 'fallbacks', [])
    result['routing'] = capabilities(roots, index.load_catalog(Path(catalog)))
    if command == 'install':
        # Host-only absolute paths do not alter any public capability card or
        # third-party source. Real server dependencies remain explicit.
        (state_dir / 'setup-report.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['plan','status','install'])
    p.add_argument('--profile');p.add_argument('--skill', action='append')
    p.add_argument('--target', type=Path);p.add_argument('--scan-root', type=Path, action='append')
    p.add_argument('--state-dir', type=Path);p.add_argument('--manifest', type=Path, default=bundle.DEFAULT_MANIFEST)
    p.add_argument('--catalog', type=Path, default=ROOT / 'references/capabilities.json')
    p.add_argument('--prepare-python', choices=sorted(profiles()['python']))
    p.add_argument('--prepare-r', choices=sorted(profiles()['r']))
    p.add_argument('--runtime-timeout', type=int, help='Package-manager time budget, 30–3600 seconds per runtime')
    p.add_argument('--wheelhouse', type=Path, help='Offline Python wheels; requires --prepare-python and disables package indexes')
    p.add_argument('--summary', action='store_true', help='Print a concise setup summary instead of the full JSON report')
    args = p.parse_args(argv)
    try:
        value = execute(args.command, manifest=args.manifest, catalog=args.catalog, profile=args.profile,
                        skill_ids=args.skill, target=args.target, roots=args.scan_root, state_dir=args.state_dir,
                        python_profile=args.prepare_python, r_profile=args.prepare_r,
                        runtime_timeout=args.runtime_timeout, wheelhouse=args.wheelhouse)
        if args.summary:
            print(summary(value))
        else:
            print(json.dumps(value, ensure_ascii=False, indent=2))
        return 0 if value['ok'] else 1
    except (bundle.BundleError, ValueError, OSError) as exc:
        print(json.dumps({'ok': False, 'error': getattr(exc, 'code', type(exc).__name__), 'detail': str(exc)}, ensure_ascii=False));return 2


def summary(value):
    heading = 'Setup plan (read-only)' if value['read_only'] else ('Setup result: complete' if value['ok'] else 'Setup result: incomplete')
    lines = [heading, 'Requested files: ' + ', '.join(f'{k}={v}' for k, v in value['skill_files']['summary'].items())]
    priority = value.get('onboarding')
    if priority:
        lines.append(f"Priority Skill identities installed: {priority['installed_count']}/{priority['priority_count']}")
        for row in priority['skills']:
            if row['state'] not in {'present', 'installed'}:
                instructions = (row.get('manual_install') or {}).get('instructions')
                lines.append(f"- {row['name']}: {row['state']}" + (f' — {instructions}' if instructions else ''))
                url = (row.get('manual_install') or {}).get('source_url')
                if url:
                    lines.append('  ' + url)
    if not value['read_only']:
        lines.append('Report: ' + str(Path(value['runtime_plan']['state_dir']) / 'setup-report.json'))
    lines.append('Skill files, runtime availability and figure QA are checked separately.')
    return '\n'.join(lines)


if __name__ == '__main__':raise SystemExit(main())
