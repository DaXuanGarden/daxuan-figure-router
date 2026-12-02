# daxuan-figure-router Skill 打磨报告：文章式基因证据架构

日期：2026-11-12  
对象：`~/.codex/skills/daxuan-figure-router`  
参考文章：[Nature Communications 2026](https://doi.org/10.1038/s41467-026-74781-8)；[全文与图注](https://pmc.ncbi.nlm.nih.gov/articles/PMC13443626/)

## 1. 验料结果

挑战1 - 真实问题：成立。用户需要把多种 GWAS/post-GWAS 结果组织成可发表图，并避免把不同统计单位混在一张图中。

挑战2 - 独特角度：唯一性来自项目内已验收结果、LST–心血管分类色板、MAGMA/TWAS/SMR 证据合同和既有环形图资产的组合；它不是通用的“把数据画漂亮”，而是保留上游统计语义的 GWAS 图形路由器。

挑战3 - 安装理由：用户可以用自然语言提出“画基因证据图/区域图/环形图”，路由器会先检查单位、FDR、阈值、注释来源和输出合同，再交给正确的绘图入口，减少重复返工和误读。

挑战4 - 公共传播性：已有真实的 PDF/SVG/PNG、合成示例、comparison workflow 和多性状成员示例；本轮新增文章式基因证据 reference。缺口是缺少自动录制的 30 秒 GIF 和远程仓库活体产物。

验料结论：好料，继续打磨。

## 2. 访行记录

| 同类工具/Skill | 类型 | 可学的手艺 | 不能照搬的点 |
|---|---|---|---|
| [ggwas](https://github.com/bczech/ggwas) | 直接/ GWAS R 绘图 | 把 Manhattan、regional、colocalization、fine-mapping、forest 等拆成可组合函数，并提供期刊主题 | 它是绘图库，不知道本项目的 FDR 家族、LST 分类和证据边界 |
| [pyLocusZoom](https://github.com/michael-denyer/pyLocusZoom) | 直接/区域 GWAS | 区域图、LD、基因轨道和多性状叠加有明确输入配置 | 不能把它的 locus-level 输入当成 MAGMA/TWAS/SMR gene-level 输入 |
| [ComplexHeatmap](https://jokergoo.github.io/ComplexHeatmap-reference/book/) | 间接/矩阵与圆形热图 | 注释轨道、排序、分层和图例可以由对象显式声明 | 它不提供本项目的统计审计、方法交集和 claim boundary |
| [data-figure-skills](https://github.com/hybnrwk/data-figure-skills) | 手艺/科学图 Skill | 先写 figure contract、锁定颜色卡、保留数据和导出审计 | 需要适配本项目的 GWAS 统计对象与本机路由器，而不是照搬通用模板 |
| [scientific-figure-making](https://github.com/guoyingwei6/scientific-research-skills/tree/main/scientific-figure-making) | 手艺/多面板科研图 | 先确定科学问题、证据层级和图型，再生成多面板矢量输出 | 其通用 R/Python 入口不能替代本项目已有脚本和输入合同 |
| [academic-figure-skill](https://github.com/TingxiYu/academic-figure-skill) | 手艺/出版 QA | 预检、统一字体、矢量导出、真实渲染 QA 闭环 | 不能把出版风格当成统计验证，也不能改变项目阈值 |

## 3. 生态位判断

纵向结论：路由器已从“找一个绘图 Skill”演变成“把已验收 GWAS 结果交接给正确 renderer，并保留科学合同”。下一阶段应继续强化结果单位和证据层级，而不是堆更多图型。

横向结论：同类工具的优势分别来自图型覆盖、区域图细节、热图注释、可编辑导出和首屏 showcase。它们普遍不会替项目管理 FDR 家族、method overlap、same-tissue 元数据和 claim scope。

交叉洞察：真正该抢的生态位是“可审计的 post-GWAS 证据图路由”，尤其是 `gene×outcome`、`gene×tissue`、`locus×trait` 之间的边界管理。

一句话新定位：**把已验收的 GWAS/post-GWAS 结果变成可追溯、可编辑、不会混淆统计单位的论文图。**

## 4. 过尺结果

### 结构尺与实测尺

`check-skill-repo.sh`：PASS 10，WARN 3，FAIL 0。WARN 为缺少 `.claude-plugin/marketplace.json`、缺少 demo GIF/视频和 README 缺少 skills.sh 徽章。

路由器回归测试：`134 passed, 135 subtests passed`。

本轮真实项目回放：

- 输入：186,167 条 gene–outcome evidence、11,704 个基因、16 个结局；
- 方法组合：MAGMA 4,300、TWAS 20,609、SMR 526、三方法 10,759 条记录；
- PLACO+–coloc 精确交集：34 个 gene–outcome 单元、27 个基因；
- 输出：C1 方法景观、C2 位点支持网络、C3 重复基因排序以及六宫格候选总览；
- 每张新图均输出 PDF、SVG、PNG 和数据子表；脚本未重算 FDR、P 值、PP 或上游模型。

### 九维评分（改动前基线）

| 维度 | 权重 | 得分 | 证据 | 最大短板 |
|---|---:|---:|---|---|
| Frontmatter 与触发条件 | 7 | 7 | SKILL.md、README 和 trigger cases | 无 |
| 工作流清晰度 | 12 | 11 | 路由、FigureBrief、比较流程 | 文章级基因配方此前分散 |
| 失败模式编码 | 12 | 11 | review_required、单位和统计边界 | 缺少文章式面板失败示例 |
| 检查点设计 | 6 | 6 | manifest、audit、QA 合同 | 活体渲染仍需项目侧执行 |
| 可执行具体性 | 17 | 16 | CLI、recipes、comparison.py | 图形单元仍需更多 gene-level 示例 |
| 资源整合度 | 4 | 4 | references、scripts、examples | 缺少 demo GIF |
| 整体架构 | 12 | 11 | 单主控、助手职责和语言保真 | 外部适配器较多 |
| 实测表现 | 23 | 18 | 134 个回归测试和真实项目回放 | runtime/字体/Illustrator 活体验证未全部完成 |
| 反例与黑名单 | 7 | 6 | evidence-design、local architecture 合同 | 可再增加“效应/PP/支持数错配”样例 |
| **总分** | **100** | **90** |  |  |

本轮新增 reference、项目真实回放和三类候选图后，**预估达到 94/100**；该分数仍标注为预估，直到远程仓库活体安装和跨 runtime 回放完成。

## 5. 差距清单

### P0

- 将 `gene_outcome`、`gene_tissue`、`locus_trait` 写进每个 FigureBrief，禁止通过列名猜单位。
- 将方法身份、支持等级、结局分类和 PLACO+/coloc overlay 分为独立视觉通道。
- 所有文章式候选都要同时保留 PDF/SVG/PNG、显示子表、manifest 和 QA。

### P1

- 增加真实 gene-level showcase GIF 或短视频。
- 增加一个包含 MAGMA/TWAS/SMR、same-tissue 和 PLACO+ overlay 的最小可运行 fixture。
- 增加字体、透明背景和 Illustrator 导入的活体验证。

### P2

- 增加不同文章架构的可选模板，例如“主图 + 机制补图”和“环形总览 + 区域图”。
- 将项目级全局色板注册为可查询 palette ID。

与同行相比最缺的三件事：真实可运行 showcase、跨 runtime 活体验证、gene-level 多层输入的最小 fixture。

最有机会打穿的三件事：GWAS 统计单位合同、方法交集不误算、与全局/局部遗传相关性共用的项目色彩和排序语义。

## 6. 三个打磨方向

### 方案 A：细修

把文章式 reference、gene-level FigureBrief 字段、失败样例和 README 快速入口补齐。优点是风险最低，适合立即推广；缺点是 showcase 仍不够强。

### 方案 B：精雕（推荐）

保留 A，并增加一个真实 MAGMA/TWAS/SMR fixture、C1/C2/C3 三种候选渲染、字体/透明度 QA 和结果卡片。它能把“路由正确”变成“跑完有可见产物”。

### 方案 C：开套件

在 B 的基础上拆出 `gene-evidence`、`locus-coloc`、`regional-plot` 三个稳定单元，并提供跨 R/Python 的同一输入合同。优点是传播性最高；风险是维护成本和版本兼容显著上升。

推荐：先完成方案 B，验证真实数据和安装路径，再考虑方案 C。

## 7. 本轮已完成的改写

- 新增 [article-inspired-gene-evidence.md](../references/article-inspired-gene-evidence.md)：文章式证据架构、单位合同、编码合同、候选菜单和 provenance 字段。
- 更新 `SKILL.md`：新增文章式基因证据路由规则。
- 更新 `README.md`：新增文章适配器入口和统计边界说明。
- 更新 `CHANGELOG.md`：登记 2026-11-12 版本变化。
- 项目中新增真实候选图与总览：`gene_evidence_figures_20261112_article_inspired/`。

## 8. 执行计划

### 24 小时内

- [x] 文章全文和图注审计。
- [x] 真实 MAGMA/TWAS/SMR 数据回放。
- [x] 生成三类候选图和总览 PDF。
- [x] 写入文章适配器与项目报告。

### 3 天内

- [ ] 为 gene-level renderer 增加最小 fixture 和输入 schema 失败测试。
- [ ] 在最终物理尺寸检查字体、透明背景、图例和长基因标签。
- [ ] 用 `figure_brief.py` 对主图和补充图分别建立项目 brief。

### 7 天内

- [ ] 完成一次跨机器/跨 runtime 安装回放。
- [ ] 录制一个从 accepted-results 到候选图总览的 showcase。

### 本轮不做

- 不修改上游 GWAS、FDR、MAGMA、TWAS、SMR、PLACO+ 或 coloc 结果。
- 不把参考文章的参数、样本量或因果结论移植到本项目。
- 不自动修改全局 Skill 的统计阈值或自动推送 GitHub。

## 9. 出师证书（本轮）

```text
┌─────────────────────────────────────────────┐
│ 出师证书 · 鲁班工坊                         │
│ 作品：文章式 GWAS gene-evidence 路由适配器 │
│ 过尺：90/100 基线 → 94/100 预估              │
│ 定位：把已验收结果变成可追溯论文图           │
│ 绝活：严格区分 gene×outcome、gene×tissue、locus×trait │
│ 下一步：真实 fixture + 跨 runtime 活体验证   │
└─────────────────────────────────────────────┘
```

## 10. 回炉清单

- 持续观察：ggwas 的 post-GWAS 图型、pyLocusZoom 的区域图和 data-figure-skills 的数据/导出合同。
- 迭代纪律：每次新增规则都要有一个真实输入回放、一个失败测试和一张可见产物；不因“图更好看”改变统计筛选。
- 下一轮入口：gene-level 最小 fixture、跨 runtime 安装、字体/透明矢量活体验证。
- 当前 Skill 目录不是 Git 仓库，因此本轮无法形成 commit/push；改动已直接写入文件并通过本机测试，发布动作仍需在对应远程仓库中执行。
