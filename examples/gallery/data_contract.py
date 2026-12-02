"""Validate gallery input tables without fitting models or changing results."""
import csv
import math
from pathlib import Path

FIELDS = {
    'forest': ['record', 'label', 'cohort', 'estimate', 'lower', 'upper'],
    'enrichment': ['record', 'term', 'q', 'genes'],
    'circular': ['record', 'gene', 'method', 'support'],
    'heatmap': ['record', 'gene', 'tissue', 'score'],
    'manhattan': ['record', 'chromosome', 'position', 'p', 'label'],
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def number(row, field):
    value = float(row[field])
    need(math.isfinite(value), f'{field} must be finite')
    return value


def validate(kind, rows):
    need(kind in FIELDS, 'Unknown example')
    need(bool(rows), 'Empty input table')
    need(all(set(FIELDS[kind]) <= set(r) for r in rows), 'Missing required columns')
    ids = [r['record'] for r in rows]
    need(all(ids) and len(ids) == len(set(ids)), 'Record IDs must be unique and nonempty')
    for r in rows:
        if kind == 'forest':
            need(bool(r['label']) and bool(r['cohort']), 'Missing label/cohort')
            need(number(r, 'lower') <= number(r, 'estimate') <= number(r, 'upper'), 'Reversed or inconsistent interval')
        elif kind == 'enrichment':
            need(0 < number(r, 'q') <= 1, 'q must be in (0, 1]')
            n = number(r, 'genes')
            need(n > 0 and n.is_integer() and bool(r['term']), 'Need positive integer hit counts and terms')
        elif kind == 'circular':
            need(r['method'] in {'MAGMA', 'TWAS', 'SMR'}, 'Unknown method identity')
            need(number(r, 'support') in {0, 1} and bool(r['gene']), 'Evidence must be supplied binary flags')
        elif kind == 'heatmap':
            number(r, 'score')
            need(bool(r['gene']) and bool(r['tissue']), 'Missing matrix labels')
        elif kind == 'manhattan':
            chrom, position = number(r, 'chromosome'), number(r, 'position')
            need(chrom.is_integer() and 1 <= chrom <= 22 and position.is_integer() and position > 0, 'Invalid illustrative genomic coordinates')
            need(0 < number(r, 'p') <= 1, 'P must be in (0, 1]; zeros cannot be silently capped')
    if kind in {'circular', 'heatmap'}:
        col = 'method' if kind == 'circular' else 'tissue'
        pairs = [(r['gene'], r[col]) for r in rows]
        need(len(pairs) == len(set(pairs)), 'Duplicate matrix cell')
        need(len(pairs) == len({p[0] for p in pairs}) * len({p[1] for p in pairs}), 'Incomplete matrix; missing is not zero')
    if kind == 'manhattan':
        coords = [(r['chromosome'], r['position']) for r in rows]
        need(len(coords) == len(set(coords)), 'Duplicate genomic position')
    return rows


def read(kind, path=None):
    path = Path(path) if path is not None else Path(__file__).parent / 'data' / (kind + '.csv')
    with path.open(newline='', encoding='utf-8') as stream:
        return validate(kind, list(csv.DictReader(stream)))
