---
name: daxuan-figure-router
description: 发现并路由 Codex 用户、项目与插件中的科研绘图技能；支持多方案比较、分工评审、修改复核，以及新服务器初始化时补齐有核实来源的缺项和隔离绘图环境。用于科研选图、出图、改图、综合打磨或配置绘图 Skill；保留用户指定技能、现有代码和语言，小改图沿用短路线。
---

# Daxuan Figure Router

作者与维护者：Daxuan（DaXuanGarden）。

把绘图任务交给合适的已有技能，并继续完成用户要求的绘图或修改。只要求推荐时，交付推荐即可。本技能负责选择和交接，实际绘图规则来自选中的技能。

## 先定这次要做什么

从请求和已有文件提取：新图/改图/选图/配色/终检/示意图；科学问题、比较或关系；输入是现有代码、原始观测、已完成结果还是参考图片；源代码语言、用户点名的技能；输出格式或可编辑要求。已知信息直接继承，只追问会影响正确性的缺项。不能仅凭列名推断实验单位、配对关系或不确定性的定义。

优先级：用户明确要求 → 现有项目代码与本次已确认选择 → 领域和图型匹配 → 通用绘图能力 → 可选配色、模板、终检。用户指定技能与语言不兼容时先说明具体冲突，保留能满足硬条件的选择；不要偷偷换语言。

| 当前任务 | 首选处理 | 何时再看别的技能 |
|---|---|---|
| 已有代码，只改颜色、字号、标注、布局或导出 | 直接修改原脚本，保留数据、模型、数值和语言 | 遇到具体问题才读 `ggplot2-pub`（R）、Python 绘图能力或配色/终检技能 |
| 不知道画什么图 | 按科学问题、数据结构和实验单位选表达；R 可优先看 `easyplot`，Python 可优先看 `make-sci-data-figures` | 主技能不能覆盖该图型时再找模板或领域技能；不能仅凭列名推断配对/独立样本 |
| 同一数据给几种好看的图/森林图太复杂/多方案让作者选 | 进入下述候选比较，默认先做 3 个差别明确的实际图 | 先改变合法编码或布局；作者只要换配色时显式采用样式比较 |
| 已知图型的新数据图 | 专题适配明确时选领域技能，否则选一个语言匹配的通用主技能 | 仅为缺少的能力加助手；不要同时加载多个通用全流程主控 |
| GWAS/MAGMA/TWAS/SMR/MR 等已有结果出图 | 先查 `gwas-figure` 的具体 unit/模板和语言 | 总技能支持 R/Python 不代表每个 unit 都支持两者；只绘图不触发全套 GWAS/MR 分析 |
| 多面板、全图组织 | 保留原组图脚本；新图按语言选 `nature-figure`、`easyplot` 或 Python 的 `scipilot-figure-skill` 之一 | 保持一个组图负责人、一个已确认样式来源，不让两套主控互相重启流程 |
| 只配色/统一样式 | 保留原绘图者；`daxuan-journal-palette` 或 `sci-color-palettes` 负责当前缺口 | 已有色板就继承；只取色值不重置全图主题；个人风格包仅在用户或项目选用时加入 |
| 只查成图质量/科学影像 | `polish-sci-figures` / `standardize-sci-images` 对应当前对象 | 前者不要求把 R 图改写成 Python；后者的比例尺需要真实校准 |
| 流程、机制、插画、截图重建 | 检索对应示意/重建能力，先核对运行入口与输出格式 | `figure-spec` 本机可能只有说明；生成服务、PPT 重建需另查实际工具，不能凭已安装就声称可用 |

图型、领域和样式分别判断：forest/heatmap/map 是图的形式，不足以认定 GWAS、MR 或其他领域；期刊名与配色只决定样式，不能覆盖输入和分析范围。领域证据来自用户说明或项目文件。

## 找到候选，再读原文

