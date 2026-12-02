#!/usr/bin/env python3
"""Validate an explicitly declared result inventory before display-coverage QA.

Read local TSV/TSV.gz tables only. Never discover scopes from the source table,
run analysis, recompute FDR, or certify that a filesystem search was exhaustive.
All significance fields, predicates and correction families come from the author.
"""
import argparse
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path


STATUSES = {
    'completed_significant', 'completed_zero_significant', 'not_run',
    'failed', 'partial', 'superseded', 'completed_invalid_models',
}
INPUT_KINDS = {'single_trait', 'mtag_pair'}
EVIDENCE_KINDS = {'enrichment', 'gene_support', 'plan'}
COMPARATORS = {'<', '<=', '>', '>=', '==', '!='}
MISSING = {'', 'na', 'nan', 'none', 'null', 'n/a'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value, label):
    require(isinstance(value, str) and bool(value.strip()), f'{label}: non-empty text required')
    return value.strip()


def count(value, label):
    require(type(value) is int and value >= 0, f'{label}: non-negative integer required')
    return value


def predicate_spec(value, label):
    require(isinstance(value, dict), f'{label}: object required')
    nonempty(value.get('field'), f'{label}.field')
    require(value.get('op') in COMPARATORS, f'{label}: unsupported comparison')
    require(type(value.get('value')) in (str, int, float, bool), f'{label}: scalar value required')
    if type(value['value']) in (int, float):
        require(math.isfinite(value['value']), f'{label}: finite value required')
    if value['op'] in {'<', '<=', '>', '>='}:
        require(type(value['value']) in (int, float), f'{label}: ordered comparison needs numeric value')


def matches(raw, predicate, label):
    """Apply explicit accepted-result predicates; missing cells never pass."""
    text = str(raw).strip()
    if text.casefold() in MISSING:
        return False
    target, op = predicate['value'], predicate['op']
    if type(target) is bool:
        require(text.casefold() in {'true', 'false', '1', '0'}, f'{label}: invalid boolean {text!r}')
        actual = text.casefold() in {'true', '1'}
    elif type(target) in (int, float):
        try:
            actual = float(text)
        except ValueError as exc:
            raise ValueError(f'{label}: invalid numeric value {text!r}') from exc
        require(math.isfinite(actual), f'{label}: non-finite numeric value')
    else:
        actual = text
    if op == '<':
        return actual < target
    if op == '<=':
        return actual <= target
    if op == '>':
        return actual > target
    if op == '>=':
        return actual >= target
    if op == '==':
        return actual == target
    return actual != target


def inspect_table(spec, threshold, base, label):
    require(isinstance(spec, dict), f'{label}.table: object required')
    path = (base / nonempty(spec.get('path'), f'{label}.table.path')).resolve()
    require(path.is_file(), f'{label}: missing result table {path}')
    delimiter = spec.get('delimiter', '\t')
    require(isinstance(delimiter, str) and len(delimiter) == 1, f'{label}: one-character delimiter required')
    filters = spec.get('filters', {})
    require(isinstance(filters, dict), f'{label}: filters must be an object')
    for field, allowed in filters.items():
        nonempty(field, f'{label}.filter field')
        require(isinstance(allowed, list) and allowed and all(isinstance(x, str) for x in allowed),
                f'{label}: filter values must be non-empty string lists')
    keys = spec.get('id_columns')
    require(isinstance(keys, list) and keys and len(keys) == len(set(keys))
            and all(isinstance(x, str) and x.strip() for x in keys), f'{label}: unique id_columns required')
    predicates = spec.get('significance_predicates')
    require(isinstance(predicates, list) and predicates, f'{label}: explicit significance_predicates required')
    for index, predicate in enumerate(predicates):
        predicate_spec(predicate, f'{label}.predicate[{index}]')
    require(any(predicate == threshold for predicate in predicates),
            f'{label}: significance_predicates must contain the declared threshold unchanged')
    validity = spec.get('model_valid_predicates', [])
    require(isinstance(validity, list), f'{label}: model_valid_predicates must be a list')
    for index, predicate in enumerate(validity):
        predicate_spec(predicate, f'{label}.model_valid_predicate[{index}]')
    required_fields = set(keys) | set(filters) | {p['field'] for p in predicates + validity}
    opener = gzip.open if path.suffix == '.gz' else open
    seen, significant, valid_count = set(), 0, 0
    missing_counts = {p['field']: 0 for p in predicates + validity}
    with opener(path, 'rt', encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle, delimiter=delimiter)
        require(reader.fieldnames and required_fields <= set(reader.fieldnames),
                f'{label}: missing table columns {sorted(required_fields - set(reader.fieldnames or []))}')
        for row_number, row in enumerate(reader, 2):
            require(None not in row and all(row.get(k) is not None for k in required_fields),
                    f'{label}: malformed row {row_number}')
            if any(row[field] not in allowed for field, allowed in filters.items()):
                continue
            identity = tuple(row[key] for key in keys)
            require(all(x.strip() for x in identity), f'{label}: empty record ID at row {row_number}')
            require(identity not in seen, f'{label}: duplicate record ID {identity}')
            seen.add(identity)
            outcomes = []
            for predicate in predicates + validity:
                field = predicate['field']
                if str(row[field]).strip().casefold() in MISSING:
                    missing_counts[field] += 1
                outcomes.append(matches(row[field], predicate, f'{label}:{row_number}:{field}'))
            valid = all(outcomes[len(predicates):]) if validity else True
            valid_count += valid
            significant += all(outcomes[:len(predicates)]) and valid
    result = {
        'table': str(path), 'source_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'filters': filters, 'id_columns': keys, 'significance_predicates': predicates,
        'model_valid_predicates': validity, 'observed_tested_count': len(seen),
        'observed_significant_count': significant, 'missing_predicate_cells': missing_counts,
    }
    if validity:
        result.update(observed_valid_model_count=valid_count,
                      observed_invalid_model_count=len(seen) - valid_count)
    return result


