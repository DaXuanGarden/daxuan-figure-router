#!/usr/bin/env python3
"""Bind skill feedback, revision decisions and reinspection to real figure files.

Standard library only. Never executes renderers, statistics, network requests or
automatic author choices. Checks declarations and file integrity, not aesthetics.
"""
from __future__ import annotations

import argparse
import copy
from contextlib import contextmanager
from html import escape
import importlib.util
import json
import os
from pathlib import Path
import re
import tempfile
import xml.etree.ElementTree as ET

_spec = importlib.util.spec_from_file_location('figure_review_comparison', Path(__file__).with_name('comparison.py'))
cm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cm)
ROLES = {'scientific', 'layout', 'palette', 'export'}
IDENTIFIER = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$')


def need(condition, message):
    cm.require(condition, message)


def text(value, label):
    return cm.text_value(value, label)


def identifier(value):
    need(isinstance(value, str) and IDENTIFIER.fullmatch(value), 'Use a safe, nonempty identifier')
    return value


def assets(revision):
    return [revision[k] for k in ('preview', 'analysis_file', 'code', 'svg', 'pdf') if k in revision]


def collect(source, target, key):
    source = Path(source).resolve()
    need(source.is_file(), f'Missing {key}: {source}')
    suffix = source.suffix if key in {'code', 'input'} else {'preview': '.png', 'analysis_file': '.json', 'pdf': '.pdf', 'svg': '.svg'}[key]
    record = cm.copy_asset(source, target, key + suffix)
    if key == 'preview':
        record['png'] = cm.inspect_png(target / record['path'])
    elif key == 'pdf':
        need((target / record['path']).read_bytes().startswith(b'%PDF-'), 'PDF is not a PDF container')
    elif key == 'svg':
        need(ET.parse(target / record['path']).getroot().tag in {'svg', '{http://www.w3.org/2000/svg}svg'}, 'SVG is not an SVG document')
    return record


def copy_revision(receipt, base, run, number, expected):
    need(cm.language(receipt.get('language')) == expected['language'], 'Revision changes source language')
    need(cm.canvas(receipt.get('canvas_mm')) == expected['canvas_mm'], 'Revision changes the agreed physical canvas')
    for k in ('data_sha256', 'science_sha256'):
        need(receipt.get(k) == expected[k], f'Revision changes {k}')
    analysis = cm.source_file(receipt.get('analysis_file'), base)
    analysis_hash = cm.digest_bytes(cm.canonical(cm.read_json(analysis)))
    need(analysis_hash == expected['analysis_sha256'], 'Revision changes the frozen scientific record')
    preview = cm.source_file(receipt.get('preview'), base)
    pixel_hash = cm.inspect_png(preview)['content_sha256']
    if expected.get('previous_pixels'):
        need(pixel_hash != expected['previous_pixels'], 'Revision has unchanged pixels; metadata is not a visual revision')
    # Validate all sources before copying; stage into a new owned directory.
    sources = {k: cm.source_file(receipt[k], base) for k in ('preview', 'analysis_file', 'code', 'svg', 'pdf') if k in receipt}
    need('code' in sources, 'Keep the actual drawing code with every revision')
    note = text(receipt.get('note', 'Initial collected candidate'), 'revision note')
    parameters = cm.object_value(receipt.get('render_parameters', {}), 'render parameters')
    stage = run / 'revisions' / f'r{number:03d}'
    need(not stage.exists(), 'Revision destination already exists')
    result = {'id': f'r{number:03d}', 'number': number, 'analysis_sha256': analysis_hash}
    with tempfile.TemporaryDirectory(prefix='.revision-', dir=run) as temporary:
        bundle = Path(temporary) / 'bundle'
        bundle.mkdir()
        for key, source in sources.items():
            record = collect(source, bundle, key)
            if key == 'analysis_file':
                staged_hash = cm.digest_bytes(cm.canonical(cm.read_json(bundle / record['path'])))
                need(staged_hash == expected['analysis_sha256'], 'Staged scientific record changed during collection')
            if key == 'preview' and expected.get('previous_pixels'):
                need(record['png']['content_sha256'] != expected['previous_pixels'], 'Staged revision has unchanged pixels')
            record['path'] = (stage.relative_to(run) / record['path']).as_posix()
            result[key] = record
        stage.parent.mkdir(parents=True, exist_ok=True)
        os.replace(bundle, stage)
    result['note'] = note
    result['render_parameters'] = parameters
    return result