新用户配置优先补齐[八项核心绘图能力](references/core-figure-stack.md)，
不要先要求安装全部 82 项目录能力。先沿用已有代码；新任务从核心集合选择一个主执行者，
再按缺口加入风格参考或终检。`make-sci-data-figures`、`easyplot`、
`academic-figure-skill`、`StatsVisual-Skill`、`ggplot2-pub` 用于匹配的绘图任务；
`polish-sci-figures` 负责已有成图的终检；`journal-ggplot-stylebook` 与
`r-topjournal-plotting` 按本机合法副本、资源和实际入口使用。
当前核心不能覆盖时继续检索完整目录，不以核心名单排除专用 GWAS 或单细胞入口。

使用本技能 `scripts/skill_index.py` 做只读检索，以下命令中的 `<本技能目录>` 为本文件所在目录；在用户项目目录运行，以发现项目技能：

```text
python <本技能目录>/scripts/skill_index.py search "森林图 forest" --intent create --role primary --language R --limit 4
python <本技能目录>/scripts/skill_index.py show gwas-figure
python <本技能目录>/scripts/skill_index.py review scipilot-figure-skill
python <本技能目录>/scripts/skill_index.py search "配色 palette" --intent palette
python <本技能目录>/scripts/skill_index.py vocabulary
python <本技能目录>/scripts/skill_index.py doctor
```

脚本只找候选、核对文件，不替代任务判断，也不执行被选技能。优先提取图型、领域和当前缺口的短关键词；常见中文图词可归一化，但不能假定脚本理解整句请求。`search` 默认返回少量摘要和命中依据，`show` 或 `--details` 展开。先看摘要；只完整读取选中技能的 `SKILL.md` 和它明确要求的 `PORTABLE.md`、unit 配方或模板。候选不能满足条件时再读备选，不把所有绘图技能加载一遍。得分不是正确率，也不能代替语言、输入和输出核验。

检索覆盖用户技能、Agent 技能、当前项目技能和本机插件技能。精读过的能力见 [references/capabilities.json](references/capabilities.json)。带过滤的 `candidates` 使用当前已核验摘要；新装、迁移或源变更后命中的未知能力在有界 `review_candidates` 中等待复读，不能当成已兼容。旧卡片不再证明当前语言或能力。点名技能时先无过滤 `show` 找真实入口，再读原文判断。同名条目或同家族变体按项目上下文选定准确路径；不要仅凭同名套用卡片或互换不同包。

首次配置、检查覆盖或更新本机清单时，运行 `python <本技能目录>/scripts/skill_inventory.py`。
它扫描全部已安装 Skill 的元数据，列出已审阅路由、待审阅的新版本、缺失资源和范围外项目。
当前目录含 82 张来源核验卡，覆盖通用统计图、GWAS/单细胞、Vivid、FigMirror、
机制与架构图、地图与交通可视化，以及配色、QA 和可编辑展示助手。
写作、仿真与分析流程中提到“图”不等于独立绘图者；这些条目仍可无过滤检索。
新增或变更项不能仅凭名称自动继承能力。精读后维护卡片，不在普通绘图时自动改写 Skill。
迁移时只接受明确登记的扫描根相对路径与来源 hash；嵌套包保留相互引用关系。

新技能或源变更时，使用 `review <准确名称或ID>` 生成只读核验包：列出同名来源的当前 hash、正文标题、有限资源清单和待核验项；输出带总数与截断标记，不保证一次展示全部来源。它不执行脚本、不自动登记，也不把旧卡片当新能力。读原文并核对具体入口后，维护者可更新能力卡；只读检索时保持原样。把“来源已核验”“当前任务已运行”“实际图已读图审阅”分开记录。具体闭环与回放示例见 [新技能核验](references/new-skill-review.md)。

