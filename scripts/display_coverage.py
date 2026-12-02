#!/usr/bin/env python3
"""Audit accepted-result records against actual renderer tables; never fit a model.

JSON paths are relative to the manifest. A cohort file may explicitly restrict a
view, but requires a selection reason. Every actual unit must occur exactly once,
including across pages. This checks data coverage, not appearance or causal claims.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def indexed(path, keys, columns, delimiter):
    require(path.is_file(), f'Missing file: {path}')
    with path.open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle, delimiter=delimiter)
        require(reader.fieldnames is not None, f'No header: {path}')
        require(set(keys + columns) <= set(reader.fieldnames), f'Missing columns in {path.name}')
        result = {}
        for row in reader:
            identity = tuple(row[k] for k in keys)
            require(all(identity), f'Empty record ID in {path.name}')
            require(identity not in result, f'Duplicate record ID in {path.name}: {identity}')
            result[identity] = row
    return result


def equal_value(a, b, tolerance):
    # CSV formatting may differ across R and Python; do not treat 1e-8 as text.
    try:
        x, y = float(a), float(b)
    except (ValueError, TypeError):
        return str(a).strip().casefold() == str(b).strip().casefold()
    return math.isfinite(x) and math.isfinite(y) and math.isclose(x, y, rel_tol=tolerance, abs_tol=0)


def audit(manifest, base):
    require(manifest.get('schema_version') == 1, 'Unsupported schema_version')
    keys, values = manifest.get('id_columns'), manifest.get('value_columns')
    require(isinstance(keys, list) and keys and all(isinstance(k,str) and k for k in keys), 'Need id_columns')
    require(isinstance(values, list) and values and all(isinstance(k,str) and k for k in values), 'Need value_columns')
    scope = manifest.get('scope_column')
    require(isinstance(scope,str) and scope, 'Need scope_column')
    required = manifest.get('required_scopes')
    require(isinstance(required,list) and required and len(set(required))==len(required), 'Need unique required_scopes')
    delimiter = manifest.get('delimiter', '\t')
    require(isinstance(delimiter,str) and len(delimiter)==1, 'Need one-character delimiter')
    tolerance = manifest.get('relative_tolerance', 1e-12)
    require(isinstance(tolerance,(int,float)) and 0 <= tolerance <= 1e-6, 'Invalid relative_tolerance')
    def path(value):
        require(isinstance(value,str) and value, 'Missing file path')
        return (base / value).resolve()
    source_path = path(manifest.get('source'))
    source = indexed(source_path, keys, values+[scope], delimiter)
    source_scopes = {row[scope] for row in source.values()}
    require(source_scopes==set(required), 'Source scopes differ from required_scopes')
    views = manifest.get('views')
    require(isinstance(views,list) and views, 'Need views')
    reports, ids = [], set()
    for view in views:
        name = view.get('id')
        require(isinstance(name,str) and name and name not in ids, 'Missing/duplicate view ID')
        ids.add(name)
        if view.get('cohort'):
            reason = view.get('selection_reason')
            require(isinstance(reason,str) and reason.strip(), f'{name}: subset needs selection_reason')
            cohort = indexed(path(view['cohort']), keys, [], delimiter)
            require(set(cohort) <= set(source), f'{name}: unknown cohort IDs')
            expected = {k: source[k] for k in cohort}
        else:
            expected = source
            reason = 'Complete source universe'
        notes = view.get('empty_scope_notes', {})
        expected_scopes = {row[scope] for row in expected.values()}
        for missing_scope in set(required) - expected_scopes:
            require(isinstance(notes.get(missing_scope),str) and notes[missing_scope].strip(),
                    f'{name}: explain absent scope {missing_scope}')
        files = view.get('actual_tables')
        require(isinstance(files,list) and files, f'{name}: need actual_tables')
        actual = {}
        for value in files:
            part = indexed(path(value), keys, values+[scope], delimiter)
            require(not(set(actual) & set(part)), f'{name}: duplicate record across actual pages')
            actual.update(part)
        require(set(actual)==set(expected),
                f'{name}: record coverage differs; missing={len(set(expected)-set(actual))}, extra={len(set(actual)-set(expected))}')
        for identity,row in actual.items():
            require(row[scope]==expected[identity][scope], f'{name}: altered scope for {identity}')
            for col in values:
                require(equal_value(row[col], expected[identity][col], tolerance),
                        f'{name}: changed {col} for {identity}')
        coverage = {s: sum(row[scope]==s for row in actual.values()) for s in required}
        reports.append({'id':name,'source_records':len(source),'expected_records':len(expected),
                        'actual_records':len(actual),'excluded_from_view':len(source)-len(expected),
                        'selection_reason':reason,'scope_coverage':coverage,
                        'empty_scope_notes':notes,'status':'pass'})
    return {'status':'pass','analysis_effect':'none','FDR_recomputed':False,
            'source_sha256':hashlib.sha256(source_path.read_bytes()).hexdigest(),
            'relative_tolerance':tolerance,'views':reports,
            'claim_limit':'Record/value coverage only; no visual, inferential, or author-approval certification'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',required=True,type=Path)
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    try:
        result=audit(json.loads(args.manifest.read_text()),args.manifest.resolve().parent)
    except (ValueError,KeyError,TypeError,OSError,json.JSONDecodeError) as exc:
        print(json.dumps({'status':'fail','error':str(exc)},ensure_ascii=False))
        return 1
    text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
    if args.out:
        args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(text)
    print(text,end='')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