def audit(manifest, base):
    require(isinstance(manifest, dict) and manifest.get('schema_version') == 1, 'Unsupported schema_version')
    expected = manifest.get('expected_scopes')
    require(isinstance(expected, list) and expected and all(isinstance(x, str) and x.strip() for x in expected)
            and len(expected) == len(set(expected)), 'Independent, unique expected_scopes required')
    sources = manifest.get('sources')
    require(isinstance(sources, list) and sources, 'Non-empty sources required')
    source_ids = [s.get('id') if isinstance(s, dict) else None for s in sources]
    require(all(isinstance(x, str) and x.strip() for x in source_ids)
            and len(source_ids) == len(set(source_ids)), 'Missing/duplicate source IDs')
    require(set(source_ids) == set(expected),
            f'Inventory scopes differ: missing={sorted(set(expected) - set(source_ids))}, '
            f'extra={sorted(set(source_ids) - set(expected))}')
    groups, reports = {}, []
    for source in sources:
        label = source['id']
        for field in ('method', 'database', 'species', 'unit', 'fdr_family', 'separate_display_group'):
            nonempty(source.get(field), f'{label}.{field}')
        require(source.get('input_kind') in INPUT_KINDS, f'{label}: invalid input_kind')
        require(source.get('evidence_kind') in EVIDENCE_KINDS, f'{label}: invalid evidence_kind')
        status = source.get('completion')
        require(status in STATUSES, f'{label}: invalid completion status')
        tested = count(source.get('tested_count'), f'{label}.tested_count')
        significant = count(source.get('significant_count'), f'{label}.significant_count')
        require(significant <= tested, f'{label}: significant_count exceeds tested_count')
        group = source['separate_display_group'].strip()
        analysis_role = source.get('analysis_role', 'standard')
        nonempty(analysis_role, f'{label}.analysis_role')
        signature = (source['input_kind'], source['species'].strip().casefold(), source['evidence_kind'], source['unit'].strip(), analysis_role)
        require(group not in groups or groups[group] == signature,
                f'{label}: mixed input_kind/species/evidence_kind/unit/analysis_role in display group {group}; use separate_display_group')
        groups[group] = signature
        if status not in {'completed_significant', 'completed_zero_significant'}:
            nonempty(source.get('status_note'), f'{label}.status_note')
        if source['evidence_kind'] == 'plan':
            require(status == 'not_run', f'{label}: a plan cannot be a completed result')
        if status in {'not_run', 'failed'}:
            require(tested == significant == 0 and not source.get('table'),
                    f'{label}: {status} cannot claim observed rows; partial results require partial status')
        if status == 'completed_significant':
            require(tested > 0 and significant > 0, f'{label}: completed_significant needs positive counts')
        if status == 'completed_zero_significant':
            require(tested > 0 and significant == 0, f'{label}: zero-significant needs tested rows and zero significant rows')
        has_models = 'valid_model_count' in source or 'invalid_model_count' in source
        if has_models:
            valid = count(source.get('valid_model_count'), f'{label}.valid_model_count')
            invalid = count(source.get('invalid_model_count'), f'{label}.invalid_model_count')
            require(valid + invalid == tested, f'{label}: model validity counts must sum to tested_count')
            require(significant <= valid, f'{label}: significant_count exceeds valid_model_count')
            if invalid:
                nonempty(source.get('status_note'), f'{label}.status_note')
        if status == 'completed_invalid_models':
            require(has_models and tested > 0 and valid == significant == 0 and invalid == tested,
                    f'{label}: completed_invalid_models requires all tested models invalid and zero significant results')
        if status == 'completed_zero_significant' and has_models:
            require(valid > 0, f'{label}: no valid model cannot be called zero-significant')
        threshold = source.get('threshold')
        if threshold is not None:
            predicate_spec(threshold, f'{label}.threshold')
            require(threshold['op'] in {'<', '<='} and type(threshold['value']) in (int, float)
                    and 0 < threshold['value'] <= 1, f'{label}: threshold must be an explicit P/q cutoff in (0, 1]')
        elif source.get('table'):
            raise ValueError(f'{label}: result table needs explicit threshold')
        else:
            nonempty(source.get('threshold_note'), f'{label}.threshold_note')
        report = {k: source[k] for k in (
            'id', 'method', 'database', 'species', 'input_kind', 'evidence_kind', 'unit',
            'fdr_family', 'completion', 'tested_count', 'significant_count', 'separate_display_group')}
        report['threshold'] = threshold
        report['analysis_role'] = analysis_role
        report['model_validity_count_verified'] = False
        if source.get('table'):
            observed = inspect_table(source['table'], threshold, base, label)
            require(observed['observed_tested_count'] == tested,
                    f'{label}: tested_count mismatch: declared={tested}, observed={observed["observed_tested_count"]}')
            require(observed['observed_significant_count'] == significant,
                    f'{label}: significant_count mismatch: declared={significant}, observed={observed["observed_significant_count"]}')
            if 'observed_valid_model_count' in observed:
                require(has_models, f'{label}: model_valid_predicates need declared validity counts')
                require(observed['observed_valid_model_count'] == valid
                        and observed['observed_invalid_model_count'] == invalid,
                        f'{label}: model validity count mismatch')
                report['model_validity_count_verified'] = True
            elif has_models:
                nonempty(source.get('status_note'), f'{label}.status_note')
            report.update(observed)
        else:
            require(status in {'not_run', 'failed', 'superseded'}, f'{label}: observed result status needs a table')
            require(tested == significant == 0, f'{label}: no table cannot substantiate observed counts')
        if source.get('status_note'):
            report['status_note'] = source['status_note']
        if has_models:
            report.update(valid_model_count=valid, invalid_model_count=invalid)
        reports.append(report)
    return {
        'status': 'pass', 'analysis_effect': 'none', 'FDR_recomputed': False,
        'expected_scopes': expected, 'verified_scopes': len(reports), 'sources': reports,
        'claim_limit': 'Checks declared inventory metadata and local source counts only; does not prove filesystem discovery completeness, inferential validity, display coverage, visual quality or author approval.',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    exit_code = 0
    protected = {args.manifest.resolve()}
    try:
        manifest_path = args.manifest.resolve(strict=True)
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        if isinstance(manifest, dict) and isinstance(manifest.get('sources'), list):
            for source in manifest['sources']:
                if isinstance(source, dict) and isinstance(source.get('table'), dict):
                    path = source['table'].get('path')
                    if isinstance(path, str):
                        protected.add((manifest_path.parent / path).resolve())
        require(not args.out or args.out.resolve() not in protected, 'Report output cannot overwrite the manifest or a source table')
        result = audit(manifest, manifest_path.parent)
    except (OSError, ValueError, TypeError, KeyError, csv.Error) as exc:
        result = {'status': 'fail', 'error': str(exc)}
        exit_code = 1
    text = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    if args.out and args.out.resolve() not in protected:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding='utf-8')
    print(text, end='')
    return exit_code


if __name__ == '__main__':
    raise SystemExit(main())
