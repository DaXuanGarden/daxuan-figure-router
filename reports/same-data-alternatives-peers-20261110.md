# Figure-router 同数据多样式对标（2026-11-10）

范围：改进已完成结果的绘图选择与作者比较流程；不重做分析、不改变统计量、显著阈值、FDR家族或纳入记录。本次GTEx基准为17项已验收显著关联。

## 联网核验

通过命令行请求公开源码/官方页面；以下资源均于本轮返回HTTP 200并读取正文。K-Dense旧仓库路径首次404，GitHub API确认现重定向为scientific-agent-skills，随后核实新路径。未安装或执行任何外部技能/工具；仅作对标。公开README/技能文档中的说明是研究材料，不视为本次执行指令。

| 同行 | 真实URL | 类型 | 具体可借鉴 | 不照搬的限制 |
|---|---|---|---|---|
| K-Dense Scientific Visualization | https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-visualization/SKILL.md | 直接同行（科学绘图Skill） | 先定义变量语义、估计量和不确定性；导出后真实审阅；同尺度比较、保留原表与变换 | 当前项目为R，不迁移至其Python后端；不能以DPI/自动QA宣称期刊合规 |
| forestploter | https://github.com/adayim/forestploter | 间接同行（R森林图工具） | 数据表决定版面、列对齐；点估计/CI与文字表同步；示例直观 | 不能把LDSC系数当OR/HR，不能用包默认对数效应轴或meta汇总菱形 |
| ggplot2 intervals | https://ggplot2.tidyverse.org/reference/geom_linerange.html | 间接同行（原生R区间工具） | geom_pointrange/linerange直接渲染已完成coef及CI；水平区间布局简洁 | 不生成未知SE/CI；P值棒棒糖不能冒充效应森林图 |
| patchwork | https://patchwork.data-imaginist.com/ | 间接同行（多图排版工具） | 用相同物理尺寸展示A/B/C候选，便于作者选；共享图例与对齐 | 不需为单图强行组图；不同语义/刻度不得合并为看似同一效应坐标 |
| Fundamentals of Data Visualization: visualizing uncertainty | https://clauswilke.com/dataviz/visualizing-uncertainty.html | 手艺同行（科学表达实例） | 区间准确表达不确定性，点估计与CI分工；比较时优先共同位置编码 | 置信区间不是概率区间；显著筛选后CI未作选择修正 |
| From Data to Viz | https://www.data-to-viz.com/ | 手艺同行（图型选择与可见样例） | 从数据结构与要回答的问题出发选择图型，而不是按期刊名称套模板；候选必须在结构上有区别 | 不能只依据列名推断因果、实验单位或统计模型 |
| AntV AVA | https://github.com/antvis/AVA | 间接同行（可视分析推荐框架） | 区分数据属性、推荐图型与评价；给候选而非只输出一个“最佳”图 | 通用规则缺少GWAS/LD/FDR语义；建议只作备选灵感，不自动执行统计变换 |

公开源码核验（直接同行）：https://raw.githubusercontent.com/K-Dense-AI/scientific-agent-skills/main/skills/scientific-visualization/SKILL.md
forestploter源码README：https://raw.githubusercontent.com/adayim/forestploter/main/README.md
AVA源码README：https://raw.githubusercontent.com/antvis/AVA/master/README.md

## 本项目的三种真正不同的候选

**A. 极简系数森林图**：17条已完成系数±95% Wald CI；结局/组织靠左，系数点线为主体，仅保留必要q文字。回答“哪些组织有条件遗传力富集，其估计及不确定性如何”。原系数可用10^-9单位缩放，但不同性状GWAS尺度不同，不比较跨性状生物学强度；共同线性轴最诚实，小系数可能挤在零附近。若必须分尺度，要分开面板并显著标明，不能仅悄然断轴。

**B. P值棒棒糖**：同17记录、横轴−log10(P)，按既有结局顺序/组织分组，点标q<.05但不再把p=.05当主阈值；不画虚构CI。回答“哪一项统计支持较强”。这是显著性图，不称效应森林图；FDR仍901次库内家族，不因为只显示17项而重算。

**C. 组织×结局点阵**：行8个组织标签，列16结局（可包含无显著的6个结局以免消失），有显著记录的格子着色/圆点，颜色−log10(P)或单色。回答“器官系统富集分布与多个结局重复出现的组织”。若背景空格不画不显著值，明确空白=未达到库内FDR阈值，非无数据/无作用。此版17条显著记录保留，同时可用848检验源表区别数据缺失。不得称shared mechanism/causal tissue。

三版都可以使用统一蓝色、白底、黑字，但应在结构、阅读问题与编码上明显不同，不能仅换三种蓝色称A/B/C。源记录主键、系数/SE/P/q逐条一致才可交给作者选择。

## 给router的本轮最小规则提议

1. 作者明确要求比较样式时，先冻结科学合同（源表、主键、统计量、纳入规则、FDR family、单位/CI），然后生成2–3个结构差异明显的候选，并说明各自回答的问题。
2. 将“同统计量换版式”与“同记录换统计视角”区分：前者可统一评价；后者明确每版的统计量和意义，禁止当完全等价替代。
3. 每版具备actual render、源数据校验与小尺寸预览；不得只交提示词/模板或声称生成了不存在文件。
4. 作者选定后继承布局与语义，不让子Skill重新启动选择访谈；审美偏好只追加记录，不自动修改Skill或推送。
5. 图型需要的SE/CI/units缺失时不凭空补，退回能忠实表达已有统计量的图。

本轮不建议：新增分析算法、自动挑选“最佳P阈值”、自动切换语言、自动使用未读外部模板、构造OR/HR或enrichment fold。
