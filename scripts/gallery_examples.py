#!/usr/bin/env python3
"""Find runnable gallery examples and check their published source/asset records.

Standard library only. Never executes a renderer, installs a Skill or computes
scientific inference. Artifact checks do not replace actual visual review.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import struct
import xml.etree.ElementTree as ET

CATALOG = Path(__file__).resolve().parents[1] / 'examples/gallery/catalog.json'


def need(condition, message):
    if not condition:
        raise ValueError(message)


def local(base, value):
    need(isinstance(value, str) and value and not Path(value).is_absolute() and '\\' not in value,
         'Use a relative project path')
    need('..' not in Path(value).parts, 'Path escapes the example project')
    path = (base / value).resolve()
    need(path.is_relative_to(base.resolve()), 'Resolved path escapes the example project')
    need(path.is_file(), f'Missing example resource: {value}')
    return path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_table(path):
    with path.open(newline='', encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream))


def index(rows, keys):
    records = {}
    for row in rows:
        key = tuple(row[k] for k in keys)
        need(all(key) and key not in records, 'Missing or duplicate display record')
        records[key] = row
    return records


def same(a, b):
    try:
        x, y = float(a), float(b)
    except (ValueError, TypeError):
        return a == b
    return math.isfinite(x) and math.isfinite(y) and math.isclose(x, y, rel_tol=1e-12, abs_tol=0)


def displayed_records(entry, source, actual):
    if entry.get('display_layout') == 'paired_wide':
        actual = [{'ID': r['ID'], 'group': str(j), 'extra': r['condition_'+str(j)+'_extra']}
                  for r in actual for j in [1, 2]]
    source, actual = index(source, entry['id_columns']), index(actual, entry['id_columns'])
    need(set(source) == set(actual), 'Source and displayed record sets differ')
    for key in source:
        for field in entry['value_columns']:
            need(same(source[key][field], actual[key][field]), f'Displayed {field} differs from source for {key}')
    return len(source)


def load(path=CATALOG):
    path = Path(path)
    value = json.loads(path.read_text(encoding='utf-8'))
    need(value.get('schema_version') == 1 and isinstance(value.get('examples'), list) and value['examples'], 'Invalid example catalog')
    ids = set()
    for entry in value['examples']:
        need(entry.get('id') and entry['id'] not in ids, 'Missing or duplicate example ID')
        ids.add(entry['id'])
        need(entry.get('data_kind') in {'synthetic', 'public_observations'}, 'Declare the example data origin')
        need(entry.get('analysis_effect') == 'none', 'Gallery examples must not claim refitted results')
        need(entry.get('route_claim') == 'illustration_only', 'Example rendering is not proof of Skill execution')
        for field in ['id_columns', 'value_columns', 'tags', 'candidate_skills']:
            need(isinstance(entry.get(field), list) and entry[field], 'Missing example contract: '+field)
        if entry['data_kind'] == 'public_observations':
            need(entry.get('source_url', '').startswith('https://'), 'Public observations need source attribution')
    return path.parent, value


def check(path=CATALOG):
    base, catalog = load(path)
    reports = []
    for entry in catalog['examples']:
        for item in [entry['source'], entry['renderer'], entry['displayed'], *entry['artifacts'].values()]:
            file = local(base, item['path'])
            need(digest(file) == item['sha256'], f"Changed resource: {item['path']}")
        source = read_table(local(base, entry['source']['path']))
        actual = read_table(local(base, entry['displayed']['path']))
        count = displayed_records(entry, source, actual)
        need(count == entry['source_records'], 'Unexpected source record count')
        png = local(base, entry['artifacts']['png']['path']).read_bytes()
        need(png[:8] == b'\x89PNG\r\n\x1a\n' and png[12:16] == b'IHDR', 'Invalid PNG header')
        width, height = struct.unpack('>II', png[16:24])
        need(1198 <= width <= 1201 and 749 <= height <= 751, 'Unexpected gallery PNG dimensions')
        svg = ET.parse(local(base, entry['artifacts']['svg']['path'])).getroot()
        need(any(e.tag.endswith('}text') or e.tag == 'text' for e in svg.iter()), 'SVG has no live text')
        need(not any(e.tag.endswith('}image') or e.tag == 'image' for e in svg.iter()), 'SVG contains raster image content')
        need(local(base, entry['artifacts']['pdf']['path']).read_bytes().startswith(b'%PDF-'), 'Invalid PDF header')
        reports.append({'id': entry['id'], 'records': count, 'data_kind': entry['data_kind'],
                        'files_match': True, 'displayed_values_match': True, 'qa': entry.get('visual_review', 'unreviewed')})
    return {'ok': True, 'examples': reports, 'analysis_effect': 'none',
            'claim_limit': 'Source/record/hash/container checks; no automatic scientific or aesthetic approval'}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['list', 'check'])
    p.add_argument('--catalog', type=Path, default=CATALOG)
    p.add_argument('--tag', help='Match an English/Chinese example tag without executing it')
    args = p.parse_args(argv)
    try:
        if args.command == 'check':
            value = check(args.catalog)
        else:
            _, catalog = load(args.catalog)
            tag = (args.tag or '').casefold()
            entries = [e for e in catalog['examples'] if not tag or any(tag in t.casefold() for t in [e['id'], *e['tags']])]
            value = {'examples': [{k: e[k] for k in ['id', 'title', 'data_kind', 'source_records', 'tags', 'candidate_skills', 'renderer', 'artifacts']} for e in entries], 'read_only': True, 'route_claim': 'illustration_only'}
        print(json.dumps(value, ensure_ascii=False, indent=2));return 0
    except (ValueError, OSError, KeyError, TypeError, ET.ParseError) as exc:
        print(json.dumps({'ok': False, 'error': str(exc)}, ensure_ascii=False));return 1


if __name__ == '__main__':raise SystemExit(main())