找新数据图的主执行者时可加 `--role primary`；配色、QA等独立任务按其职责检索，不强制这个角色。`--language` 约束本次继续编辑/生成的数据图源代码。取色、QA、PPT重建或参考检索使用对应 `--intent`，不把源图的R/Python语言强加给这些助手。SVG/PPTX是输出形式，不能当执行后端。`--domain`/`--tag` 使用 `vocabulary` 给出的词；`generic`→`general`、`clinical`→`medical` 会明确归一化。未提供检索词时，未知候选只显示待核验数量；补充具体词后再检索，不按名字任意推荐。

没有命中时，先看过滤诊断与待核验候选，核对扫描根和合法词值，再用图型英文、领域词、已知包/函数名或技能名做一次扩展检索。按需无过滤复检；卡片遗漏不等于原技能没有能力。仍无合适能力则明确缺口，可用现有绘图库直接完成，不编造 skill/API。安装缺失技能走下述明确的 bootstrap 流程。

## 选到技能后，核对具体入口

读取当前 unit/模板/函数，确认路径、后端、必需输入、是否拟合或检验、来源与输出。部分高频入口记录在卡片的 `entry_points`；存在性与内容hash只提供导航证据，依赖和实际运行仍需检查。不要给整套技能或每个unit统一贴一个语言标签。

把输入区分为原始观测、已完成结果、现有代码或图片。用户只要绘图/改图时，选渲染已有结果的入口；`analysis_effect` 为 `refit_or_test` 或 `unknown` 的模板先精读确认，不能直接运行来重做分析。历史文章adapter只有在数据与来源合同匹配时才可执行，否则只作参考。模板中的默认P/FDR列、阈值、过滤和分组必须与本次已确认表达一致。

### 紧凑子图与“收紧”改图

作者要求“收紧、紧凑、少留白”时，先判定目标是独立整图还是主图中的子图，并记录最终物理宽高。紧凑表示提高有效信息密度，不等于把所有元素一起缩小。冻结数据、效应/P值、阈值、FDR与分类；优先删去重复标题/图例、压缩图例行距和面板内边距、合并冗余标注，再调整数据区比例。不得为追求小画布而把标签压到难读，也不能静默改变统计筛选。

密集类别图先明确主图只需要回答的视觉问题，再决定直接标签数量。代表性标签按预先说明的统计排序选取，并用数据表保留完整显著结果；不把所有记录都塞进子图。相邻类别的长标签应使用可解释的简称、受约束的避让或短引线，并在图注/附表保留全名。终检必须查看真实渲染的 PNG 与矢量文件，至少在目标物理尺寸检查裁切、标签/图例碰撞、点标记可辨性和字体可读性；报告尺寸、标签规则、保留的记录数与变更前后差异。若变紧后出现碰撞或阅读困难，回退画布缩小，优先减少冗余而不是继续压缩字体。

### GWAS 图形的 FigureBrief 与 recipe

已完成 GWAS/post-GWAS 结果进入比较流程前，可用本技能提供的
`scripts/figure_brief.py` 校验项目级 `FigureBrief`。它记录研究问题、结果来源、
图形候选、证据边界和输出要求；校验器只检查结构和路径标签，不计算统计量，
也不会执行绘图代码。GWAS 图形的最小输入字段和“只显示、不重跑上游分析”的边界
见 [GWAS figure recipes](references/gwas-figure-recipes.json)。

```text
python <本技能目录>/scripts/figure_brief.py validate --brief path/to/brief.json
python <本技能目录>/scripts/figure_brief.py validate --brief path/to/brief.json --check-paths
python <本技能目录>/scripts/figure_brief.py list-recipes
```

当 `FigureBrief.data_status` 为 `accepted-results` 时，路由器应选择能读取已验收结果
的 renderer；`--check-paths` 仅在项目本地审计时使用。项目级 brief 可用
`project_root` 指定稳定的项目根目录，避免把 brief 所在的结果目录误当作路径根。recipe 的
`analysis_effect` 固定为 `none`，因此不能以画图为理由重新运行 LDSC、PLACO+、coloc、
MR 或基因分析。ANNOVAR 候选映射、MAGMA 结果和因果结论必须在 FigureBrief 中分开描述。

