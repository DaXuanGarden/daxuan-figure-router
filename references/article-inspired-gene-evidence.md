# Article-inspired gene-evidence figure architecture

This reference is a style-and-routing adapter. It does not import values, thresholds, or
causal claims from the reference article. It only converts its evidence architecture into
explicit routes for accepted MAGMA/TWAS/SMR and PLACO+/coloc results.

Reference article: [Nature Communications 2026](https://doi.org/10.1038/s41467-026-74781-8)
and its [full text and figure captions](https://pmc.ncbi.nlm.nih.gov/articles/PMC13443626/).

## The article pattern to reuse

The article separates six questions:

1. **Study architecture** — what data and analysis stages exist?
2. **Global landscape** — how many signals and how broadly are they shared?
3. **Resolution** — which regions or signals are better resolved?
4. **Gene/function evidence** — which genes and functional classes are supported?
5. **Colocalization/causal prioritisation** — which loci have convergent evidence?
6. **Actionability** — which targets or mechanisms deserve follow-up?

The router should map one question to one hero panel. A compact figure can have one hero panel
and one summary panel; it should not encode all six questions in one heatmap.

## Gene-level route for MAGMA/TWAS/SMR

The accepted-results unit must be declared before routing:

| Unit | Main question | Suitable marks | Never substitute |
|---|---|---|---|
| `gene_outcome` | Which genes are supported for which outcomes? | method-identity dot matrix, circular evidence heatmap | tissue P values or locus PP |
| `gene_outcome_combination` | Which method combinations recur? | mutually exclusive combination bars, UpSet, outcome coverage line | stacked raw method TRUE/FALSE counts |
| `gene_recurrence` | Which genes recur across outcomes? | ranked bars or lollipop | effect size or causal strength |
| `gene_tissue` | Which tissues support a gene? | tissue matrix, tissue dot plot, best-tissue ring | method count across tissues |
| `locus_gene_overlay` | Do locus-level and gene-level evidence meet? | bipartite network or annotated regional plot | physical proximity as proof |
| `cluster_trait` | Which traits are in a multitrait cluster? | membership matrix with separate cluster PP | PP copied into every member cell |

### Recommended panel contract

For the LST–cardiovascular project:

- **Hero**: `gene_outcome`, fixed rows of genes and fixed columns of 16 outcomes. Place
  MAGMA/TWAS/SMR in stable positions or use one ordered support-grade mark. The outcome-category
  strip reuses the global genetic-correlation palette.
- **Summary**: `gene_outcome_combination` or `gene_recurrence`. Use a fixed denominator and state
  whether the count is gene–outcome records or unique genes.
- **Mechanism**: `gene_tissue` or `locus_gene_overlay`, in a separate panel or supplement.
- **Regional evidence**: use the accepted PLACO+/coloc locus tables only; keep PP.H4, HyPrColoc
  posterior probability, ANNOVAR annotation and MAGMA/TWAS/SMR evidence as separate fields.

## Encoding contract

- Method identity: fixed categorical colors or fixed x positions.
- Support grade: ordered lightness or size, e.g. 0–3 methods. It is not an effect size.
- Outcome category: fixed category colors across every figure in the paper.
- Same-tissue TWAS–SMR support: a narrow annotation track or border; it is not a fourth method.
- PLACO+/coloc overlay: an independent outline, star or side annotation; it must be joined by
  the exact `ensembl + trait_pair` key.
- Tissue P/q or effect: only in a `gene_tissue` panel with its own legend and denominator.

## Selection and density rules

Use the complete accepted-results table in the data package. A display subset is allowed only if
the selection rule is declared, reproducible and the complete table remains linked. Examples:

- top recurrent genes: sort by all-three-method outcome-pair count, then same-tissue support,
  then stable gene identifier;
- direct labels: only genes with a declared recurrence or locus-support threshold;
- regional panels: select by pre-specified PP, PLACO+ and single-trait evidence criteria;
- no aesthetic filtering of outcomes, methods or significant records.

## Article-inspired candidate set

For a new accepted gene-level dataset, generate at most three genuinely different candidates first:

1. **Method dot matrix** — best for auditability of individual gene–outcome calls.
2. **Circular evidence heatmap** — best for visual continuity with the project's global ring plot.
3. **Combination/recurrence summary** — best for a compact main or supplementary overview.

If a prior locus overlay exists, generate a separate network or regional panel. Do not turn the
network into the primary evidence matrix unless the number of edges is small enough to trace.

## Required provenance fields

Every render manifest should contain:

```json
{
  "article_adapter": "nature-communications-2026-evidence-architecture",
  "unit": "gene_outcome",
  "source_tables": [],
  "fdr_family": "",
  "denominator": "",
  "method_identity_encoding": "",
  "support_grade_encoding": "",
  "category_palette_id": "",
  "external_join_key": "",
  "claim_scope": "evidence-association",
  "analysis_effect": "none"
}
```

The adapter is considered complete only when the renderer emits a PDF/SVG, a PNG preview, the
display subset table, a full provenance manifest and a QA record. A successful file write is not
visual QA.

## What is deliberately not copied

The article's sample sizes, ancestry composition, metabolite counts, thresholds, fine-mapping
statistics, causal claims and drug-target annotations do not transfer to this project. They must
come from the project's own accepted tables and methods documents.

## Peer-practice notes

The adapter follows the same useful ideas found in current public tools: composable ggplot-based
GWAS plots and post-GWAS panels in [ggwas](https://github.com/bczech/ggwas), regional plots with
gene/LD tracks in [pyLocusZoom](https://github.com/michael-denyer/pyLocusZoom), and a figure-contract
workflow in [data-figure-skills](https://github.com/hybnrwk/data-figure-skills). These are design
references, not runtime dependencies of the router.
