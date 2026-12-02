# Skill 打磨报告：文章级多方法证据图

日期：2026-11-12
对象：`~/.codex/skills/daxuan-figure-router`
本轮范围：只改 `references/evidence-design.md` 的证据图合同；不改分析结果、阈值、A1 绘图脚本或现有候选图。

## 1. 验料结果

- **真实问题成立。** 本项目反复出现的“方块/三个气泡/环和中心点混淆、组织面板塞不进主图、摘要和主图空白过大”本质上是证据单位和视觉通道没有先分层，而不只是配色问题。
- **独特角度成立。** Router 已经有候选比较、方法重叠和 GWAS FigureBrief；本轮补上的文章级面板合同把这些规则连接到“主问题—单位—分母—面板职责”的可执行顺序。
- **安装理由成立。** 使用者可以在运行绘图前发现“gene×trait-pair”和“gene×tissue”被混在同一张图里的错误，避免把重叠方法误画成互斥堆积。
- **传播产物成立。** 可展示产物是三件套：证据设计合同、真实 A1 渲染、可回滚基线文件；当前仍缺一张新的专门演示图，列为下一轮。

结论：**好料，继续打磨；首轮采用有边界的文档合同改动。**

## 2. 访行记录

| 同类资源 | 链接 | 类型 | 可学手艺 | 不能照搬 |
|---|---|---|---|---|
| scientific-figure-skills | <https://github.com/enesgul23/scientific-figure-skills> | 直接 | 把意图、渲染、审计、打包和项目记忆串成一个生命周期 | 其通用模板不能替代本项目的基因×性状单位合同 |
| data-visualization-skill | <https://github.com/atlassian-labs/data-visualization-skill> | 间接 | 以一致色板、少图表垃圾和清楚注释约束输出 | Plotly 默认交互输出不等于本项目的可编辑矢量主稿 |
| research-viz-skill | <https://github.com/wyc79/research-viz-skill> | 直接 | 先检查环境，再用 style inference 和可复现脚本出图 | 不能把自动风格推断当成统计语义判定 |
| claude-scientific-skills | <https://github.com/DongLung/claude-scientific-skills/blob/main/docs/skills.md> | 间接 | 区分探索图、交互图和期刊多面板图的职责 | 其工具路由不能替换本机已审核入口 |
| data-viz skill | <https://github.com/sankalpsharmaa/claude-config-public/blob/master/skills/data-viz/SKILL.md> | 手艺 | 明确期刊画布宽度、字体和小型可复用图元 | 不能把通用 Tufte 规则硬套到基因证据矩阵 |

## 3. 文章对照得到的设计结论

本轮核对的全文为 Wang 等，Nature Communications 2026，PMCID `PMC13443626`：
<https://pmc.ncbi.nlm.nih.gov/articles/PMC13443626/>。

- Fig. 5 用径向条、ridge/raincloud 和散点分别回答总体分布、组间比较和 WGS–array 一致性；分类颜色保持同一语义。
- Fig. 6 将筛选散点、森林图、共定位热图、区域图、lollipop、计数柱、网络和可行动性散点拆成不同面板；每个面板只有一个主统计量。
- 对本项目的直接启示是：A1 只回答“基因×性状对的三方法支持”，组织广度应进入独立面板；不能因为 SMR 有组织结果就把它再加成主图的第三层环。

## 4. 过尺结果

| 维度 | 得分 | 证据与短板 |
|---|---:|---|
| Frontmatter 与触发条件 | 7/7 | 触发了单图、候选比较、多方法证据和 GWAS 结果边界 |
| 工作流清晰度 | 11/12 | 冻结→候选→真实渲染→选择完整；文章级面板合同刚补齐 |
| 失败模式编码 | 11/12 | 已有重叠、缺失、重复、间距和单位混淆反例 |
| 检查点设计 | 6/6 | `comparison.py`、`summarise_memberships.py`、source hash 和实际预览 |
| 可执行具体性 | 16/17 | 命令与字段明确；证据板块 validator 尚未独立成脚本 |
| 资源整合度 | 4/4 | capability catalog、来源锁和版本化报告齐全 |
| 整体架构 | 11/12 | Router 与绘图主技能边界清楚；下一步可增加 evidence brief schema |
| 实测表现 | 18/23 | 129 tests/135 subtests pass；A1 source/palette/vector audit pass，web PNG 是 RGB 预览，透明度检查仍返回 warning |
| 反例与黑名单 | 7/7 | 明确禁止伪堆积、单位混用、重复图例和把标签包进外框 |
| **总分** | **91/100** | 仍需补 evidence brief validator 和独立演示样例 |