def save(run, state):
    state = copy.deepcopy(state)
    state.pop('state_sha256', None)
    value = cm.sealed(state, 'state_sha256')
    fd, filename = tempfile.mkstemp(prefix='.review-', suffix='.tmp', dir=run)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
            f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(filename, run / 'review.json')
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def load(run):
    run = Path(run).resolve()
    state_path = run / 'review.json'
    need(not state_path.is_symlink(), 'Review state must not be a symlink')
    state = cm.read_json(state_path)
    cm.verify_seal(state, 'state_sha256', 'Review state')
    need(state.get('kind') == 'figure_review_cycle' and state.get('schema_version') == 1, 'Unknown review schema')
    need(set(state['required_roles']) <= ROLES and 'scientific' in state['required_roles'], 'Invalid review roles')
    previous = None
    for i, event in enumerate(state['events']):
        cm.verify_seal(event, 'event_sha256', 'Review event')
        need(event['sequence'] == i + 1 and event['previous_sha256'] == previous, 'Broken review event chain')
        previous = event['event_sha256']
    all_assets = [state['input'], *[a for rev in state['revisions'] for a in assets(rev)]]
    for record in all_assets:
        path = cm.run_file(run, record['path'])
        need(cm.digest_file(path) == record['sha256'], f'Changed review asset: {record["path"]}')
    for rev in state['revisions']:
        # PNG structure/pixels were decoded when collecting the revision.
        # The full file hash above binds those cached observations to the
        # identical bytes; avoid decoding every megapixel after each decision.
        need(rev['preview']['png']['sha256'] == rev['preview']['sha256'], 'PNG evidence is bound to another file')
        analysis = cm.read_json(cm.run_file(run, rev['analysis_file']['path']))
        need(cm.digest_bytes(cm.canonical(analysis)) == state['analysis_sha256'] == rev['analysis_sha256'], 'Changed scientific record')
    need(state['input']['sha256'] == state['data_sha256'], 'Input hash differs from frozen comparison')
    return state


@contextmanager
def locked(run):
    path = Path(run) / '.review.lock'
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise cm.ComparisonError('Another review mutation is active; inspect .review.lock after an interrupted process')
    os.close(fd)
    try:
        yield
    finally:
        path.unlink()


def append_event(state, kind, value):
    event = {'sequence': len(state['events']) + 1, 'time': cm.now(), 'kind': kind,
             'previous_sha256': state['events'][-1]['event_sha256'] if state['events'] else None, 'value': value}
    state['events'].append(cm.sealed(event, 'event_sha256'))


def init(run, candidate, outdir, roles=None, max_rounds=2):
    summary, plan, gallery, _ = cm.check_run(Path(run))
    matches = [v for v in gallery['variants'] if v['id'] == candidate and v['status'] == 'rendered']
    need(matches, 'Candidate is absent, invalid or blocked; review real rendered candidates only')
    need(summary['latest_selection_status'] not in {'missing', 'stale'}, 'Repair the comparison selection cache first')
    selected = matches[0]
    roles = roles or ['scientific', 'layout', 'export']
    need(len(roles) == len(set(roles)) and set(roles) <= ROLES and 'scientific' in roles, 'Include scientific review and unique supported roles')
    need(isinstance(max_rounds, int) and not isinstance(max_rounds, bool) and 1 <= max_rounds <= 5, 'max-rounds must be 1..5')
    out = Path(outdir).resolve()
    need(not out.exists(), 'Use a fresh review directory')
    out.mkdir(parents=True)
    receipt = {k: str(cm.run_file(Path(run).resolve(), selected[k]['path'])) for k in ('preview', 'analysis_file', 'code', 'svg', 'pdf') if k in selected}
    expected = {k: selected[k] for k in ('language', 'canvas_mm', 'data_sha256', 'science_sha256', 'analysis_sha256')}
    receipt.update(expected)
    state = {'schema_version': 1, 'kind': 'figure_review_cycle', 'created_at': cm.now(),
             'title': plan['title'], 'candidate_id': identifier(candidate), 'required_roles': roles,
             'max_rounds': max_rounds, 'parent_plan_sha256': plan['plan_sha256'],
             **expected, 'events': [], 'revisions': []}
    state['input'] = collect(cm.run_file(Path(run).resolve(), plan['input_file']), out / 'source', 'input')
    state['input']['path'] = 'source/' + state['input']['path']
    state['revisions'].append(copy_revision(receipt, Path('/'), out, 0, expected))
    save(out, state)
    return check(out)


