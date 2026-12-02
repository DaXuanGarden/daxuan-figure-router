#!/usr/bin/env python3
"""Read-only inventory of installed visual Skills and reviewed scope decisions.

Discovery covers all Skill metadata. Reviewed source hashes authorize capability
filters; a scope exclusion only explains why a metadata match is not a renderer.
New or changed candidates stay visible for source review, never auto-promoted.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

import skill_index as index

ROOT = Path(__file__).resolve().parents[1]
PATTERN = re.compile(r'figure|visual|plot|palette|diagram|illustrat|image2|image-to|ppt|mermaid|graphical|canvas|chart|slide|绘图|配色|可视化|示意图|插画|图形|配图|图表|流程图|架构图', re.I)


def load_scope(path):
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    if value.get('schema_version') != 1 or not isinstance(value.get('decisions'), list):
        raise ValueError('scope needs schema_version 1 and decisions')
    seen = set()
    for row in value['decisions']:
        digest = row.get('skill_sha256', '')
        if (not re.fullmatch(r'[0-9a-f]{64}', digest) or digest in seen
                or row.get('decision') not in {'excluded', 'reference'} or not row.get('reason')):
            raise ValueError('invalid or duplicate scope decision')
        seen.add(digest)
    return value


def inventory(roots, catalog, scope, explicit_roots=True):
    candidates, warnings = index.discover(roots, catalog, explicit_roots)
    decisions = {r['skill_sha256']: r for r in scope['decisions']}
    rows = []
    for candidate in candidates:
        decision = decisions.get(candidate['content_sha256'])
        visual = bool(PATTERN.search(candidate['name'] + ' ' + candidate['description']))
        if not (visual or candidate['catalog_entries'] or decision):
            continue
        if candidate['verified_entries']:
            state = 'reviewed_route'
        elif candidate['catalog_entries']:
            state = 'source_changed_review_required'
        elif decision:
            state = 'scope_' + decision['decision']
        else:
            state = 'unclassified_review_required'
        rows.append({'name': candidate['name'], 'skill_sha256': candidate['content_sha256'],
                     'state': state, 'roles': candidate['roles'], 'backends': candidate['backends'],
                     'catalog_ids': candidate['verified_catalog_ids'], 'paths': candidate['skill_paths'],
                     'reason': decision['reason'] if decision and state.startswith('scope_') else '',
                     'missing_required_resources': [r['path'] for i in candidate['installations'] if i['resource_declarations'] == 'reviewed_source' for r in i['resources'] if r['required'] and not r['exists']],
                     'runtime': 'untested'})
    counts = {state: sum(r['state'] == state for r in rows) for state in
              ['reviewed_route', 'scope_excluded', 'scope_reference', 'source_changed_review_required', 'unclassified_review_required']}
    return {'schema_version': 1, 'read_only': True, 'installed_unique_contents': len(candidates),
            'installations': sum(len(c['installations']) for c in candidates),
            'visual_metadata_or_catalog_candidates': len(rows), 'counts': counts,
            'scope_complete_for_discovered_candidates': not any('review_required' in r['state'] for r in rows),
            'coverage_basis': 'reviewed catalog plus version-specific metadata scope decisions; not a runtime certification',
            'rows': rows, 'warnings': warnings}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, action='append')
    parser.add_argument('--catalog', type=Path, default=ROOT / 'references/capabilities.json')
    parser.add_argument('--scope', type=Path, default=ROOT / 'references/figure-scope.json')
    args = parser.parse_args(argv)
    roots = args.root or index.default_roots()
    value = inventory(roots, index.load_catalog(args.catalog), load_scope(args.scope), bool(args.root))
    print(json.dumps(value, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