## 5. 本轮实际改动

在 `references/evidence-design.md` 新增“文章级证据板块”合同，具体包括：

1. 主面板/摘要/机制附图的职责表；
2. 单位和分母先锁定的规则；
3. 一个视觉通道只承担一个变量；
4. 方法重叠转成互斥组合或支持等级；
5. A1 的直接映射（20 个基因、16 个性状对、0–3 支持、SMR 组织单独处理）；
6. 三气泡、伪堆积、混合色义、标签外框、重复面板等反模式；
7. 目标物理尺寸下的最小审计字段。

原文件已冻结为：`reports/baseline-evidence-design-20261112.md`。新文件的 SHA-256 为：
`19b882cb39823c8acd6819465349feeb33c88bea874f75c362b7bea0cac9489b`。

## 6. 验证门

- `python -m pytest -q ~/.codex/skills/daxuan-figure-router/tests`：**129 passed，135 subtests passed**。
- `python scripts/skill_index.py doctor`：路由目录可发现；报告中的两个缺失资源是既有外部技能 `figure-spec` 和 `r-topjournal-plotting`，不是本轮改动造成。
- `bash ~/.codex/skills/luban/tools/check-skill-repo.sh .../daxuan-figure-router`：**10 PASS，0 FAIL，3 WARN**；WARN 为缺市场文件、视频/GIF和 skills.sh 徽章。
- A1 v26 source audit：**PASS**，320 行、20 基因、16 性状对、320 气泡、方法外弧和上下摘要均存在；源文件 hash 一致；SVG/PDF 无嵌入位图。
- 角色色板审计：**PASS**，性状分类最小 ΔE 32.782，方法身份最小 ΔE 29.286，支持等级明度单调。
- 版式/导出：SVG/PDF 为可编辑矢量；web PNG 是白底 RGB 预览，因此透明 PNG 专项检查仍为 `PNG has no transparent pixels`。这不影响矢量主稿，但下一轮应把“web 预览”和“透明主稿”分成两个 QA 角色。

## 7. 差距与下一轮三选一

**A｜结构化校验器（推荐）**：新增 `evidence_brief.py`，校验 `hero_question/unit/denominator`、方法重叠、面板主统计量和 `supplementary_panels`，让当前文档合同成为机器可拒绝的输入门。

**B｜版式设计令牌**：把列距、行距、标签到数据区、外框边界、面板间隙写成可审计的物理尺寸令牌，针对作者反复反馈的“列太宽、行太窄、框包到标签”做回归检查。

**C｜文章级 showcase**：做一个不含真实研究数据的合成示例，展示“英雄矩阵 + 轻量摘要 + 独立机制附图”的三面板比较，并把其预览加入离线 gallery。

本轮先停在合同改动，避免同时改 schema、布局和示例导致无法归因。下一轮可由作者选 A/B/C。

## 8. 出师证书

```text
┌─────────────────────────────────────────────┐
│ 出师证书 · 鲁班工坊                         │
│ 作品：daxuan-figure-router                   │
│ 本轮：文章级证据板块合同                     │
│ 过尺：91/100；129 tests + 135 subtests pass  │
│ 绝活：单位/分母先锁定，主图与机制图分职责     │
│ A1：20 genes × 16 trait pairs，0–3 support   │
│ 下一步：A validator / B layout tokens / C demo│
└─────────────────────────────────────────────┘
```