def indexed(state):
    findings, decisions, resolved, latest = {}, {}, {}, {}
    for event in state['events']:
        item = event['value']
        if event['kind'] == 'review':
            latest[(item['revision_id'], item['role'])] = item
            for f in item['findings']:
                findings[f['id']] = {**f, 'role': item['role'], 'revision_id': item['revision_id']}
            for resolution in item['resolves']:
                resolved[resolution['id']] = resolution
        elif event['kind'] == 'decision':
            decisions.update({v['id']: v for v in item})
    return findings, decisions, resolved, latest


def review(run, packet):
    with locked(run):
        state = load(run)
        rev = state['revisions'][-1]
        need(packet.get('revision_id') == rev['id'] and packet.get('preview_sha256') == rev['preview']['sha256'], 'Review targets an old revision or another preview')
        role = packet.get('role')
        need(role in state['required_roles'], 'Reviewer role is not part of this figure brief')
        status = packet.get('status')
        need(status in {'pass', 'issues_found', 'blocked_environment'}, 'Unknown review status')
        reviewer = text(packet.get('reviewer'), 'reviewer identity / Skill')
        skill = packet.get('skill')
        if skill is not None:
            text(skill, 'Skill source identity')
        skill_hash = packet.get('skill_source_sha256')
        need(skill_hash is None or isinstance(skill_hash, str) and re.fullmatch(r'[0-9a-f]{64}', skill_hash), 'Invalid Skill source hash')
        notes = text(packet.get('notes'), 'review notes')
        findings, decisions, resolved, _ = indexed(state)
        fresh = packet.get('findings', [])
        need(isinstance(fresh, list), 'findings must be a list')
        need((status == 'issues_found') == bool(fresh), 'Only issues_found has a nonempty findings list')
        viewed = packet.get('viewed_assets', [])
        need(isinstance(viewed, list) and all(k in rev for k in viewed) and len(viewed) == len(set(viewed)), 'Unknown or duplicate viewed asset')
        if status != 'blocked_environment':
            need('preview' in viewed and packet.get('at_target_size') is True, 'Record actual preview inspection at the target size')
            if role == 'scientific' and status == 'pass':
                need('analysis_file' in viewed, 'Scientific sign-off must inspect the frozen scientific record')
            if role == 'export' and status == 'pass':
                need(all(k in viewed for k in ('pdf', 'svg') if k in rev), 'Inspect every supplied native vector export before export sign-off')
        else:
            need(not viewed, 'Blocked environment is uninspected, not a visual rejection')
        normalized = []
        seen = set(findings)
        for f in fresh:
            identifier(f.get('id')); need(f['id'] not in seen, 'Finding IDs must be unique across revisions'); seen.add(f['id'])
            need(f.get('severity') in {'blocking', 'major', 'minor'}, 'Unknown severity')
            normalized.append({'id': f['id'], 'severity': f['severity'],
                               **{k: text(f.get(k), k) for k in ('location', 'problem', 'proposed_change', 'verification')}})
        closes = packet.get('resolves', [])
        need(isinstance(closes, list) and (not closes or status == 'pass'), 'Resolve findings only in a passing reinspection')
        closed_ids = set()
        for f in closes:
            fid = f.get('id')
            need(fid in findings and fid not in resolved and fid not in closed_ids, 'Unknown, duplicate or already closed finding')
            need(findings[fid]['role'] == role, 'A reviewer cannot close findings owned by another responsibility')
            decision = decisions.get(fid, {}).get('decision')
            need(decision in {'accepted', 'rejected'}, 'Decide before resolving; deferred is not resolved')
            if decision == 'accepted':
                need(findings[fid]['revision_id'] != rev['id'], 'Accepted changes require a newly rendered revision')
            text(f.get('reason'), 'resolution evidence'); closed_ids.add(fid)
        value = {'revision_id': rev['id'], 'preview_sha256': rev['preview']['sha256'], 'role': role,
                 'reviewer': reviewer, 'status': status, 'notes': notes, 'viewed_assets': viewed,
                 'skill': skill, 'skill_source_sha256': skill_hash,
                 'at_target_size': packet.get('at_target_size', False), 'findings': normalized,
                 'resolves': closes, 'inspection_claim': 'reviewer-declared; not automatic proof of visual quality'}
        append_event(state, 'review', value); save(run, state)
    return check(run)


