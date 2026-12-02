# Reproducible scientific figure examples

These are six **independent** input tables, not six alternative views of one
dataset. Five are explicitly synthetic illustrations; the R example uses the
public `datasets::sleep` observations. None uses unpublished project results.

Each example has a full-size PNG, live-text SVG, vector PDF, CSV source, drawing
code and displayed-data audit. The data are read-only during rendering. The
standalone scripts demonstrate contracts that a routed Skill should preserve;
they do not imply that every suggested Skill was installed or invoked.

| ID | Input / meaning | What is preserved |
|---|---|---|
| forest | Six synthetic estimates and supplied 95% intervals | All points, interval endpoints, cohort identity and a separate numeric column |
| enrichment | Nine synthetic term/q-value/hit-count rows | All terms, including q > 0.05; supplied q values; dot area mapped to hit count |
| circular | Ten fictional gene IDs × three method flags | All 30 binary values; MAGMA/TWAS/SMR rings ordered inside to outside; no causal grading |
| heatmap | Ten fictional genes × six example tissues | All 60 supplied scores, with zero-centred colour; no expression or enrichment estimation |
| manhattan | 1,540 synthetic records over 22 illustrative chromosomes | Every source P and position; three labels are highlights of existing points; no GWAS or LD model |
| paired | Public `datasets::sleep`, 10 subjects × 2 drugs | All 20 vertical values and 10 paired IDs; fixed small horizontal offsets only separate nearby points |

The enrichment reference line is q = 0.05. The Manhattan reference line is
P = 5 × 10⁻⁸, a specified illustration threshold, not a threshold estimated from
these mock records. No P values, FDR corrections or biological findings are
computed. `GENE01`–`GENE10` and the generic tissues are fictional labels.

## Rebuild

From the repository root, with NumPy/Matplotlib available:

```bash
python3 examples/gallery/render.py --outdir ./gallery-python
# Rebuild one illustration only:
python3 examples/gallery/render.py --only circular --outdir ./gallery-circular
```

For the R example, use an existing R installation with ggplot2, svglite, ragg,
jsonlite and their normal dependencies:

```bash
Rscript --vanilla examples/gallery/statistics.R --outdir ./gallery-r
```

Use fresh output directories. Scripts install no packages and contact no
services. Keep `render.py`, `data_contract.py`, `statistics.R` and `data/`
together when moving the example project. DejaVu Sans is the declared example
font, verified on the rendering host; it is not a universal journal requirement.
SVGs share a nominal 160 × 100 mm canvas; PNGs are 1200 × 750. The R Cairo PDF
device rounds its page box to integer points (about 159.81 × 99.84 mm).

## Inspect contracts and published assets

```bash
python3 scripts/gallery_examples.py list --tag omics
python3 scripts/gallery_examples.py list --tag paired
python3 scripts/gallery_examples.py check
```

The catalog records the input kind, suggested routes, IDs, numeric fields,
source/code/export hashes and displayed table. `check` checks the **published**
artifacts and full source-to-display record coverage, including reshaping the
paired table back to its 20 source observations. It verifies format headers and
the presence of live SVG text without embedded raster content. It does not
inspect beauty, certify inference, or assume a source-to-mark audit just because
a file exists. Both renderers separately check their actual artist values;
independent review also inspected the PNG/PDF and source-to-SVG mappings.

Rebuilt exports may have different PDF/SVG metadata timestamps. Do not compare
their whole-file hashes as a statistical equivalence test; compare original
input values, displayed records and artist mappings. Updating a published
example requires updating its catalog only after those checks and actual review.

The paired data's `extra` variable is **additional sleep relative to control,
in hours**; it is not total sleep duration. The same 10 people occur under both
drugs. The R script verifies the bundled table against the installed dataset,
keeps subject-specific display offsets identical across drugs, and performs no
hypothesis test. Source: [official R dataset documentation](https://stat.ethz.ch/R-manual/R-patched/library/datasets/html/sleep.html).

Examples are illustrations and source-traceability demonstrations, not submission
assets or a validation of all 82 routed capabilities. For actual multi-candidate
work on one dataset, use the [comparison workflow](../../references/comparison-workflow.md).
