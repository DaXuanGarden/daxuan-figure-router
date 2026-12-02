# Evidence plate brief

This synthetic brief checks the contract used for a multi-method gene-evidence
plate. It contains no research results and does not run a renderer.

```bash
python ../../scripts/evidence_brief.py validate --brief evidence-brief.json --json
```

The hero panel uses `gene×trait-pair`; the summary deliberately changes to
`trait-pair` and declares that change. Because methods overlap, a stacked
encoding would require an explicit `stacking_mode`.
