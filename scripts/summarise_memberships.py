#!/usr/bin/env python3
"""Count supplied binary memberships; no testing, FDR calculation or imputation.

One observation is one unit within one group. Methods overlap. Only the exact
membership patterns form disjoint stack segments. Uses the standard library.
"""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


def binary(value):
    if value in (True, 'TRUE', 'True', 'true', '1'):
        return True
    if value in (False, 'FALSE', 'False', 'false', '0'):
        return False
    raise ValueError(f'Expected an explicit binary call, found {value!r}; missing is not false')


def summarise(rows, unit, group, methods):
    if len(methods) < 2 or len(set(methods)) != len(methods):
        raise ValueError('Provide at least two distinct method columns')
    if len(set([unit, group] + methods)) != 2 + len(methods):
        raise ValueError('Unit, group and method columns must be distinct')
    seen, patterns, members = set(), defaultdict(Counter), defaultdict(lambda: defaultdict(set))
    global_members = defaultdict(set)
    for row in rows:
        u, g = row.get(unit), row.get(group)
        if not isinstance(u, str) or not u.strip() or not isinstance(g, str) or not g.strip():
            raise ValueError('Unit and group must be nonempty identifiers')
        if u != u.strip() or g != g.strip():
            raise ValueError('Identifiers must not contain leading or trailing whitespace')
        if (g, u) in seen:
            raise ValueError(f'Duplicate unit within group: {g}, {u}')
        seen.add((g, u))
        calls = tuple(binary(row.get(m)) for m in methods)
        patterns[g][''.join('1' if b else '0' for b in calls)] += 1
        for m, b in zip(methods, calls):
            if b:
                members[g][m].add(u)
                global_members[m].add(u)
    if not seen:
        raise ValueError('No supplied observations')
    groups = []
    for g, counts in patterns.items():
        grades = Counter()
        for bits, n in counts.items():
            grades[bits.count('1')] += n
        union = sum(n for bits, n in counts.items() if '1' in bits)
        method_counts = {m: len(members[g][m]) for m in methods}
        groups.append(dict(group=g, denominator=sum(counts.values()), union=union,
                           method_counts=method_counts, exact_patterns=dict(sorted(counts.items())),
                           support_counts={str(i): grades[i] for i in range(len(methods)+1)},
                           overlapping_method_sum=sum(method_counts.values())))
    return dict(schema_version=1, input_state='accepted_binary_calls', analysis_effect='counts_only',
                unit=unit, group=group, methods=methods, observations=len(seen),
                global_unique_by_method={m: len(global_members[m]) for m in methods},
                stacking=dict(method_counts_are_disjoint=False,
                              valid_segments=['exact_patterns', 'support_counts'],
                              zero_support='retained separately; disclose if omitted from a plot'),
                groups=groups)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--unit', required=True)
    parser.add_argument('--group', required=True)
    parser.add_argument('--methods', nargs='+', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    try:
        with args.input.open(newline='', encoding='utf-8-sig') as stream:
            reader = csv.DictReader(stream, delimiter='\t' if args.input.suffix == '.tsv' else ',')
            fields = reader.fieldnames or []
            if not fields or len(fields) != len(set(fields)):
                raise ValueError('Input headers must be present and unique')
            required = [args.unit, args.group] + args.methods
            if not set(required).issubset(fields):
                raise ValueError('Input is missing required identifier/method columns')
            result = summarise(reader, args.unit, args.group, args.methods)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    except (ValueError, OSError) as exc:
        parser.exit(2, f'{exc}\n')
    print(json.dumps(dict(ok=True, observations=result['observations'], groups=len(result['groups']))))


if __name__ == '__main__':
    main()
