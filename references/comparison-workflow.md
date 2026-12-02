# 同一数据，多种可比较的图

路由器协调候选方案，实际绘图继续调用已读过原文的现有 Skill 或作者代码。用户说“给我几种样式看看”“这个图哪种表达更好”“适配不同文章”时进入比较模式；普通单图、小改图直接走原有路线。

## 先决定哪些差异值得比较

涉及“所有数据库/所有显著结果”或结果无法直接查看时，先读
[完整结果图册合同](result-atlas.md)。结果全集与候选显示集合分开记录，
零显著来源不能从汇总中消失；可读结果表、真实预览和分页矢量文件同时交付。
明确要求全面探索时，可扩展到4–6种有不同用途的实际表达；仍受12个总预算约束，
按数据库分页或换导出格式不算增加图型。不同子集的全景与重点图放入不同比较组。

从科学问题、输入状态、实验单位、重复/配对结构、结果定义及文章位置决定合法图型。已有语言、图型、期刊要求、色板和代码直接继承。默认先做 **3 个**候选，上限 12 个；用户指定数量时继承。这是总预算，不是把所有模板乘所有配色。优先一个简洁基线、一个不同编码、一个整体模式布局；若不同形式无科学意义，说明后只比较合法的版式。作者选中后再精修，避免同时制造 4–6 张复杂近似图。

| 输入与表达 | 可以考虑的差异 | 必须保留或解释 |
|---|---|---|
| 已接受估计值及区间 | 区间森林图、参考线连接的区间图、分面组织 | 相同估计/区间、尺度/参考值和行顺序；不重新拟合 |
| 组织/特征名称及 P/FDR | 显著性点图、棒棒糖图、点阵/矩阵 | P 与 q 列、校正家族和显示记录相同；P-only 图不称效果森林图，不制造区间 |
| 原始分组观测 | 点图与合适摘要、箱线/分布图、分面 | 实验单位、配对关系、样本量；均值 CI 和中位数/IQR 不是同一种统计量 |
| 随时间的测量 | 轨迹/小多图、趋势与区间 | 时间、重复测量结构、缺失规则；不能伪造平滑或不确定性 |
| 特征矩阵 | 共同尺度的 heatmap、分组/聚类布局 | 归一化、聚类、行列排序和色标含义；更改算法是新科学合同 |
| 已完成 GWAS/MR 等结果 | 对应领域图与通用语言兼容模板 | P/FDR、阈值、过滤、效应单位；不触发全套分析 |
| 机制/流程/图示 | 信息层级、方向、排版和图形语汇 | 实体关系、证据强弱；装饰与定量数据图分开处理 |

再从三个轴选择有理由的差异：**表达形式**（如何编码信息）、**版式与字体**（单栏/双栏、密度、分面、留白）、**颜色与视觉编码**（分类/连续/发散、颜色+形状/线型）。仅换色属于样式变体，不能算新图型。期刊灵感只说明视觉方向；实际尺寸、字体、格式以目标期刊当前指南及作者要求为准。

每个候选必须说明：适合回答什么、改了哪一层、为什么值得看、由哪个具体入口负责、助手补什么。一个候选一个绘图负责人；不同候选可由不同技能绘制；整批比较仍只有一个协调者。没有统一的第三方 JSON 绘图 API，不猜参数。

## 冻结、绘制、收集、选取

1. 保存输入快照和 SHA-256；明确 `data_contract`：单位/设计、输入是原始数据还是已接受结果、记录 ID 及纳排、排序、数值含义、区间/检验定义、FDR 家族、尺度/参考线、分析权限。需要先分析的任务，先取得一次被接受的分析结果，再生成样式变体。把所有候选共同使用的原值、P/q 和区间写进同一 analysis JSON，不能因某图省略区间而删改共同科学记录。
2. 读选中技能和具体模板，确认语言、输入和 `analysis_effect`。名为 recolor 的入口也可能重新调用分析；不因名称而放行。共享比较画布与类别语义映射；编码相同统计量的相同视图时，共享坐标范围和顺序。效应森林图与 P 值矩阵的坐标、布局可以不同，但必须明示各自统计量及用途，不能让读者把显著性当效应大小。仅比较样式而改变尺度时，说明并另作比较组。
3. 写 brief 后运行 `comparison.py plan`，向真实绘图者传入快照、合同与各候选配置；绘图由项目脚本或现有技能原生完成。生成真实 PNG 预览，保留 SVG/PDF、代码及实际 analysis JSON，不用样例图/色卡冒充。
4. 汇总 results 后 `assemble` 产生离线 gallery 与证据清单，`check` 复核。失败、缺运行时、未审阅、QA fail 要明确区分；未完成返回非零。实际 analysis JSON 必须规范化一致；这种一致性不证明算法或科研推断正确，仍需源代码/数值和视觉审阅。
5. 给作者展示真实图和各自理由、优势及限制。作者可直接回复 ID；代理执行 `select`。浏览器“导出选择请求”只下载请求，不代表已记录；代理/CLI 验证后才写选择历史。保留所有候选。示例测试选择不是作者的真实偏好。
6. 作者确定方向后，沿用选中技能的终检要求精修和导出。选择状态表示待精修，不自动标为投稿就绪，也不悄悄重置未来任务的默认样式。

