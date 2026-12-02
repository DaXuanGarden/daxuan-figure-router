# 完整结果图册：先覆盖来源，再比较图型

适用于“所有显著结果列出来”“为什么只有两个数据库”“同一结果多画几种”“文件打不开/看不到”等请求。
继续实际交付，不能只列图型名称，或把此前历史截图当成本批数据的新候选。

## 两个范围分开记录

1. **结果全集**：所有已完成方法/数据库、已测记录、显著记录、未显著、未运行及失败状态。
2. **同数据比较集合**：冻结记录ID、原始数值、P/q、阈值、校正家族、缺失、排序与数据哈希。

作者说“全部”时，主图可按已披露规则选代表项，但完整表和分页/全景图必须仍可追溯到全部结果。
禁止静默沿用上一张主图的两个数据库或Top-N作为这次全部范围。零显著不等于未运行；用真实状态、
完整扫描或说明页表达，不能挑名义显著项填满。只画某个子集时列出分母、排除数量及规则。

## 多样化要能回答不同问题

默认先做3种实际候选；作者明确要求全面探索时，可在2–12总预算内扩展到4–6种有不同用途的表达，
不是数据库×模板×配色的笛卡尔积。按数据库分页不算新增图型，PNG/PDF/SVG也不是三种表达。

| 结果结构/问题 | 可比较形式 | 保留的科学边界 |
|---|---|---|
| 具体注释×配对；看谁在哪显著 | 分组气泡矩阵、色块热图、环形证据矩阵 | 比较候选固定同一完整单元集合；不显著与未测区分；环形可读性不足时明确降为次选 |
| 全部注释检验；看全景与零结果 | 按性状分区的注释扫描、小多图 | 点不是SNP时不写基因组曼哈顿；保留全部已测库及原FDR |
| 逐条查具体结果 | 排名点图/棒棒糖、带数值的分页表 | Top-N只控制展示；完整结果表必须另附；不能称为效应排名 |
| 有真实估计与区间 | 效应森林图、区间小多图 | 需要明确的估计/区间来源；不能把P当效应或用无依据的CI |
| 有真实成员关系 | UpSet、成员点阵、网络 | 共享的实体/匹配规则要先定义；同系统的不同细胞/染色质标记不能自动合并 |

跨方法模型、数据来源、物种和注释粒度要保持名称可辨。LDSC-SEG表达注释、染色质注释、
MAGMA基因属性及TWAS/SMR基因–组织模型不互相改名；MTAG派生结果不等于正式跨性状因果组织检验。

## 结果可达性与交付

- TSV/CSV是机器输入，不能是唯一结果入口。提供可直接阅读的Markdown/HTML结果列表；
  大表另附Excel/CSV。写清完整结果数、显示数及零结果来源。
- 最终消息内嵌真实预览；图册每页有清晰ID和简短取舍，链接原图、PDF/SVG、数据和代码。
- HTML入口使用自包含CSS/JS和随包相对链接，避免引用临时远程服务；检查链接目标存在。
  文件存在只能说明路径正确，不能证明用户当前客户端一定能打开；因此同时给静态PNG/PDF及文本入口。
- 可分页保留细节，不把百余条长标签硬挤成一张不可读图片。每页重复必要轴名、阈值、数据库身份和图例。
- 颜值审阅至少看完整页和目标物理尺寸：正文、长标签、图例、留白、灰/彩色对比、点/扇区辨识。
  同统计量跨候选共享尺度；不要为变鲜艳改变FDR或对各页偷偷重标色阶。

## 可执行覆盖核对

将renderer实际使用的单元记录写入TSV，每个统计单元一行，而非每个多边形顶点一行。
用 `scripts/display_coverage.py` 对来源、声明子集、实际各页记录及原数值进行核对：

```json
{
  "schema_version": 1,
  "source": "data/all_tests.tsv",
  "id_columns": ["pair_id", "database", "annotation"],
  "value_columns": ["coefficient", "p", "q"],
  "scope_column": "database",
  "required_scopes": ["expression", "chromatin", "immune"],
  "views": [{
    "id": "A-bubble",
    "cohort": "data/accepted_display_cohort.tsv",
    "selection_reason": "All annotations with an accepted significant result; all pair cells retained",
    "empty_scope_notes": {"immune": "Completed, no significant annotation; complete scan retained"},
    "actual_tables": ["tables/A_page1_actual.tsv", "tables/A_page2_actual.tsv"]
  }]
}
```

```text
python scripts/display_coverage.py --manifest display-coverage.json --out coverage-report.json
```

未指定cohort时要求实际记录覆盖全部来源；指定时必须说明选择规则。拒绝重复ID、跨页重复、
漏/额外记录、变更P/q及未解释的零来源。该工具不计算FDR、不验证选择规则的科学合理性，
也不证明图片已通过视觉审阅；另按 `comparison.py` 冻结和收集真正同一集合的候选。

扩大全景与Top-N聚焦可有不同集合，但要分成不同视图/比较组，不能宣称它们和主图是完全同一批显示记录。
所有候选保持待作者选择；不因为多格式导出或coverage通过就认定投稿就绪。

## 渲染前的结果全集清单核对

先独立列出应盘点的 `expected_scopes`，再用 `scripts/result_inventory.py` 核对每个来源的
方法、数据库、物种、输入层级、证据单位、原 FDR 家族、阈值、运行状态及原表计数。
它补充 `display_coverage.py` 的上游合同，不代替文件搜索、科学判断或真实成图审阅。

```text
python scripts/result_inventory.py --manifest inventory.json --out inventory-report.json
```

`inventory.json` 使用 `schema_version: 1`、独立 `expected_scopes: [来源ID]` 和 `sources` 数组。
每个来源写明 `id/method/database/species/input_kind/evidence_kind/unit/fdr_family`、
`completion/tested_count/significant_count/separate_display_group` 和
`threshold: {"field":"原q列","op":"<","value":0.05}`。
`input_kind` 为 `single_trait` 或 `mtag_pair`；`evidence_kind` 为 `enrichment`、`gene_support` 或 `plan`。
有结果时提供 `table: {"path":"原表.tsv.gz","id_columns":["pair","annotation"],
"filters":{"panel":["GTEx_v8"]},"significance_predicates":[{"field":"原q列","op":"<","value":0.05}]}`。
路径相对清单，支持 TSV/TSV.gz；过滤、唯一ID和显著性谓词均由项目明确给定，工具不猜列或重算 FDR。
附加的方向/HEIDI条件须写成额外谓词。不同输入层级、物种、单位、证据种类或 `analysis_role`
必须分开 `separate_display_group`；未指定 `analysis_role` 时为 `standard`。

状态区分 `completed_significant`、`completed_zero_significant`、`not_run`、`failed`、`partial`、
`superseded` 和 `completed_invalid_models`。后五类需 `status_note`；未运行/失败不能声称已有记录。
全模型无效不能写为零显著：声明 `valid_model_count: 0` 和 `invalid_model_count: tested_count`。
可用 `table.model_valid_predicates` 对原模型有效性列逐行核对；只有声明计数而无判定列时，
报告明确标为 `model_validity_count_verified: false`。计划中尚无阈值时用 `threshold: null`
和 `threshold_note` 解释，不能编造阈值。该清单通过仍不证明项目文件系统已经搜全。