已有局部遗传共享结果、参考图包含 local heritability、需要给区域标注基因，或组合全局与局部面板时，
再读 [局部遗传架构改图合同](references/local-genetic-architecture.md)。先核对实际统计量，
再借鉴参考版式；标签多少、类别色条和图例布局不能改变显著性定义。发现已验收表中的可证实
整理错误时，先说明，再生成有差异审计的修正版，不静默覆盖历史结果或重跑 GWAS。

例如：已有HR/CI表想借Lancet样式，不能直接运行会从生存数据拟合Cox的模板；MAGMA使用R时，应继续找通用R模板，不能因历史adapter标Python就换语言。样式参考与实际执行可以由不同能力承担。

### 同一数据，给作者可选择的实际图

作者要求“全部结果/全部数据库”“多种形式尽量全面”或反馈文件打不开时，先执行
[完整结果图册合同](references/result-atlas.md)：区分结果全集与同数据比较集合，
完整列出来源和零显著状态，交付可直接阅读的结果列表及真实预览。
不得把上一次主图的两个数据库或Top-N默认为全部结果；同一记录的不同图型与不同显示子集分别声明。
需要时用 `scripts/display_coverage.py` 核对实际各页记录、分母和原P/q，避免只冻结文件却漏画结果。

作者说“多给几种好看的样式”“同一份结果还有什么图”“森林图太复杂，简化给我选”时，
直接执行 [候选比较工作流](references/comparison-workflow.md)，不要只给图型名称。
默认先生成 **3 个**有理由的方案；用户指定数量时继承。通常包括一个简洁基线、一个不同的
合法视觉编码、一个适合看整体模式的布局。若只有一种科学上合适的表达，就说明并给版式变体。
只换色、字体或标题不算三种表达；不要为凑形式增加无意义的信息层。

先固定同一批记录、数值、筛选和 FDR 家族。候选可以显示这些记录的不同字段，但未展示字段
仍保留在共享输入及分析记录；效果/区间和 P 值不是同一量。仅有组织名称与 P 值时，采用
显著性点图、棒棒糖图或矩阵；不能把 P 值当效应，或制造 CI 后称为森林图。真实效应森林图
保留原估计值及有来源的区间，也可删去重复的数值列来简化。

新比较 brief 声明 `comparison_mode: alternative_forms`，每个候选以 `encoding` 明确
`mark`、`layout`、`statistic`、`uncertainty`；验证器会拒绝只改色的重复声明与 P 值森林图。
仅比较样式时改用 `style_only`。旧 brief 保持兼容。验证声明不等于看过实际图：仍需核对
真实绘制的记录、统计量、尺度、图例与裁切，并提供预览、可编辑输出和每个候选的一句话取舍。
先给真实图供作者选择，选定后再精修；不要代替作者把某个方案记成已确认偏好。

### 多 Skill 评审与修改复核

作者希望综合不同绘图能力、比较方案并打磨时，接在候选比较之后执行
[评审与精修流程](references/review-and-refinement.md)。一个负责人继承原代码与语言；
按缺口选择科学/语义、版式、配色、导出审阅能力，只读取当前职责需要的规则。
小改字号或颜色继续走短路线，不强制三方案或完整评审。

审阅实际 PNG，按需要查看原生 PDF/SVG；每条建议绑定候选版本和图件 hash，说明
面板/元素、问题、可执行改动及验收方式。路由器裁决冲突，逐条记录采纳、不采纳或延期及理由，
再交回同一个绘图负责人修改。科学问题不能被美观分抵消；多个 Skill 的主题不能直接叠加。

用 `scripts/review_cycle.py` 记录审阅、决定、新渲染和同职责复核。采纳不等于解决，旧图 pass
不继承给新图；`blocked_environment` 与 `rejected_by_author` 分开。通常最多两轮精修，
仍未解决的项直接报告。工具核验声明与文件，不自动执行 Skill，也不能证明 Agent 真正看过图。
交付候选与修改前后真实对照、可编辑输出、代码及版本清单；作者选择与代理推荐分别记录。

