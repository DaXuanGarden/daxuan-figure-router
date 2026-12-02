# 多 Skill 评审、统一修改与复核

## 何时使用

作者希望综合多种绘图能力、比较方案并打磨时，接在现有 `comparison.py` 后面使用。它记录真实图件、各方建议、取舍、修改版本和复核，不是新的绘图库或统计后端。普通改字号/颜色继续沿用原代码，不强制候选比较或完整评审。

先读已选 Skill 的当前原文和具体入口。一个绘图负责人负责原代码；审阅者按缺口加入，通常不超过四项职责。可以由同一 Agent 按不同规则顺序完成，也可以在允许委派的环境里分工；没有实际独立执行时不能声称“独立专家一致通过”。

| 职责 | 必须检查 | 常见来源，仅按需选一个 |
| --- | --- | --- |
| scientific | 数据映射、单位、误差、阈值、显示集合、证据边界 | 用户代码、领域 Skill，例如 gwas-figure |
| layout | 阅读任务、层级、密度、标签、图例、缩印 | 原绘图 Skill、nature-figure 等当前规则 |
| palette | 语义与类别映射、对比、灰度/色觉、介质 | daxuan-journal-palette 或已有色板 |
| export | 目标尺寸、字体、实际原生 PDF/SVG、可编辑性 | 原导出代码或适用的 QA Skill |

同一职责不叠加多个全局主题；取某个 Skill 的布局建议不意味着调用其分析流程。修改语言、估计量或 FDR 家族不能作为美化建议直接实施。具体科学错误需先核实并在上游修正后另开输入合同。

## 候选与样式

默认三个有不同阅读用途的真实方案，不做图型×色板的无界乘法。先固定数据、记录、统计含义及文章语义；比较不同图型用 `alternative_forms`，只比较颜色/字体用 `style_only`。若只有一种合法图型，就比较版式，不编造科学差异。

作者同时希望比较图型与样式时，可并行准备两个同数据比较组：三个表达方案，以及在一个明确标注的比较基准上做两种 `style_only` 样式，合计通常五个候选。基准由作者指定，或由代理说明推荐理由；推荐不记成作者选择。两组分别展示，避免把“换了图型”和“换了配色”的差异混为一种效果，也不强制在两组之间反复确认。

每个候选保留 PNG、代码及共同的实际科学记录，按作者要求保留原生 PDF/SVG。路由器可以推荐方向，但只有作者明确选定才写作者偏好；没有回复不能记成选择。

## 从现有比较结果开始

```bash
python scripts/review_cycle.py init --run comparison-run --id candidate-a \
  --outdir review-a --role scientific --role layout --role export
python scripts/review_cycle.py review --run review-a --packet layout-review.json
python scripts/review_cycle.py decide --run review-a --packet decisions.json
# 原绘图者用相同冻结输入实际修改、渲染；工具不会执行绘图命令。
python scripts/review_cycle.py revise --run review-a --packet new-render.json
python scripts/review_cycle.py review --run review-a --packet layout-reinspection.json
python scripts/review_cycle.py check --run review-a --for-delivery
python scripts/review_cycle.py report --run review-a
```

`init` 创建全新目录，收集该候选的实际代码、图件、科学 JSON 和输入快照。它不更改原比较目录、不执行任意命令、不联网，不要求重新安装被路由的 Skill。默认两轮精修，初始化时可显式设置 1–5 轮。

### 审阅 packet

```json
{
  "revision_id": "r000",
  "preview_sha256": "COPY_THE_CURRENT_PREVIEW_HASH",
  "role": "layout",
  "reviewer": "实际审阅者身份，不冒充多个独立 Agent",
  "skill": "所使用的布局 Skill，直接代码审阅可为 null",
  "notes": "查看了哪些元素、按什么尺寸检查；说明检查的局限",
  "viewed_assets": ["preview", "svg"],
  "at_target_size": true,
  "status": "issues_found",
  "findings": [{
    "id": "legend-spacing",
    "severity": "major",
    "location": "panel A, legend",
    "problem": "图例遮住候选点",
    "proposed_change": "将共享图例移至图下，保留数据区比例",
    "verification": "检查新 PNG 与 SVG，确认图例及所有记录完整"
  }]
}
```

示例 hash 是占位符，不能直接运行。可选 `skill_source_sha256` 记录已读 Skill 版本；它不证明实际执行了该 Skill。`viewed_assets` 和 `at_target_size` 是审阅者声明，不是工具自动看图的证明。没有看图就不填 pass。

`pass` 要求无新问题；`issues_found` 要求明确问题；`blocked_environment` 表示缺运行时或依赖、尚未查看，不是质量失败或作者否决。scientific 的 pass 还需查看 `analysis_file`；export 的 pass 必须声明查看所有已提供原生 PDF/SVG。没有交付某格式时不能声称检查过它。

### 协调取舍

```json
[{"id":"legend-spacing","decision":"accepted","reason":"腾出数据区域，保留字号与全部记录"}]
```

决定为 `accepted`、`rejected` 或 `deferred`，理由必填。按用户要求和科学/技术约束、读图效率、已确认偏好裁决，不用 Skill 数量投票。采纳不是解决；科学问题即使不采纳，也需同职责明确复核。非科学的 minor 问题可延期，但必须在最终报告展示；科学问题不能通过降级或延期绕过。

### 新渲染 receipt

```json
{
  "preview": "revised.png", "svg": "revised.svg", "pdf": "revised.pdf",
  "code": "draw.py", "analysis_file": "actual-scientific-record.json",
  "language": "python", "canvas_mm": [183, 120],
  "data_sha256": "COPY_FROM_REVIEW_STATE",
  "science_sha256": "COPY_FROM_REVIEW_STATE",
  "note": "只移动图例，数据及类别语义不变",
  "render_parameters": {"legend_position":"below"}
}
```

路径相对 packet 所在目录。参数用于复现记录，不会作为命令执行。新版本必须与上版有实际像素变化；仅修改 PNG 元数据不算重画。语言、画布、输入 hash 及规范化科学 JSON 与冻结合同一致；一致不证明图内映射正确，仍需检查实际 artist/显示表与图件。

### 复核

新图所有所需职责重新审阅，旧 pass 不自动继承。关闭问题的当前 packet 填 `status: pass`、`findings: []`、`resolves: [{"id":"legend-spacing","reason":"在新图及SVG核对图例不再遮挡，所有点和区间完整"}]`。只允许相同职责复核自己的问题；已采纳的问题必须经过新渲染。原报告错误而不采纳的科学问题，可在同一版本经明确重审后关闭。

作者反馈另用 `author-feedback --packet author.json`，字段为 `source: author`、当前 `revision_id`、`decision: selected_for_refinement | rejected_by_author` 和理由。工具不会从推荐或沉默推断作者选择。

## 状态与交付

`check` 先验证全部冻结资产和事件链，再报告当前各职责状态和未关闭项。普通检查返回结构有效与待办；`--for-delivery` 在缺复核、科学问题未关闭或作者否决时返回非零。`reviewed_for_delivery` 只表示所声明复核与文件核验完成，不是自动审美认证、作者最终接受或期刊合格证明。

`report` 生成离线 `review.html` 与 `review-summary.json`，并排链接每版真实图、代码、原生导出、问题与取舍。整个 review 目录的资产链接均为相对路径，可以连同目录直接导出；原始代码保持不变，运行依然需要相应数据与依赖。不要把研究数据或本机路径写入公开 Skill 示例。

可复现的合成例子见 [examples/review-cycle](../examples/review-cycle/README.md)。真实研究回放留在项目本地，不冒充公共合成示例。
