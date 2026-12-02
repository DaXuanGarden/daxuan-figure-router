# daxuan-figure-router

[![Tests](https://github.com/DaXuanGarden/daxuan-figure-router/actions/workflows/tests.yml/badge.svg)](https://github.com/DaXuanGarden/daxuan-figure-router/actions/workflows/tests.yml)
[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

不用记住几十个绘图技能的名字：按当前任务找到合适的已有技能，再继续绘图。

Route installed scientific figure skills, preserve existing code and language choices, and load only the capabilities the task needs.

**作者与维护者：** Daxuan（[DaXuanGarden](https://github.com/DaXuanGarden)）

处理本机技能的发现、选择和交接。已有代码的小修改直接沿用；新图按输入状态、语言、领域、图型和输出要求选主技能；配色、模板和终检只在需要时加入。

本版已核验 82 项绘图与辅助能力，并扫描用户、项目和插件中的全部 Skill。
新服务器可按固定来源补齐公开依赖，保留已有定制版，再准备独立 Python/R 环境。
[覆盖与安装说明](references/portable-setup.md)区分文件安装、运行环境和实际出图验证；
[0.5.0 打磨报告](reports/portable-setup-release-20261202.md)记录改动与验证边界。

![Fresh isolated Python environment rendering supplied synthetic estimates](showcase/runtime-smoke.png)

上图由本版新建的独立 Python 环境实际生成，输入为四行明确标注的合成估计及区间。
同一输入产生三种候选及 PNG/SVG/PDF，并逐项核对绘图值；
[复现命令与验证记录](showcase/runtime-smoke.md)。它验证基础绘图环境与比较链路，
不代表所有第三方后端或科研图件已通过审阅。

新装技能或来源更新后，`python scripts/skill_index.py review <名称>` 生成有界、只读的核验包。精读当前来源后再登记能力；检索命中、实际运行和成图审阅分别留证。[核验与回放流程](references/new-skill-review.md)已覆盖新增的 SciPilot 及更新后的配色技能。

同一份数据想看不同画法：先给 3 个差别明确的真实方案，锁定原始数值和统计定义，再让作者选方向精修；支持图型比较，也支持显式的纯样式比较。

综合多个 Skill 打磨一张图时，用[评审与修改复核](references/review-and-refinement.md)：让科学、版式、配色和导出各负责自己的问题，记录建议为何采纳、修改了哪版、是否重新看图解决。一个绘图者统一修改，保留原代码与语言。小改图继续走短路线。

```bash
python scripts/review_cycle.py init --run comparison-run --id candidate-a --outdir review-a
# 由实际审阅者和绘图者依流程添加意见、取舍和新渲染后：
python scripts/review_cycle.py check --run review-a --for-delivery
python scripts/review_cycle.py report --run review-a
```

生成离线修改前后对照页和问题清单；`reviewed_for_delivery` 是所声明复核及文件核验完成，不是自动审美或期刊认证。示例见 [review-cycle](examples/review-cycle/README.md)。

## 多方法证据图，不再反复换一种单色

先核对方法计数是否重叠，再实际比较分组柱、互斥堆积和固定方法位置的证据标记。
继承同论文的性状分类色，方法身份与证据等级各用合适的编码；删除冗余标题以收紧版式。
[设计合同与计数命令](references/evidence-design.md)提供可执行入口；不会重新计算 FDR。

参考高水平论文组织 MAGMA/TWAS/SMR 基因证据时，使用[文章式基因证据架构](references/article-inspired-gene-evidence.md)：先区分 `gene×outcome`、`gene×tissue` 和 `locus×trait`，再把方法交集、重复基因、组织证据和共定位区域拆成不同面板。该适配器只迁移证据组织方式，不迁移参考文章的统计阈值或科学结论。

证据图进入绘图前，可用文章级 brief 校验单位、分母和方法重叠：

```bash
python scripts/evidence_brief.py validate \
  --brief examples/evidence-plate/evidence-brief.json --json
```

这个检查只验证展示合同，不读取或重算研究结果。

![Synthetic method-count comparison](examples/method-evidence/preview.svg)

[可复现的合成示例](examples/method-evidence/README.md)：颜色代表方法身份或支持等级，计数从实际二值输入生成；不是研究结果。

## 让“共享哪些性状”沿同一行读清楚

保留已认可的点阵和 PP 棒棒糖，用中性隔行带引导横向阅读；区域/簇、候选 SNP、成员集合及基因证据分别追溯到来源。路由器负责交接和数据映射核验，实际 R/Python 绘图代码继续沿用。

![Synthetic shared-cluster illustration](examples/cluster-membership/preview.svg)

以上是**明确标注的合成示例，不是研究结果**。查看 [示例及运行命令](examples/cluster-membership/README.md)、[专题合同](references/multitrait-colocalization.md) 和 [本轮打磨报告](reports/multitrait-colocalization-polish-20261110.md)。只需 Python 标准库即可复现示例并检查成员映射。

## 安装

需要 Python 3.10+ 和 Git；检索脚本没有第三方 Python 依赖。在已安装 Codex 的机器上，全新安装：

```bash
git clone https://github.com/DaXuanGarden/daxuan-figure-router.git "${CODEX_HOME:-$HOME/.codex}/skills/daxuan-figure-router"
```

公开发布后的标准安装入口为：

```bash
npx skills add DaXuanGarden/daxuan-figure-router --skill daxuan-figure-router --yes
```

本包借鉴并遵循 [Qiaomu Skill Publisher](https://github.com/joeseesun/qiaomu-skill-publisher)
的证据、评估和发布边界。发布版本、CI 状态和安装验证以远程仓库为准。

版权信息：Copyright (c) Daxuan（DaXuanGarden）。

## Prerequisites

- [ ] Python 3.10+
- [ ] Git（仅用于完整安装或发布）
- [ ] 目标绘图 Skill、R/Python 后端和字体按各自项目需要安装

## 作者与公众号

本 Skill 由 Daxuan（DaXuanGarden）开发与维护。中文 AI 实践分享见公众号「大轩的成长花园」：

<p><img src="assets/daxuan-profile/daxuan_wechat_qr.png" alt="大轩的成长花园公众号二维码" width="420" /></p>

下面的“关于向阳乔木”是公开的个人资料与内容渠道信息，不改变本仓库的作者归属。

<!-- qiaomu-profile:start -->
## 关于向阳乔木

向阳乔木（乔向阳 / Joe）是一位实践型 AI 产品与内容创作者，长期把前沿 AI 变化转译成可复用的工作流、产品判断、AI 编程实践、AI 搜索实践和 GEO/AI 营销方法。

- 个人网站: https://qiaomu.ai
- 博客: https://blog.qiaomu.ai
- X: https://x.com/vista8
- GitHub: https://github.com/joeseesun/
- 微信公众号: 向阳乔木推荐看

### 支持与关注

| 打赏支持 | 微信公众号 |
|---|---|
| <img src="assets/qiaomu-profile/qiaomu_reward_qr.png" alt="向阳乔木打赏二维码" width="180" /> | <img src="assets/qiaomu-profile/qiaomu_wechat_public_account_qr.jpg" alt="向阳乔木推荐看公众号二维码" width="180" /> |
| 感谢支持乔木持续分享 AI 实践 | 扫码关注「向阳乔木推荐看」 |

<!-- qiaomu-profile:end -->

## License

本路由器原创代码和文档采用 [MIT License](LICENSE)；第三方绘图 Skill、字体、模板和
素材继续遵循各自许可证。

已有同名目录时不要直接覆盖，先确认它是独立安装副本还是 Git 克隆。新会话中可调用 `$daxuan-figure-router`；也可以直接引用安装目录中的 `SKILL.md`。

**第三方 Skill 源码不随本仓库重新分发。** 能力目录登记 82 项已审阅的绘图及辅助能力，
来源锁表目前提供 22 个可选公开安装来源；数量与完整状态以 JSON 清单为准。
路由器选择当前机器上实际存在且适合任务的技能。模板、运行时和服务各自遵循原许可证。

## 给同事补齐绘图技能

安装后，新服务器可运行以下命令；已有技能会跳过：

```bash
ROUTER_SKILL="${CODEX_HOME:-$HOME/.codex}/skills/daxuan-figure-router"
python "$ROUTER_SKILL/scripts/bootstrap.py" plan
python "$ROUTER_SKILL/scripts/bootstrap.py" install --prepare-python python_core
```

这个显式初始化入口默认安装 `all_public`，并可选准备独立 Python 环境；
R 用户可加 `--prepare-r r_ggplot`（需已有 Rscript）。按需安装使用 `--profile r_starter`
或 `--skill easyplot`。范围完整检查用 `--profile current_complete`，会明确报告不能安装的项。
`plan`/`status` 只读。底层 `skill_bundle.py` 仍只装文件、默认不下载，兼容原接口。
新装公开版本若不同于已核验本地版本，会要求复读来源，不能冒充定制版。
慢网络可用 `--runtime-timeout 900`；已有兼容 wheel 集合时用 `--wheelhouse` 离线准备，
环境回执可在后续 `status` 中重新检查。
详见 [新服务器配置](references/portable-setup.md)和 [底层安装接口](references/skill-bootstrap.md)。

## 使用示例

你可以直接这样说：

在 Codex 中调用：

```text
用 $daxuan-figure-router 看看这份数据适合画什么图，然后完成绘图。
用 $daxuan-figure-router 修改这份 R 森林图脚本，只调整字号和配色。
用 $daxuan-figure-router 给已有 TWAS 结果选择合适的绘图技能，保留 R。
用 $daxuan-figure-router 把这份组织富集结果简化，给我 3 种明显不同的实际图，保留相同数据和 FDR。
```

自动技能选择保持启用。已安装的技能通常会在新会话中发现，也可以用绝对路径引用本目录的 `SKILL.md`。

更多请求与职责安排见 [路由示例](examples/routing.md)。

## 验证

```bash
python3 scripts/figure_brief.py validate --brief path/to/brief.json --check-paths
python3 scripts/verify.py
```

### Troubleshooting

- `review_required`：先补齐输入表、基因组版本、祖源、阈值或注释来源，再生成候选图。
- `analysis_effect` 不是 `none`：该入口可能会重跑上游统计，不能直接用于已验收结果的样式比较。
- renderer 或字体缺失：记录 `degraded`/`missing evidence`，不要把文件导出成功写成真实渲染已验证。
- 只有一个候选图：先检查 FigureBrief 是否声明了足够的表达目的；颜色变化单独归为样式变体。

GWAS/MTAG/PLACO+/coloc/MR 等已完成结果的图形合同、候选图比较和合成演练见
[GWAS figure recipes](references/gwas-figure-recipes.md) 与
[GWAS recipe dry-run](examples/gwas/README.md)。这些配方只负责展示已验收结果，
不会重新运行上游统计分析。

## 同一数据的候选图

作者要求“给几种形式/样式比较”时，使用 [comparison workflow](references/comparison-workflow.md)：先冻结输入与科学合同，再由已有绘图 Skill 生成真实 PNG/SVG/PDF，最后用离线 gallery 供作者选择。默认先给 **3 个**差别明确的方案，选中后再精修；不同图型、版式和色板分开记录。新 brief 以 `comparison_mode: alternative_forms` 及候选 `encoding` 声明差异，仅换色时使用 `style_only`。P-only 显著性图不会伪装为效应森林图。一个可运行的 accepted-results forest 示例见 [showcase](showcase/README.md)。

```bash
python "$ROUTER_SKILL/scripts/comparison.py" plan --brief brief.json --outdir comparison-run
# 由选中的现有绘图 Skill 生成 results.json 后：
python "$ROUTER_SKILL/scripts/comparison.py" assemble --plan comparison-run/plan.json --results results.json
python "$ROUTER_SKILL/scripts/comparison.py" check --run comparison-run
python "$ROUTER_SKILL/scripts/comparison.py" select --run comparison-run --id candidate-id --reason "作者选择理由"
```

`comparison.py` 不执行 JSON 中任意命令；阻塞候选、未审阅和 QA 失败都保留原因。选择记录只表示待精修，不代表投稿就绪。

要求“全部结果、多尝试几种图型”时，另遵循 [完整结果图册合同](references/result-atlas.md)：先列出所有数据库和零显著来源，再固定可比较的记录集合；可生成 4–6 种有不同阅读用途的真实表达，并交付可阅读的完整表、静态预览和矢量图。页数、颜色或导出格式不计为新图型。使用 `scripts/display_coverage.py --manifest coverage_manifest.json --out coverage_report.json` 核对每页实际绘图记录、原始 P/q 和未显示范围；覆盖通过不等同于视觉审阅通过。

## 有边界的灵感与自进化（C 版）

如果你希望把论文参考图、候选选择和反复出现的失败原因沉淀成自己的绘图审美，可以为每个项目建立一个独立的 Figure evolution memory：

```bash
python "$ROUTER_SKILL/scripts/evolution.py" init --memory ./figure-memory
python "$ROUTER_SKILL/scripts/evolution.py" add-reference \
  --memory ./figure-memory --id circ-01 \
  --title "Trait-locus-gene circular figure" \
  --kind reference-image --source-url https://example.org/figure \
  --tag circular --tag trait-locus-gene
python "$ROUTER_SKILL/scripts/evolution.py" record-choice \
  --memory ./figure-memory --variant-id circular-gene \
  --reason "关系层次更清楚" --prefer arc-links --avoid dense-labels
python "$ROUTER_SKILL/scripts/evolution.py" record-failure \
  --memory ./figure-memory --area legend \
  --reason "图例裁切" --action "调整为图下独立图例带"
python "$ROUTER_SKILL/scripts/evolution.py" gallery \
  --memory ./figure-memory --out ./figure-memory/gallery.html
python "$ROUTER_SKILL/scripts/evolution.py" summary --memory ./figure-memory
```

这套记忆是追加式 SHA-256 哈希链，包含参考图、作者偏好、失败原因和待审阅规则提议。
参考图只作为结构/风格参考，不作为数据或统计证据；工具不联网下载图片、不修改任何
Skill 或科研脚本、不自动改变 P 值/FDR/PP.H4/clumping/基因注释，也不自动推送 GitHub。
只有作者确认某条 `propose-rule` 后，维护者才会在普通代码审阅流程中实现它并补充测试。
完整边界和事件字段见 [evolution policy](references/evolution-policy.md)。

### GWAS FigureBrief

项目有多种已完成 GWAS/post-GWAS 结果时，建议先保存一份版本化 FigureBrief，
再进入同一数据的候选图比较。FigureBrief 固定科学问题、结果来源、候选图目的、
ANNOVAR/coloc/PLACO+ 等证据边界和导出要求；它不替代上游统计脚本，也不改变任何
P 值、FDR、clumping 或共定位阈值。

```bash
python "$ROUTER_SKILL/scripts/figure_brief.py" validate --brief path/to/brief.json
# 项目级 brief 可声明 project_root，再检查真实输入文件：
python "$ROUTER_SKILL/scripts/figure_brief.py" validate --brief path/to/brief.json --check-paths
python "$ROUTER_SKILL/scripts/figure_brief.py" list-recipes
```

当前 recipe 覆盖 global/local genetic correlation、PLACO+、PLACO+–coloc shared loci、
MR 和 gene-level 图形。每个 recipe 都声明 `analysis_effect: none`，并明确要求把候选
基因注释与因果基因结论分开。`--check-paths` 是可选的项目文件存在性检查；默认只校验
可移植的结构合同。

## 只读检索

需要 Python 3.10+，无第三方 Python 依赖。在项目目录运行，以便发现项目内技能：

```bash
ROUTER_SKILL="${CODEX_HOME:-$HOME/.codex}/skills/daxuan-figure-router"
python "$ROUTER_SKILL/scripts/skill_index.py" search "forest 森林图" --intent create --role primary --language R --limit 4
python "$ROUTER_SKILL/scripts/skill_index.py" show gwas-figure
python "$ROUTER_SKILL/scripts/skill_index.py" search "配色 palette" --intent palette
python "$ROUTER_SKILL/scripts/skill_index.py" vocabulary
python "$ROUTER_SKILL/scripts/skill_index.py" doctor
```

`search`/`list` 默认返回精简摘要；`show` 或 `--details` 展开完整信息。JSON结果包含准确路径、命中依据、过滤诊断和核验状态。依赖原有完整JSON结构的脚本应使用 `--details`。检索命中只是候选；路由 Skill 还会核对用户要求并读取被选技能原文。`doctor` 检查登记路径和文件，不能证明绘图依赖已安装或模板已跑通。

用户点名技能时优先用 `show` 无过滤查找。带过滤的查询把新装、迁移或源文档更新后命中的未知能力单列为有界 `review_candidates`，默认最多3项，可用 `--review-limit` 调整。这些候选需要复读原文，**不代表语言兼容或可以执行**；旧卡片不再作为当前能力的筛选依据。已核验且明确不兼容的能力不会混入这个分支。

`vocabulary` 展示实际可用的领域、任务标签和意图。`generic`→`general`、`clinical`→`medical` 有明确别名映射；未知领域或标签给出诊断。普通forest/map词不自动证明GWAS领域，常见中文图词会提取检索词，英文独立词优先于子串命中。

已有图要求“收紧/紧凑/减少留白”时，可用 `紧凑子图 compact subplot whitespace 标签避让 图例布局` 检索；这类改图先保留结果合同，再按最终物理尺寸减重复标注和空隙。子图不默认缩小字号；完整结果可放在配套表中，避免将所有名称挤入主图。

`--language` 约束要继续编辑/生成的数据图源代码。配色、QA、PPT重建和参考检索使用对应 `--intent`，避免把R源图的语言限制错误套到所有助手。后端与SVG/PPTX等输出形式分别记录。

查找新数据图的主执行者可加 `--role primary`，配色或QA任务按其职责检索。没有具体检索词时，未知候选仅报告待核验数量和补词提示，避免从全部安装技能中任意推荐。

能力摘要是首次整理时的参考快照。`source_hashes` 只核对文件内容版本；其他版本或换行差异可能产生 `review_required`，含义是需要复读原文，不代表安装损坏。摘要中的历史资源状态不代表其他机器的状态，CLI 会重新检查本机文件。

默认查找 `$CODEX_HOME/skills`（未设置时为 `~/.codex/skills`）、`~/.agents/skills`、当前项目的技能目录和 Codex 插件缓存。新技能不用先改注册表也能被搜索到，但能力状态为未精读；新增或更新后再次检索即可，不维护后台索引。

仅查询自定义根时重复传入 `--root /path/to/skills`；配合 `--catalog /path/to/catalog.json` 可使用自己核对过的相对路径与卡片。卡片按准确路径绑定，不会因为同名就自动套用。迁移后未重新绑定的技能仍可发现并精读，不能继承旧路径的已核验状态。

## 从技能到具体代码

部分高频能力带 `entry_points`：标明具体unit/模板、后端、输入类型、分析行为、来源和输出。选中后仍读取当次原文及入口：

| 请求 | 合适的安排 |
|---|---|
| 已有R森林图，只改字号和颜色 | 修改原代码，允许没有额外主技能 |
| 已完成MAGMA，用R画gene-level Manhattan | 找gwas-figure的通用R入口，核对P/FDR和阈值；不因历史Python adapter换语言 |
| 已有HR/CI，只要Lancet样式 | 借布局或改原代码；不直接运行会从生存数据拟合Cox的原项目模板 |
| R图截图转可编辑PPTX | 按重建职责查入口；R来源不要求PPT工具也用R后端 |
| 中国站点地图 | 查easyplot的地图函数和经纬度合同；map与heatmap不同 |

入口文件存在、hash相同，都不能证明运行环境或本次数据合同成立。输入是已完成结果时，`refit_or_test` 或未知分析行为的入口不得直接执行。详见 [路由记录与入口合同](references/routing-records.md)。

## 验证与边界

单一验证入口，无需安装清单中的第三方技能或访问网络：

```bash
python -B "$ROUTER_SKILL/scripts/verify.py"
```

验证覆盖临时目录发现、源变更、新装/迁移、词表、中文与领域检索、只读性，以及能力/验收合同和错误路由记录。CI在Python 3.10、3.13运行同一入口。测试数量以实际日志为准。

`test-prompts.json` 保存语义路由验收提示。独立演练记录可用以下命令检查覆盖和机械边界：

```bash
python "$ROUTER_SKILL/scripts/check_routes.py" --prompts "$ROUTER_SKILL/test-prompts.json" --records /path/to/route-records.json
```

记录校验会检查主技能、语言、显式选择、禁止动作，以及合理的“直接改原码”路线。自由文本科学条件和真实原文读取仍需独立审阅；通过记录检查不等于模型每次都会重现该路线，更不代表科研图已经渲染。仓库内的 [合成输入示例](examples/fixtures/) 用于编辑/路由演练，全部是模拟值，不包含真实研究数据。

只读检索不执行代码或联网；明确初始化才下载锁表中的技能文件，带运行环境选项才准备独立包环境。
实际绘图仍进入所选技能后执行；宿主服务、字体及未审阅的第三方安装脚本不会随初始化自动运行。

本地能力摘要与已知限制见 [capabilities.json](references/capabilities.json)，实际文件和所选技能原文优先。后续只按真实误路由修正规则；视觉灵感、文献检索和项目工作台留待后续需要时开发。

本仓库的原创代码与文档采用 [MIT](LICENSE) 许可证。第三方技能仍适用各自的许可证，能力摘要不授予其源码或素材的使用权。版本变更见 [CHANGELOG.md](CHANGELOG.md)。