### 多方法证据图：重复不满意时先检查编码

作者反复说“单调、方块丑、模块太远”，或想把方法计数改堆积时，读取
[证据图设计合同](references/evidence-design.md)。先明确问题、计数单位、方法重叠和冗余模块，
再画三种真实候选。用 `scripts/summarise_memberships.py` 核对互斥组合、分母和跨组去重；
重叠的方法计数不能直接堆积。方法身份用定性色/固定位置，支持等级用有序明度或大小，
保持论文已有性状分类色。紧凑通过删除冗余标题和压缩间距实现，不能缩小可读字体。

进入实际绘图前，先用 `scripts/evidence_brief.py` 校验文章级面板合同：

```text
python <本技能目录>/scripts/evidence_brief.py validate \
  --brief path/to/evidence-brief.json --json
```

该校验器只检查 `hero_question`、单位、分母、方法重叠、主面板/摘要/机制面板职责和
`analysis_effect: none`；它不读取、重算或改变任何 GWAS、MAGMA、TWAS、SMR、MR 或共定位结果。
当面板从 `gene×trait-pair` 改为 `gene×tissue` 时，必须显式声明单位变化；重叠方法若使用堆积
编码，必须声明互斥组合或支持等级，不能把方法命中直接相加。

### 有边界的灵感与自进化

当作者希望“参考更多论文图、比较多种表达，并逐渐形成自己的审美”时，使用
`scripts/evolution.py` 建立独立的 Figure evolution memory。它只追加记录四类事件：
参考图、作者选择、失败原因和待审阅的规则提议。它不下载参考素材，不改写 Skill 或
绘图脚本，不改变统计结果，也不自动推送 GitHub。

```text
python <本技能目录>/scripts/evolution.py init --memory ./figure-memory
python <本技能目录>/scripts/evolution.py add-reference --memory ./figure-memory \
  --id circular-01 --title "Trait-locus-gene circular figure" \
  --kind reference-image --source-url https://example.org/figure \
  --tag circular --tag trait-locus-gene
python <本技能目录>/scripts/evolution.py record-choice --memory ./figure-memory \
  --variant-id circular-gene --reason "层级关系更容易追踪" \
  --prefer compact-legend --avoid dense-labels
python <本技能目录>/scripts/evolution.py record-failure --memory ./figure-memory \
  --area legend --reason "双栏尺寸下图例裁切" \
  --action "采用图下独立图例带" \
  --tag crop
python <本技能目录>/scripts/evolution.py gallery --memory ./figure-memory \
  --out ./figure-memory/gallery.html
python <本技能目录>/scripts/evolution.py check --memory ./figure-memory
```

参考图的 `claim_scope` 默认是 `style-only`；它不能提供数据、阈值、因果关系或基因注释
证据。候选图仍需经过 `comparison.py select`，然后再记录 `record-choice`。重复失败只能
形成 `propose-rule` 待审阅事件；只有作者明确确认、维护者修改代码并通过测试后，规则才
能进入下一版。若使用 `agent-figure-gallery`，导出的选择只作为参考证据，仍需人工审阅
后写入 memory；图库预览不能当作可执行模板。FigureBrief 的 `evolution_policy` 必须保留
`automatic_skill_self_edit: false`、`automatic_github_push: false` 和
`human_confirmation_required: true`。

### 文章式基因证据架构

当作者要求参考高水平文章的整套图形、整合 MAGMA/TWAS/SMR，或把基因水平结果组织成主图
和补充图时，读取 [article-inspired-gene-evidence.md](references/article-inspired-gene-evidence.md)。
它把“研究设计、全局景观、方法交集、重复基因、组织证据、位点共定位和机制区域”拆成
不同的面板职责，避免把 `gene×outcome`、`gene×tissue`、`locus×trait` 混成一个单位。

最低路由规则如下：