## 可执行接口

```bash
python "$ROUTER_SKILL/scripts/comparison.py" plan --brief brief.json --outdir comparison-run
# 现有绘图技能读取快照进行真实渲染，产生 results.json
python "$ROUTER_SKILL/scripts/comparison.py" assemble --plan comparison-run/plan.json --results results.json
python "$ROUTER_SKILL/scripts/comparison.py" check --run comparison-run
python "$ROUTER_SKILL/scripts/comparison.py" select --run comparison-run --id intervals-glacier --reason "作者选择：单栏正文更清楚"
# 或使用gallery导出的请求：select --run comparison-run --choice choice.json
```

字段合同与边界见 [next-development-brief.md](next-development-brief.md)。源码为标准库工具，不执行 brief 中的任意命令。每批使用新目录，防止覆盖旧结果。完整可重现示例见 [examples/comparison](../examples/comparison/README.md)。

### 新 brief 的编码声明

在原有 brief 的顶层增加 `comparison_mode`，每个 `variants[]` 增加 `encoding`。
以下为字段片段，其他原有必需字段不变：

```json
{
  "comparison_mode": "alternative_forms",
  "variants": [
    {"id": "A", "encoding": {"mark": "point_interval", "layout": "grouped_rows", "statistic": "effect_estimate", "uncertainty": "supplied_interval"}},
    {"id": "B", "encoding": {"mark": "lollipop", "layout": "ranked_rows", "statistic": "p_value", "uncertainty": "none"}},
    {"id": "C", "encoding": {"mark": "point", "layout": "matrix", "statistic": "p_value", "uncertainty": "none"}}
  ]
}
```

- `alternative_forms` 要求每个候选的四项编码组合不同。仅换配色、字体、标题时使用 `style_only`；两个模式都不改变分析合同。
- `mark` 和 `layout` 为简短描述；`statistic` 为 `p_value`、`adjusted_p_value`、`effect_estimate`、`observations`、`counts`、`matrix_values`、`relationships` 或 `other`。
- `uncertainty` 为 `none`、`supplied_interval`、`supplied_distribution` 或 `not_applicable`。效应森林图必须有 `supplied_interval`；P-only 不得声明森林图或区间标记。
- 声明不同只证明合同不同，不能自动证明实际图有明显差别或映射正确。真实预览仍须审阅；记录 ID/值应由 renderer 的源数据审计核对。旧版未声明 `comparison_mode` 的 brief 继续按原规则验证。

这套能力同样适用于通路富集、MR、随访结果和观测数据。图型选择仍由数据支持，不能为了差异化把无方向的 P 值画成有方向的生物效应，或把同一估计换色后称为独立证据。

## 评价与下一轮

先过技术与科学门，再比较读图效率、层级、文字密度、颜色区分、文章位置和作者偏好。不要给一个无依据的“颜值总分”代替作者选择。用户想要更多时，从已观察到的偏好扩展；不把所有未生成模板都说成试过。文献图片可作为注明来源的灵感；不能冒充用户数据的真实候选，也不能从图像擅自推断可重用许可。


## 中断后的选择恢复

完整验证的 `selection-history.jsonl` 是权威记录，`selection.json` 是最新选择的派生副本。如果 journal 已提交而最新副本写入失败，命令明确返回非零与 `selection_committed_latest_stale`，不报告普通成功。`check` 只读说明 latest 缺失/落后；完整历史及候选证据有效时可显式恢复，且不改动既有选择事件：

```bash
python "$ROUTER_SKILL/scripts/comparison.py" repair-latest --run comparison-run
```

历史本身损坏或候选证据被改动时拒绝恢复，不能靠 repair 掩盖证据问题。像素去重规范化支持的 PNG 为实际 RGBA16 样本，避免 RGB/RGBA、调色板或位深包装制造重复候选；不承诺感知近似或颜色管理后的视觉等价。