def decide(run, packet):
    with locked(run):
        state = load(run); findings, decisions, resolved, _ = indexed(state)
        need(isinstance(packet, list) and packet, 'decisions must be a nonempty list')
        seen = set()
        for item in packet:
            fid = item.get('id')
            need(fid in findings and fid not in resolved and fid not in seen, 'Unknown, closed or duplicate decision finding'); seen.add(fid)
            need(item.get('decision') in {'accepted', 'rejected', 'deferred'}, 'Unknown decision')
            text(item.get('reason'), 'decision reason')
        append_event(state, 'decision', packet); save(run, state)
    return check(run)


def revise(run, packet, base):
    with locked(run):
        state = load(run)
        previous = state['revisions'][-1]
        number = previous['number'] + 1
        need(number <= state['max_rounds'], 'Refinement budget exhausted; keep unresolved findings visible')
        expected = {**state, 'previous_pixels': previous['preview']['png']['content_sha256']}
        revision = copy_revision(packet, base, Path(run), number, expected)
        state['revisions'].append(revision)
        append_event(state, 'revision', {'revision_id': revision['id'], 'note': revision['note']})
        save(run, state)
    return check(run)


def author_feedback(run, packet):
    need(packet.get('source') == 'author' and packet.get('decision') in {'selected_for_refinement', 'rejected_by_author'}, 'Author decisions need explicit author attribution')
    text(packet.get('reason'), 'author reason')
    with locked(run):
        state = load(run)
        need(packet.get('revision_id') == state['revisions'][-1]['id'], 'Author feedback targets an old revision')
        append_event(state, 'author_feedback', packet); save(run, state)
    return check(run)


def check(run):
    state = load(run)
    current = state['revisions'][-1]['id']
    findings, decisions, resolved, latest = indexed(state)
    statuses = {role: latest.get((current, role), {}).get('status', 'unreviewed') for role in state['required_roles']}
    open_items = []
    for fid, f in findings.items():
        if fid in resolved:
            continue
        decision = decisions.get(fid, {}).get('decision', 'undecided')
        # A scientific/blocking finding needs explicit same-role reinspection
        # even when the coordinator considers the original report incorrect.
        can_disclose = f['role'] != 'scientific' and f['severity'] == 'minor' and decision == 'deferred'
        closed_by_reason = decision == 'rejected' and f['role'] != 'scientific' and f['severity'] != 'blocking'
        if not closed_by_reason:
            open_items.append({'id': fid, 'role': f['role'], 'severity': f['severity'], 'decision': decision, 'blocks_delivery': not can_disclose})
    author_events = [e['value'] for e in state['events'] if e['kind'] == 'author_feedback' and e['value']['revision_id'] == current]
    author_state = author_events[-1]['decision'] if author_events else 'not_recorded'
    ready = all(s == 'pass' for s in statuses.values()) and not any(f['blocks_delivery'] for f in open_items) and author_state != 'rejected_by_author'
    stage = 'reviewed_for_delivery' if ready else 'rejected_by_author' if author_state == 'rejected_by_author' else 'blocked_environment' if 'blocked_environment' in statuses.values() else 'needs_review_or_revision'
    return {'ok': True, 'stage': stage, 'ready_for_delivery': ready, 'candidate_id': state['candidate_id'],
            'revision_id': current, 'revision_count': len(state['revisions']), 'roles': statuses,
            'open_findings': open_items, 'author_decision': author_state,
            'scope': 'Recorded inspection and frozen-file checks; not publication acceptance or automatic aesthetic certification'}


