# daxuan-figure-router 打磨报告：同一数据，多种清楚的画法

日期：2026-11-10。范围是作者比较与绘图交接，沿用既有比较工具；没有新增统计分析、自动选阈值或自动发布功能。

## 1. 验料结果

作者需要的不是更多近似配色，而是同一份已验收数据的几种有意义、可以直接观看的表达。原有 `comparison.py` 已有冻结数据、收集真实图、离线图库和作者选择功能，值得保留。缺口在于触发不突出、默认 4–6 个候选偏多、不同 `form/style_family` 字符串不保证表达有差别，也未机械约束 P 值图与效应森林图的区别。

本轮只打磨这一面：**保留同一科学记录，给出默认 3 个差别明确的实际候选，明确各自统计含义，作者选定后精修。**

## 2. 访行记录

本轮通过公开源码或官方页面核对 7 个真实同行，覆盖直接 Skill、R 工具和可视化设计参考；只参考，没有安装或执行外部代码。完整记录见 [对标表](same-data-alternatives-peers-20261110.md)。

| 来源 | 本轮借鉴 |
|---|---|
| [K-Dense scientific-visualization](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-visualization/SKILL.md) | 先核对统计语义，再审阅真实导出图 |
| [forestploter](https://github.com/adayim/forestploter) | 标签、效应区间和数值列对齐；减少重复字段 |
| [ggplot2 interval geoms](https://ggplot2.tidyverse.org/reference/geom_linerange.html) | 直接渲染有来源的点估计和区间，不伪造 CI |
| [patchwork](https://patchwork.data-imaginist.com/) | 比较候选采用可比画布与清晰排版 |
| [Wilke: visualizing uncertainty](https://clauswilke.com/dataviz/visualizing-uncertainty.html) | 效应大小和不确定性各司其职 |
| [From Data to Viz](https://www.data-to-viz.com/) | 从问题和数据结构选择合法图型 |
| [AntV AVA](https://github.com/antvis/AVA) | 推荐候选与评价分开，不把自动排名当作者选择 |

## 3. 生态位判断

路由器负责找到合适执行者、固定科学边界、协调候选和保存作者选择；实际 R/Python 绘图继续由已有代码或已读过的技能完成。它不替代 ggplot2，不建立另一套绘图后端，也不把通用图型推荐当 GWAS 统计判断。

## 4. 过尺结果

### 结构尺

Luban 检查器结果：10 PASS、3 WARN、0 FAIL。既有警告为缺 marketplace 描述、缺 demo GIF/视频、缺 skills.sh 徽章。另发现 README 既有验证示例引用不存在的 `scripts/validate_skill.py` 和 `scripts/trigger_eval.py`；本轮实际使用存在的 `scripts/verify.py`，未把缺失命令算作通过，也未扩展为发布改造。

### 实测尺：冻结旧版与新版 CLI 合同回放

修改前保留 6 个目标文件的基线。回放使用公开的两条合成记录，不含真实 GWAS 数据：

| 典型请求对应的合同 | 旧版 | 新版 | 正确含义 |
|---|---|---|---|
| 同数据不同形式，但候选实际只换色 | 接受 | 拒绝 | `alternative_forms` 中不能用配色制造假差异 |
| 只有 P 值，却命名为森林图 | 接受 | 拒绝 | 显著性不是效应或 CI |
| 真实效应/区间森林图、P 值棒棒糖、P 值矩阵 | 接受 | 接受 | 允许同一记录的不同合法统计视角 |

这些是 **CLI 合同回放**，不是盲测 LLM 提示词遵循能力，也不是审美证明。结果与可执行入口见 [JSON](same-data-alternatives-replay-20261110.json)、[回放脚本](replay_same_data_alternatives.py)。

```bash
python -B reports/replay_same_data_alternatives.py --baseline FROZEN/scripts/comparison.py --out replay.json
python -B scripts/verify.py
```

比较专项 39 项测试通过；完整 portable 验证通过 11 个既有 JSON/目录合同和 123 项单元测试。新增 6 项行为测试覆盖新模式、声明保存、只改色反例、P 值误称森林图、区间缺失和合法显著性候选。旧 brief 不声明新模式时保持兼容。

### 活体尺：本轮实际 GTEx 三图

三版实际图使用同一 17 条已验收显著关联，分别为简洁系数森林图、P 值棒棒糖、组织×结局点阵。独立审阅确认：三版主键集合相同，P/q 原值逐条相同，系数及 SE 的最大相对误差约 1.7×10⁻¹⁶，来自数值写出精度。保留 GTEx 库内原 901 次检验的 FDR 家族，没有因只显示 17 条而重算。

点阵所展示的 80 个组合中，17 个有显著记录，63 个为空白且均已检验；没有缺失组合。六个没有 GTEx 显著关联的结局在此显著性摘要中省略，并由图注说明。三版都是原始单性状结果的组织富集摘要，不称因果组织或已证明的共同机制。

独立审阅结论为 `pass_with_minor_polish`：A 的条件系数及单位需要清楚说明；B 最贴近作者“组织与 P 值”的简化目标；C 适合看重复出现的组织。作者尚未选择。详细记录见 [独立源表与成图审阅](same-data-alternatives-live-review-20261110.json)。此记录不能替代主项目的实际源表与图形文件。

最终收尾复核：独立审阅发生在单位排版精修之前；随后已将 A 的单位修为真正上标的 ×10⁻⁹，并修好表头。三版的实际 ggplot 图层均核对为 17 个记录（A 同时核对点与 CI），同一数据比较的 `plan/assemble/check` 全部通过，作者选择数仍为 0。三版导出审核确认 Arial 嵌入、SVG 保留文字、PDF/SVG 数据面板无栅格图像、白色背景及 600 dpi PNG。以上是文件与绘制核验，不等同于期刊编辑部认证。所有新增报告资产加入后再运行 portable 验证，123 项测试仍通过。

### 九维评估

以下为维护者依据本轮证据给出的**主观工程估计**，不是测得的审美分、LLM 胜率或投稿认证；未经盲测和多项目长期检验。

| 维度 | 权重 | 基线估计 | 本轮估计 | 证据及剩余短板 |
|---|---:|---:|---:|---|
| Frontmatter 与触发 | 7 | 5 | 6 | 新增多候选、简化、同数据比较触发；未做盲测 |
| 工作流清晰度 | 12 | 8 | 10 | 默认 3 个真实方案，选择后精修；尚需跨课题检验 |
| 失败模式编码 | 12 | 7 | 10 | 只改色、P 值森林图、区间缺失回归测试 |
| 检查点设计 | 6 | 5 | 5 | 保留哈希、实际 analysis JSON、QA 和作者选择；声明不能验证全部图形映射 |
| 可执行具体性 | 17 | 13 | 15 | 新编码声明、CLI 回放、实际三图；既有 README 缺失命令待修 |
| 资源整合度 | 4 | 3 | 3 | 7 个公开对标，保留已有 R 后端；不增加新依赖 |
| 整体架构 | 12 | 10 | 10 | 复用原 collector，旧合同兼容；保持单一协调者 |
| 实测表现 | 23 | 17 | 20 | 123 测试、三图同 17 记录审计；单一真实课题且作者未选 |
| 反例与黑名单 | 7 | 4 | 6 | 两类旧版可接受的反例新版明确拒绝；仍需实际图审阅 |
| 总计（主观估计） | 100 | 72 | 85 | 不能据此宣称达到发表标准 |

## 5. 差距清单

- 已处理：比较触发弱、默认数量偏多、用样式名称冒充不同编码、P 与效应/CI 混淆。
- 保留的限制：声明可以写错，不能仅凭合同证明画面正确或好看；必须打开真实图并核对源数据。
- 后续维护：README 缺失验证入口、发布配件与跨项目盲测。

## 6. 三个方向及本轮选择

1. 候选合同与简化触发：本轮已执行。
2. 新建庞大绘图库：本轮不做，已有工具可渲染。
3. 自动学习“最佳审美”并改写 Skill：本轮不做；作者选择只作为待审阅证据保存。

## 7. 已执行改写

- [SKILL.md](../SKILL.md)：新增明确比较入口和 P/效应边界。
- [comparison-workflow.md](../references/comparison-workflow.md)：默认 3 个候选，解释同记录不同统计视角。
- [comparison.py](../scripts/comparison.py)：可选 `comparison_mode`，候选 `encoding`，声明验证及图库展示。
- [test_comparison.py](../tests/test_comparison.py)：新增 6 项回归测试。
- [README](../README.md) 与 [CHANGELOG](../CHANGELOG.md)：更新能力说明与示例。

`encoding` 只需 `mark`、`layout`、`statistic`、`uncertainty` 四项；声明字段不等于新建绘图 API。样式比较采用 `style_only`，合法形式比较采用 `alternative_forms`。

## 8. README 与示例

首屏与可复制请求已补入“同数据给 3 个方案”。公开库只保留合成合同、方法摘要与无私人路径的审阅信息；真实研究源表、图片与脚本留在作者项目。没有上传真实数据。

## 9. 执行情况

本轮已完成改写、基线回放、单元测试、结构检查和实际图审阅。当前安装副本生效；没有提交、推送、发版或重新安装。远程发布不是本轮任务。

## 10. 结果卡

![Same-data alternatives result card](same-data-alternatives-result-card-20261110.svg)

工程估计 72→85，仅供维护者跟踪。更有意义的证据是：两类已知合同反例得到拒绝、合法候选继续通过、三版实际图保留同 17 条记录。作者选择仍待定。

## 11. 回炉清单

- 下一轮依据作者选图理由修订局部规则，不把本轮单一选择推广成通用审美。
- 对通路富集、MR 和纵向观测各增加一个真实回放，再评估泛化；禁止为了图型差异重算统计量。
- 维护时修正 README 缺失验证命令；发布时再按真实渠道补齐配件并验证安装。
- 本轮不改 FDR、纳入规则、GWAS 输入、语言、显著性阈值，不新增上游方法。

## 12. 需作者选择

后续只需作者选 A（效应及区间）、B（组织与 P 值）或 C（整体组织模式）；已授权的改进均已完成，不以此选择阻塞交付。

## 13. 参考与证据

公开来源见第 2 节及 [详细对标](same-data-alternatives-peers-20261110.md)；合同回放与真实图审阅各自标注边界，不把源码验证混同于统计正确性或审美认证。