1. 先声明单位、分母、FDR 家族和来源表，再选矩阵、环形图、组合柱图或网络；
2. 方法身份用固定位置/定性色，支持等级用有序明度或大小，结局类别沿用项目色板；
3. `same_tissue` 是 TWAS–SMR 的附加注释，不是第四种方法；PLACO+/coloc 只能通过精确
   `ensembl + trait_pair` 连接，不能由邻近基因或物理位置推断；
4. 文章式候选默认先生成方法点阵、环形证据图和组合/重复支持摘要三种真实候选，统一
   输入快照后再由作者选择；只换颜色属于 `style_only`；
5. 每个候选必须同时输出可编辑矢量文件、PNG 预览、显示子表、manifest 和 QA 记录，
   并将“证据关联”与“因果/药物靶点”写成不同的 claim scope。

这套适配器只借用参考文章的证据组织方式，不继承文章的样本量、阈值、祖源、精细定位
或因果结论。

## 多性状共定位：把共享成员关系画清楚

已有 HyPrColoc 结果、作者认可点阵但不易看出“哪个位点共享哪些性状”时，读取 [专题交接合同](references/multitrait-colocalization.md)。继承现有 R/Python 代码和已确认布局，优先尝试极淡中性隔行带，让候选 rsID、基因、成员点和 cluster PP 沿同一行可追踪。

交接必须绑定真实区域/簇记录与精确性状集合：cluster PP 使用 `posterior_prob`；候选 SNP 的 `posterior_explained_by_snp` 单独保存，不能互相回填。成员点只来自 `in_cluster`；保留 `in_input` 区分未入簇与区域未输入。不要跨空白连线，不把共定位写成已证实的性状间因果效应。用 `scripts/check_cluster_membership.py` 验证来源与绘制成员集合，再打开实际 PDF/SVG 查行对齐、字体和裁切；脚本 PASS 不替代成图审阅。可复现的公开样例见 [synthetic demo](examples/cluster-membership/README.md)。

## 决策后直接交接

通常选择一个主执行技能；按当前缺口加入助手。已有脚本足以完成小修改时，执行目标就是原代码，允许没有额外主技能；只配色或QA时，对应助手可承担这次主任务。向用户用一两句说明“沿用什么/选谁、负责什么、为什么”，然后继续任务，勿把路由建议当成绘图任务的终点。用户要求选方案或缺少关键数据时才停在相应节点。

向所选技能传入：科学问题、已有数据/脚本、语言、已确认图型和样式、输出要求、它负责的范围。它们是上下文，不是假定各技能都接受同一种 JSON 参数。继承已回答问题与已有授权；不能重复开启选型访谈，也不能因子技能的默认流程扩展任务。

内部保留精简依据：任务/输入状态 → 原代码或准确技能路径及入口 → 语言与结果边界 → 助手职责 → 下一步。只在需要审阅或评测时展开记录，不强制用户填写表格。记录格式和验证方法见 [references/routing-records.md](references/routing-records.md)。

发生冲突时，以用户要求和项目约定裁决，使用原生后端配置适配。`sci-color-palettes` 与主技能的编码/主题默认可能不同；先确定需要的颜色、形状、线型，再应用。不要混用多个风格包的全局主题。用户要求全矢量/可编辑时，排除把整个数据面板栅格化的组图方式。

以下情况要改变选择，而不是硬套：必需模板缺失、运行工具未暴露、语言不兼容、输出形式不符、外部服务尚不可用。文件存在仅表示资源存在，依赖和实际运行仍需按所选技能检查。

特别注意：`StatsVisual-Skill-Extension` 用于维护/扩展模板，不是常规画图主技能；`r-topjournal-plotting` 的缺失资产不应被当成现成模板；`agent-figure-gallery` 是参考检索，预览可见不代表源代码可运行。不要让被选技能再递归调用本路由器。

绘图后沿用主技能的验证要求，检查实际输出；只有路由/检索被测过时，只报告路由验证，不声称完成了科研图的真实渲染验证。


