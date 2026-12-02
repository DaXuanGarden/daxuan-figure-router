# 新技能进入绘图流程

目的：让新安装或更新后的技能进入准确路由，同时保留现有图、语言与统计合同。

1. **发现**：在项目目录搜索当前缺口，例如 `scipilot 图例 紧凑布局`；检查 `review_candidates`。这只是词面命中，不能证明某个交通规划技能也适用于图表间距。
2. **核验**：运行 `python scripts/skill_index.py review <准确名称或ID>`。若存在同名不同来源，明确选择安装路径；不得默认取第一个。`--limit` 默认 5、最多 20 个内容候选，保留匹配总数、歧义与截断标记。每包最多显示 3 个安装、16 个标题（每标题 240 字符）、1,200 字符描述、12 个入口摘要，以及每个标准资源目录的 12 个直接文件。它不下载、导入或执行资源，不跟随资源链接或逃逸 symlink。此处限制展示输出，不是扫描耗时或内存硬上限。
3. **精读**：读取选定 SKILL 和它要求的资源。记录输入种类、后端、输出、排除场景和选定入口；特别区分渲染已有结果与重新拟合/检验。
4. **登记**：仅在维护者获授权改技能时更新 `capabilities.json` 的精确路径和当前来源 hash。入口另有 hash；未知字段保持未知。文件存在不等于依赖、运行、科学正确性或审美通过。
5. **选择职责**：已有 R 图继续用 R；可以只借用 SciPilot 的 PDF/PNG 检查，不必重写数据图。Python 新图可以使用其绘制流程。调色继承已确认映射，仅调用配色助手所需部分。
6. **回放与成图**：分别记录检索结果、实际脚本运行、输出路径与预览审阅。至少一个应命中案例、一个近似但不应兼容的案例和一个旧路线回归；改路由不意味着重新分析数据。

## 已核验的新增入口

`scipilot-figure-skill`：Python 数据图/图型顾问；不是机制示意图工具。`profile_data` 是描述性剖析，其样本量/相关提示不能套用于已汇总证据计数。`visual_qa` 返回缺字、越界与刻度警告；必须另读实际 PNG。`check_figure` 是文件检查，并不保证所有字体警告均正确，需核对实际嵌入字体。

配色技能更新后必须复读其当前规则。本轮已重新核验 `daxuan-journal-palette`：抽卡、图片生成与提色按用户请求触发；仅为统一现有图，不自动抽卡或重置整图主题。

## 可复现的测试

```bash
python -m unittest discover -s tests -p 'test_skill_index.py' -v
python scripts/skill_index.py review scipilot-figure-skill
python scripts/skill_index.py search "scipilot 紧凑布局 图例" --intent edit --language python
python scripts/skill_index.py search "daxuan-journal-palette 配色" --intent palette
```

测试使用临时目录和合成技能，不依赖个人项目数据。应验证未知来源不自动获得兼容资格、来源变化后旧摘要失效、同名来源不互换、脚本未执行、核验输出有界且未写入卡片。项目真实回放另存于项目审计目录，避免把私有研究数据放进公共技能。
