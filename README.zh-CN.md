# daxuan-figure-router

[English](README.md) | 简体中文

[![Tests](https://github.com/DaXuanGarden/daxuan-figure-router/actions/workflows/tests.yml/badge.svg)](https://github.com/DaXuanGarden/daxuan-figure-router/actions/workflows/tests.yml)
[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

为科研绘图找到合适的本机 Skill，沿用项目已有代码和语言，按任务需要加入绘图、样式参考和终检。

路由器发现用户、项目及插件目录中的 Skill。已审阅目录包含 **82 项绘图与辅助能力**；这是路由目录，默认安装目标是下面的 **8 项优先 Skill**。

[查看六类科研绘图示例](#科研绘图示例) · [复现这些图片](examples/gallery/README.md)

## 安装与初始化

需要 Python 3.10+、Git，以及支持 Agent Skills 的宿主。在新机器上执行：

```bash
ROUTER_SKILL="${CODEX_HOME:-$HOME/.codex}/skills/daxuan-figure-router"
git clone https://github.com/DaXuanGarden/daxuan-figure-router.git "$ROUTER_SKILL"
python3 "$ROUTER_SKILL/scripts/bootstrap.py" install --summary
```

初始化默认使用 `core_figures`：请求全部 8 项优先 Skill，安装其中 **6 项已核实可安装的公开来源**，并保留已有本地副本。另外 2 项需要合法取得的本地副本；任一缺失时会报告为 `unavailable`（安装动作被阻塞），初始化退出非零。装好公开 6 项不代表全部 8 项就绪。若路由器目录已经存在，更新前先核对已有安装。

以下命令只读查看计划或当前状态，不下载：

```bash
python3 "$ROUTER_SKILL/scripts/bootstrap.py" plan --summary
python3 "$ROUTER_SKILL/scripts/bootstrap.py" status --summary
```

Skill 文件与绘图运行环境分别准备。可选参数用于准备独立 Python 环境或 R 包库：

```bash
python3 "$ROUTER_SKILL/scripts/bootstrap.py" install --prepare-python python_core --summary
python3 "$ROUTER_SKILL/scripts/bootstrap.py" install --prepare-r r_ggplot --summary
```

准备 R 环境需要已有 `Rscript`。这些环境配置覆盖常用包；所选模板可能还需要其他包、字体或系统工具。受限 Skill 缺失时，`core_figures` 仍会报告未完成。

仅在明确需要扩展时，安装全部 **22 项已核实公开来源**，其中核心公开 6 项优先：

```bash
python3 "$ROUTER_SKILL/scripts/bootstrap.py" install --profile all_public --summary
```

`all_public` 不包含受限或未核实的 2 项，也不会完成它们的本地配置；它不会安装目录中的全部 82 项。准确范围和失败恢复方式见[服务器配置](references/portable-setup.md)与[来源锁表](references/skill-sources.json)。

## 8 项优先 Skill

| Skill | 职责 | 来源与安装边界 |
|---|---|---|
| `make-sci-data-figures` | 主绘图：从表格生成 Python 图，选择合适图型 | [固定版本公开 SKILL](https://github.com/zhoy0409-debug/polish-sci-figures/blob/2687cf3c426c5aa30dfc891d9619e1be73d98cde/skills/make-sci-data-figures/SKILL.md) |
| `easyplot` | 主绘图：通用 R/Python 图及已支持的地图 | [固定版本公开 SKILL](https://github.com/Rimagination/easyplot/blob/d150e0167f15551cbfb5549076b99c43ad07272a/SKILL.md) |
| `academic-figure-skill` | 主绘图：科学问题驱动的图件规划与 R/Python 模板 | [固定版本公开 SKILL](https://github.com/TingxiYu/academic-figure-skill/blob/1df9940dd01ac939f072b12fe28d6353b79b90f9/SKILL.md) |
| `StatsVisual-Skill` | 主绘图：R 临床与生物统计图 | [固定版本公开 SKILL](https://github.com/WeiLab4Research/StatsVisual-Skill/blob/005d52b6c1d44b8de8d2b6022992d703278cf103/skills/StatsVisual-Skill/SKILL.md) |
| `ggplot2-pub` | 主绘图：R/ggplot2 发表图与原码修改 | [固定版本公开 SKILL](https://github.com/zhjx19/ggplot2-pub/blob/a69e7f5ce2b72966cbf75616c0531c84293e7093/SKILL.md) |
| `journal-ggplot-stylebook` | 参考：有许可的 R 技法与样式示例 | 限购书者在本人机器使用，禁止再分发。需从合法授权渠道取得本地副本。 |
| `r-topjournal-plotting` | 参考：R 模板，取决于本地资源是否齐全 | 已核实作者[公开来源与固定版本](https://github.com/sunwang115/R-skill/blob/b44cd13dbb5e85219f68da7e4195e41cffe89c93/SKILL.md)，但尚未核实再分发许可。请按[作者获取说明](https://baozl.com/2026/10/30/r-%e8%af%ad%e8%a8%80%e7%bb%98%e5%9b%be%e4%bb%a3%e7%a0%81skill/)取得完整合法包。 |
| `polish-sci-figures` | 辅助：版式、字体、裁切与导出终检 | [固定版本公开 SKILL](https://github.com/zhoy0409-debug/polish-sci-figures/blob/2687cf3c426c5aa30dfc891d9619e1be73d98cde/skills/polish-sci-figures/SKILL.md) |

自动公开安装源固定 commit、SKILL 摘要及许可证证据。部分公开版本与已审阅的本机定制版本不同，使用前仍须读取当前来源；路由器不会用同名公开版覆盖定制安装。参考型 Skill 不等于可直接执行的绘图入口。

## 最小使用

安装后启动新的宿主会话，再提出请求：

```text
用 $daxuan-figure-router 为这份结果表选择合适图型并完成绘图。
用 $daxuan-figure-router 修改这份 R 森林图，只改字体和配色。
用 $daxuan-figure-router 为这份已验收富集结果生成 3 种不同的真实图，保留数据和 FDR。
```

也可在项目目录运行只读检索：

```bash
python3 "$ROUTER_SKILL/scripts/skill_index.py" search "forest" --intent create --role primary --language R --limit 4
python3 "$ROUTER_SKILL/scripts/skill_index.py" doctor
```

检索命中只是候选，仍须核对所选 Skill、准确输入合同、入口与运行环境。`doctor` 检查文件与路径，不证明已经出图。更多内容见[路由示例](examples/routing.md)和[新增 Skill 核验流程](references/new-skill-review.md)。

## 多方案、选择与终检

需要比较方案时，先冻结输入、统计定义和导出要求，默认生成 **3 个差异明确的真实候选**。分别记录图型、版式与配色变化；只换颜色的比较使用 `style_only`。作者选定方向后，沿用已有实现精修。

[候选比较流程](references/comparison-workflow.md)收集实际 PNG/SVG/PDF 与离线 gallery。[评审与修改复核](references/review-and-refinement.md)分别归属科学、版式、配色与导出问题，由一个绘图者统一修改；评审绑定具体成图版本。采纳意见不等于关闭问题，修改后的图需要相应职责重新复核。环境失败与作者否决分别记录。

`reviewed_for_delivery` 表示所声明复核与文件完整性检查完成，不是自动科学、审美或期刊认证。小改图从已有代码和语言继续。

## 科研绘图示例

六份独立输入，逐图提供完整预览、源数据与矢量导出。前五例明确使用合成数据，配对图使用 R 公开数据。它们是可复现的工作流示例；推荐路由不表示全部第三方 Skill 都已执行。

### 已提供的效应与置信区间

[![已提供的效应与置信区间](examples/gallery/figures/forest.png)](examples/gallery/figures/forest.png)

合成数据：两个队列的六组估计。数值与置信区间放在独立对齐列，保留原始区间。

[数据](examples/gallery/data/forest.csv) · [代码](examples/gallery/render.py) · [SVG](examples/gallery/figures/forest.svg) · [PDF](examples/gallery/figures/forest.pdf)

### 通路证据点图

[![通路证据点图](examples/gallery/figures/enrichment.png)](examples/gallery/figures/enrichment.png)

合成数据：保留全部九个条目，包括 q > 0.05 的条目。点面积表示基因数，虚线为 q = 0.05；不重算富集或 FDR。

[数据](examples/gallery/data/enrichment.csv) · [代码](examples/gallery/render.py) · [SVG](examples/gallery/figures/enrichment.svg) · [PDF](examples/gallery/figures/enrichment.pdf)

### 方法证据环形图

[![方法证据环形图](examples/gallery/figures/circular.png)](examples/gallery/figures/circular.png)

合成数据：十个虚构基因标识、三十个给定标志。由内到外为 MAGMA、TWAS、SMR，展示方法标志而非因果证据等级。

[数据](examples/gallery/data/circular.csv) · [代码](examples/gallery/render.py) · [SVG](examples/gallery/figures/circular.svg) · [PDF](examples/gallery/figures/circular.pdf)

### 基因与组织的分数矩阵

[![基因与组织的分数矩阵](examples/gallery/figures/heatmap.png)](examples/gallery/figures/heatmap.png)

合成数据：完整展示六十个给定值，色标以零为中心；示例不计算组织富集或基因表达。

[数据](examples/gallery/data/heatmap.csv) · [代码](examples/gallery/render.py) · [SVG](examples/gallery/figures/heatmap.svg) · [PDF](examples/gallery/figures/heatmap.pdf)

### Manhattan 样式示例

[![Manhattan 样式示例](examples/gallery/figures/manhattan.png)](examples/gallery/figures/manhattan.png)

合成数据：二十二个示意染色体、1,540 条模拟记录。P = 5 × 10⁻⁸ 虚线仅为展示参考，不运行 GWAS、LD 模型或位点注释。

[数据](examples/gallery/data/manhattan.csv) · [代码](examples/gallery/render.py) · [SVG](examples/gallery/figures/manhattan.svg) · [PDF](examples/gallery/figures/manhattan.pdf)

### R 绘制的公开配对观测

[![R 绘制的公开配对观测](examples/gallery/figures/statistics.png)](examples/gallery/figures/statistics.png)

公开数据：R datasets::sleep，同十名受试者的两药观测。二十个原始值均为相对对照增加的睡眠小时数；固定微小水平偏移分开近邻点，配对身份和纵轴值不变，不计算 P 值。

[数据](examples/gallery/data/sleep.csv) · [代码](examples/gallery/statistics.R) · [SVG](examples/gallery/figures/statistics.svg) · [PDF](examples/gallery/figures/statistics.pdf)

[复现全部示例并查看输入合同](examples/gallery/README.md)。小屏幕查看密集标签时，可打开完整 PNG 或矢量导出。

## 验证

```bash
python3 -B "$ROUTER_SKILL/scripts/gallery_examples.py" list --tag omics
python3 -B "$ROUTER_SKILL/scripts/gallery_examples.py" check
python3 -B "$ROUTER_SKILL/scripts/verify.py"
```

画廊检查器逐项比较绘图记录与源表，核对文件哈希和原生格式，并保留合成/公开来源说明；不会自动授予科学或审美认证。CI 运行 Python 3.10/3.13 测试及实际示例渲染。

## 来源与执行边界

- 检索只读。明确初始化才下载固定公开来源；运行环境参数才启用包准备。不会自动执行第三方安装钩子或宿主服务。
- 已验收结果保留原始估计、区间、P 值和 FDR。逐个检查入口的 `analysis_effect`：`refit_or_test` 或未知行为入口不能直接用于结果展示。部分临床模板会拟合模型，只有请求相应分析时才适用。
- 能力发现、来源审阅、环境可用、实际成图与成图评审分别留证。缺资源或服务时明确阻断；hash 一致不证明运行成功。
- 第三方 Skill、模板、字体和素材各自遵循原许可证。本仓库不再分发其源码，也不授予受限材料的使用权。

详细说明：[能力目录](references/capabilities.json)、[入口合同](references/routing-records.md)、[FigureBrief 配方](references/gwas-figure-recipes.md)、[绘图记忆策略](references/evolution-policy.md)与[版本记录](CHANGELOG.md)。

## 作者与许可证

由 **Daxuan（[DaXuanGarden](https://github.com/DaXuanGarden)）** 开发与维护。路由器原创代码和文档采用 [MIT](LICENSE) 许可证。