## 同事安装与缺失技能

用户要求“安装并配置/迁移这个路由器及绘图技能”即授权完成相应初始化；先读取
`scripts/bootstrap.py plan`，再执行 `install`，不重复询问同一次安装的确认。
默认执行 `core_figures`，优先检查并补齐八项核心 Skill。公开来源先安装，已有匹配身份
自动跳过并保留定制内容；需要个人授权副本的缺项明确报告，不擅自分发或用同名包代替。
核心缺项未解决时，不能把“可路由”或“已安装部分”写成八项已齐备。
`--summary` 给出简短状态与获取提示，完整结果保存在 `setup-report.json`。
仅在用户要扩展时选 `--profile all_public`；它把可公开安装的核心项放在其余公开来源前面。
只装特定集合也可用 `--profile python_starter`、`r_starter` 或 `--skill 名称`。
单纯绘图、检索、`doctor`、`plan` 和 `status` 不触发下载或环境修改。

需要准备运行环境时，Python 使用 `--prepare-python python_core` 或 `python_scientific`，
R 使用 `--prepare-r r_ggplot`。只安装到路由器管理的独立 venv/用户库；检查新环境的
实际包和解释器，输出 `setup-report.json`。任务按报告中的解释器或 R 库执行，
继续检查所选模板的附加包、字体、导出工具与宿主服务。
包下载受网络和平台限制；失败保留为 `blocked_environment`，不能记成已适配。
网络慢时使用有界的 `--runtime-timeout`；离线计算节点可显式给 `--wheelhouse`，
关闭包索引，仅安装兼容二进制轮包。已有环境在 `status` 中重新核实，不因未请求重装而丢失。

公开版本与本机同名定制版本可能不同。新装后先读当前 `SKILL.md` 与入口再使用；
hash 不符保持待审阅。受限授权、来源未核实或宿主专用的内容不冒充可公开安装包。
初始化后按报告中的 `routing.review_queue` 读取当前任务相关的来源和入口，完成新服务器的
实际选择与交接；不要让用户逐个手动找目录。读取结果可用于当前任务，只有维护者审阅后
才持久更新公共能力卡。历史卡片里的资源缺项不能当成不同公开版本的实际缺陷。
Vivid 需保留父包，FigMirror 另需 Agent 配置，官方插件需对应宿主；不要只复制子目录。
不迁移凭据、活动作业，不执行下载 Skill 的安装钩子，不因初始化调用收费生成服务。
一键命令和完整边界见 [新服务器安装与适配](references/portable-setup.md)；
底层仅安装文件的接口仍见 [skill-bootstrap.md](references/skill-bootstrap.md)。

## 查找可复现的绘图示例

需要看实际图、输入字段或可运行代码时，按图型检索本仓库的独立示例：

```text
python <本技能目录>/scripts/gallery_examples.py list --tag omics
python <本技能目录>/scripts/gallery_examples.py list --tag paired
python <本技能目录>/scripts/gallery_examples.py check
```

六个示例的 CSV、源代码、原生 PNG/SVG/PDF 与复现命令见
[示例项目](examples/gallery/README.md)。保留源值、实验单位、配对 ID 和显示阈值；
按实际任务选择 Skill 和入口。示例中的候选路由只提供导航，不证明对应 Skill 已被执行。
这六份独立输入不能冒充同一数据的六种候选，也不能替代用户的真实结果。
`check` 核对已发布文件及源表与显示记录，不评判美观；维护示例后须重跑 renderer、
核对实际图形中的值，并读图检查标签、图例及裁切，再更新目录中的文件 hash。

维护公开文档时，以英文 `README.md` 为默认入口，中文保持在 `README.zh-CN.md`，
两份命令与安装范围必须一致。作者署名沿用本仓库实际作者；不自动插入第三方个人介绍、
打赏二维码或资料页。代码和资源的必要许可证、版权通知及可核实来源单独保留。
