# daxuan-figure-router

English | [简体中文](README.zh-CN.md)

[![Tests](https://github.com/DaXuanGarden/daxuan-figure-router/actions/workflows/tests.yml/badge.svg)](https://github.com/DaXuanGarden/daxuan-figure-router/actions/workflows/tests.yml)
[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Find the right installed Skill for a scientific figure, keep the project's existing code and language, and bring in plotting, style references and QA only as needed.

The router discovers Skills in user, project and plugin directories. Its reviewed catalog contains **82 plotting and helper capabilities**. This is a routing directory; the default installation targets the **8 priority Skills** below.

## Install and initialize

Requires Python 3.10+, Git and a host that supports Agent Skills. On a fresh machine:

```bash
ROUTER_SKILL="${CODEX_HOME:-$HOME/.codex}/skills/daxuan-figure-router"
git clone https://github.com/DaXuanGarden/daxuan-figure-router.git "$ROUTER_SKILL"
python3 "$ROUTER_SKILL/scripts/bootstrap.py" install --summary
```

Initialization defaults to `core_figures`: it requests all 8 priority Skills, installs the **6 with verified public installation sources**, and preserves existing local copies. The other 2 require legitimate local copies. If either is absent, it is reported as `unavailable` with a blocked action, and initialization exits nonzero; installing the public 6 does not mean all 8 are ready. If the router directory already exists, inspect that installation before updating it.

Inspect the plan or current state without downloading:

```bash
python3 "$ROUTER_SKILL/scripts/bootstrap.py" plan --summary
python3 "$ROUTER_SKILL/scripts/bootstrap.py" status --summary
```

Skill files and plotting runtimes are separate. Optional initialization flags prepare an isolated Python environment or an R library:

```bash
python3 "$ROUTER_SKILL/scripts/bootstrap.py" install --prepare-python python_core --summary
python3 "$ROUTER_SKILL/scripts/bootstrap.py" install --prepare-r r_ggplot --summary
```

R preparation requires an existing `Rscript`. These runtime profiles cover common packages; selected templates may need additional packages, fonts or system tools. Missing restricted Skills still block completion of `core_figures`.

To explicitly expand to all **22 verified public sources**, with the core public 6 installed first:

```bash
python3 "$ROUTER_SKILL/scripts/bootstrap.py" install --profile all_public --summary
```

`all_public` excludes the restricted/unverified 2 and does not complete their local setup. It does not install all 82 catalog entries. See [server setup](references/portable-setup.md) and the [source lock table](references/skill-sources.json) for exact scope and recovery options.

## The 8 priority Skills

| Skill | Role | Source and installation boundary |
|---|---|---|
| `make-sci-data-figures` | Primary: Python figures from tables and suitable chart selection | [Pinned public SKILL](https://github.com/zhoy0409-debug/polish-sci-figures/blob/2687cf3c426c5aa30dfc891d9619e1be73d98cde/skills/make-sci-data-figures/SKILL.md) |
| `easyplot` | Primary: general R/Python plots, including supported maps | [Pinned public SKILL](https://github.com/Rimagination/easyplot/blob/d150e0167f15551cbfb5549076b99c43ad07272a/SKILL.md) |
| `academic-figure-skill` | Primary: scientific figure planning and R/Python templates | [Pinned public SKILL](https://github.com/TingxiYu/academic-figure-skill/blob/1df9940dd01ac939f072b12fe28d6353b79b90f9/SKILL.md) |
| `StatsVisual-Skill` | Primary: R clinical and biostatistical figures | [Pinned public SKILL](https://github.com/WeiLab4Research/StatsVisual-Skill/blob/005d52b6c1d44b8de8d2b6022992d703278cf103/skills/StatsVisual-Skill/SKILL.md) |
| `ggplot2-pub` | Primary: publication figures and edits in R/ggplot2 | [Pinned public SKILL](https://github.com/zhjx19/ggplot2-pub/blob/a69e7f5ce2b72966cbf75616c0531c84293e7093/SKILL.md) |
| `journal-ggplot-stylebook` | Reference: licensed R techniques and style examples | Book-purchaser use on the purchaser's own machine; redistribution is prohibited. Obtain a local copy through the legitimate licensed channel. |
| `r-topjournal-plotting` | Reference: R templates, subject to available local assets | The author's [public source and fixed revision](https://github.com/sunwang115/R-skill/blob/b44cd13dbb5e85219f68da7e4195e41cffe89c93/SKILL.md) are verified; redistribution permission is unverified. Obtain the complete legitimate package through the [author's distribution instructions](https://baozl.com/2026/10/30/r-%e8%af%ad%e8%a8%80%e7%bb%98%e5%9b%be%e4%bb%a3%e7%a0%81skill/). |
| `polish-sci-figures` | Helper: layout, typography, clipping and export QA | [Pinned public SKILL](https://github.com/zhoy0409-debug/polish-sci-figures/blob/2687cf3c426c5aa30dfc891d9619e1be73d98cde/skills/polish-sci-figures/SKILL.md) |

Automatic public installation uses pinned commits, SKILL digests and license evidence. Some differ from the locally reviewed custom versions: read the installed source before use. The router does not replace a custom installation with a same-name public version. A reference Skill is not a ready execution entry point.

## Minimal use

Start a new host session after installation, then ask:

```text
Use $daxuan-figure-router to choose a plot for this results table and render it.
Use $daxuan-figure-router to edit this R forest plot: change only fonts and colors.
Use $daxuan-figure-router to produce 3 different real figures from these accepted enrichment results, keeping the data and FDR unchanged.
```

Read-only CLI discovery can run from your project directory:

```bash
python3 "$ROUTER_SKILL/scripts/skill_index.py" search "forest" --intent create --role primary --language R --limit 4
python3 "$ROUTER_SKILL/scripts/skill_index.py" doctor
```

A search result is a candidate. The selected Skill, exact input contract, entry point and runtime still need checking. `doctor` checks files and paths; it does not certify rendering. More [routing examples](examples/routing.md) and [new-Skill review instructions](references/new-skill-review.md).

## Alternatives, selection and QA

For a comparison, freeze the inputs, statistical definitions and export requirements, then generate **3 distinct real candidates** by default. Record changes in chart form, layout and palette separately; a color-only comparison is `style_only`. After the author selects a direction, refine the existing implementation.

Use the [comparison workflow](references/comparison-workflow.md) to collect actual PNG/SVG/PDF outputs and an offline gallery. Use the [review and refinement workflow](references/review-and-refinement.md) for scientific, layout, palette and export feedback. One editor applies changes; reviews bind to specific rendered versions. Accepting a suggestion does not close an issue: the revised figure needs the responsible review. An environment failure is recorded separately from an author's rejection.

`reviewed_for_delivery` records declared reviews and file-integrity checks. It is not automatic scientific, aesthetic or journal approval. Existing code and language remain the starting point for small edits.

## Examples and verification

![Synthetic estimates rendered in an isolated Python environment](showcase/runtime-smoke.png)

This [runtime smoke example](showcase/runtime-smoke.md) rendered explicitly synthetic estimates into three layouts and PNG/SVG/PDF. It checks supplied plotting values and the comparison pipeline; its QA remains `unreviewed` until actual review. It does not validate every third-party backend.

| Example | What it demonstrates |
|---|---|
| [Accepted-results comparison](examples/comparison/README.md) | Existing plotting and palette Skills, actual candidates, recorded selection |
| [Review cycle](examples/review-cycle/README.md) | Frozen files, attributed feedback, revision and review of the new render |
| [GWAS recipes](examples/gwas/README.md) | Display contracts for completed GWAS/post-GWAS results |
| [Method evidence](examples/method-evidence/README.md) | Synthetic method counts and comparison of encodings |
| [Cluster membership](examples/cluster-membership/README.md) | Synthetic membership mapping across aligned panels |

Run the portable verification suite without installing the catalog's third-party Skills:

```bash
python3 -B "$ROUTER_SKILL/scripts/verify.py"
```

CI checks Python 3.10/3.13; current results are available through the Tests badge. Tests and synthetic demos do not substitute for checking your scientific inputs and actual exported figures.

The [0.6.0 change report (中文)](reports/core-onboarding-20261202.md) records the source checks and setup scenarios.

## Source and execution boundaries

- Retrieval is read-only. Explicit initialization downloads locked public Skill files; runtime flags opt into package preparation. Third-party setup hooks and host services do not run automatically.
- Accepted results keep their supplied estimates, intervals, P values and FDR. Inspect each entry's `analysis_effect`: `refit_or_test` or unknown entries cannot serve as results-only renderers. Some clinical templates fit models and are only appropriate when that analysis is requested.
- Discovery, source review, runtime availability, actual rendering and figure review are separate evidence. Missing assets or services remain explicit blockers; a matching hash is not runtime proof.
- Third-party Skills, templates, fonts and other assets retain their own licenses. This repository does not redistribute their source or grant rights to restricted material.

Details: [capability catalog](references/capabilities.json), [entry contracts](references/routing-records.md), [FigureBrief recipes](references/gwas-figure-recipes.md), [figure memory policy](references/evolution-policy.md), and [changelog](CHANGELOG.md).

## Author and license

Created and maintained by **Daxuan ([DaXuanGarden](https://github.com/DaXuanGarden))**. Original router code and documentation are licensed under [MIT](LICENSE).

Chinese AI practice notes: WeChat public account **大轩的成长花园**.

<img src="assets/daxuan-profile/daxuan_wechat_qr.png" alt="大轩的成长花园 WeChat public account" width="180" />