def report(run):
    run = Path(run); state = load(run); summary = check(run)
    findings, decisions, resolved, _ = indexed(state)
    cards = []
    for revision in state['revisions']:
        links = ' · '.join(f'<a href="{escape(revision[k]["path"], quote=True)}">{escape(k)}</a>' for k in ('pdf', 'svg', 'code', 'analysis_file') if k in revision)
        cards.append(f'<section><h2>{revision["id"]}</h2><p>{escape(revision["note"])}</p><a href="{revision["preview"]["path"]}"><img src="{revision["preview"]["path"]}" alt="{revision["id"]}"></a><p>{links}</p></section>')
    lines = []
    for fid, f in findings.items():
        decision = decisions.get(fid, {})
        resolution = resolved.get(fid, {})
        cells = [fid, f['role'], f['severity'], f['problem'], f['proposed_change'], decision.get('decision', 'undecided'), decision.get('reason', ''), resolution.get('reason', 'not reinspected')]
        lines.append('<tr>' + ''.join('<td>' + escape(v) + '</td>' for v in cells) + '</tr>')
    page = '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Figure review</title>'
    page += '<style>body{font:16px/1.5 system-ui;color:#24323d;max-width:1300px;margin:auto;padding:24px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:20px}img{width:100%;height:auto}section{border:1px solid #d8dfe4;padding:16px}.scroll{overflow:auto}table{border-collapse:collapse;min-width:800px}td,th{padding:9px;border-bottom:1px solid #d8dfe4;text-align:left;vertical-align:top}</style>'
    page += '<h1>' + escape(state['title']) + '</h1><p>' + escape(summary['stage']) + '</p><p>Inspection declarations and file checks are separate from author preference and publication acceptance.</p><div class="grid">' + ''.join(cards) + '</div>'
    page += '<h2>Feedback and decisions</h2><div class="scroll"><table><tr>' + ''.join('<th>' + x + '</th>' for x in ('ID', 'Role', 'Severity', 'Problem', 'Change', 'Decision', 'Reason', 'Reinspection')) + '</tr>' + ''.join(lines) + '</table></div>'
    page += '<h2>Current state</h2><pre>' + escape(json.dumps(summary, ensure_ascii=False, indent=2)) + '</pre>'
    (run / 'review.html').write_text(page, encoding='utf-8')
    (run / 'review-summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return {**summary, 'report': str(run / 'review.html')}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    start = sub.add_parser('init'); start.add_argument('--run', type=Path, required=True); start.add_argument('--id', required=True)
    start.add_argument('--outdir', type=Path, required=True); start.add_argument('--role', action='append', choices=sorted(ROLES)); start.add_argument('--max-rounds', type=int, default=2)
    for command in ('review', 'decide', 'revise', 'author-feedback'):
        cmd = sub.add_parser(command); cmd.add_argument('--run', type=Path, required=True); cmd.add_argument('--packet', type=Path, required=True)
    check_p = sub.add_parser('check'); check_p.add_argument('--run', type=Path, required=True); check_p.add_argument('--for-delivery', action='store_true')
    rp = sub.add_parser('report'); rp.add_argument('--run', type=Path, required=True)
    args = p.parse_args(argv)
    try:
        if args.command == 'init':
            result = init(args.run, args.id, args.outdir, args.role, args.max_rounds)
        elif args.command in {'review', 'decide', 'revise', 'author-feedback'}:
            packet = cm.read_json(args.packet)
            functions = {'review': review, 'decide': decide, 'author-feedback': author_feedback}
            result = revise(args.run, packet, args.packet.resolve().parent) if args.command == 'revise' else functions[args.command](args.run, packet)
        else:
            result = report(args.run) if args.command == 'report' else check(args.run)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2 if args.command == 'check' and args.for_delivery and not result['ready_for_delivery'] else 0
    except (cm.ComparisonError, OSError, ValueError, TypeError, KeyError, ET.ParseError) as exc:
        print(json.dumps({'ok': False, 'error': str(exc)}, ensure_ascii=False))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
