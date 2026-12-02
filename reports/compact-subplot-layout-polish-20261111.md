# 紧凑子图路由与图件改进记录

日期：2026-11-11  
范围：本地 Daxuan Figure Router、Luban 与 Roadmap LDSC-SEG 子图；只整理已完成分析结果，不重算统计。

## 发现

- 作者反复确认“紧凑、少留白”是跨图偏好；这次也明确区分了全局原则与单张图的标签特例。
- 路由器原先对“compact layout / whitespace / direct labels”等词的检索召回不够。一次紧凑子图查询只返回 imagegen，主要因为长词前缀被子串匹配。
- Roadmap v6 每个结局最多放 3 个完整组织名，共 38 个直接标签；在 7.2 × 3.7 英寸子图里，相邻标签拥挤。

## 本轮方案

| 方向 | 内容 | 判断 |
|---|---|---|
| A：只补检索词 | 加入紧凑/留白/子图同义词 | 改动小，但没有解决改图后如何验收 |
| B：路由、验收和实图一起完善 | 加词汇、短子串边界、紧凑子图工作流、回归测试；按该规则重排图并导出验收 | 本轮执行，能同时改进找技能和实际改图 |
| C：公开套件扩展 | 再做跨 runtime Showcase、CI 与发布资产 | 当前不做，尚无本轮发布授权，也不是解决该图的必要条件 |

## 改动

- `scripts/skill_index.py`：新增中文“紧凑/收紧/留白/子图/标签/图例重叠”词汇映射；只允许三字符图型词使用子串匹配，避免 `direct`→`directly`、`margin`→`marginal` 和单字母 `R` 噪声；将 `existing`、`paper` 作为检索停用词。
- `references/capabilities.json`：为 EasyPlot、ggplot2-pub、polish-sci-figures 增加紧凑子图、留白、标签与图例布局能力标签。
- `SKILL.md` 与 `README.md`：新增可执行的紧凑子图合同。先去掉重复说明、减少冗余标签和内边距，再按最终物理尺寸验收；不靠缩字号或删统计记录来伪造“紧凑”。
- `tests/test_skill_index.py`：新增中文和英文路由回归，包括 `direct` 不应因 `directly` 命中图像生成技能。
- Luban 的视觉类技能改进规则：把稳定作者偏好与单图例外分开记录；只把经确认的原则沉淀为通用规则。
- 项目新增 `plot_roadmap_manhattan_v7.R`，保留 v6 脚本和图不动。

## 实际图件

新图：`Original_GWAS_Roadmap_16outcome_Manhattan_v7_compact_subfigure`，6.8 × 3.5 英寸。每个结局最多标注一个代表性组织，按 Roadmap 数据库内 BH-FDR、再按原始 P 值排序；显示短名、全名保留在配套表中。所有显著记录和统计阈值保持不变。

| 检查项 | v6 | v7 | 变化 |
|---|---:|---:|---:|
| 画布 | 7.2 × 3.7 in | 6.8 × 3.5 in | 面积减少约 10.7% |
| 直接组织标签 | 38 | 14 | 减少约 63.2% |
| 结局 × 注释检验 | 6,336 | 6,336 | 不变 |
| Roadmap database-wide BH-FDR 显著记录 | 160 | 160 | 不变 |
| outcome-biosample 支持标签 | 88 | 88 | 不变，完整列表仍在 TSV |

人工查看了最终 PNG 和 PDF 渲染：轴标签未裁切，14 个短标签清楚，顶部图例已居中且未与首个色标相碰。PNG 为 4080 × 2100、600 dpi、白底；PDF 字体 Arial 已嵌入；SVG 为 56 个可编辑文字对象、无内嵌位图。完整源名和所有 160 条显著记录仍可在配套表中追溯。

### 再压缩版 v8

作者进一步说明这张图是组合图中的子图，要求同时收紧宽度、高度和图例上方留白。保留 v7 作比较，新建 `plot_roadmap_manhattan_v8.R`，通过 v7 renderer 的尺寸参数复用相同的数据读取、标签选择和绘图图层，导出 6.2 × 3.2 英寸版本。图例行距与字号、顶部留白和横轴字号同步小幅压缩，没有改变科学阈值、点映射或直接标签选择规则。

v8 与 v7 的结果数量完全一致：6,336 项检验、160 条数据库内 BH-FDR 显著记录、88 个结局-组织支持组合、14 个直接标签。v8 PNG 为 3720 × 1920、600 dpi、白底；PDF 页面为 157.34 × 81.14 mm，Arial 字体嵌入；SVG 有 56 个可编辑文字对象、无内嵌位图。已查看缩小后的预览，横轴标签和图例未发生碰撞。v7 保留，不覆盖。

灰度扫描对若干组织系统色给出非阻断警告，因为部分颜色的灰度明度接近。当前图的类别主要依赖颜色与标注图例；本轮保留了作者已接受的跨图色相。该结果不是灰度可访问性认证，最终若要求黑白打印，应另做冗余编码或版式验证。

## 验证

- `python -B -m pytest -q .../daxuan-figure-router/tests`：124 passed，135 subtests passed。
- `scripts/verify.py`：13 份 JSON/合同通过；报告说明运行时/科学图件需单独验证。
- Luban `check-skill-repo.sh`：10 PASS、0 FAIL、3 WARN；警告是公开发布用 marketplace 文件、demo GIF 与 badge，本地技能升级不依赖这些资产。
- 路由干跑：中文紧凑子图请求优先命中 EasyPlot；英文现有 R 图请求优先命中 ggplot2-pub，其次 EasyPlot；长词前缀不再把 imagegen 当成命中项。
- EasyPlot 元数据检查：PNG/PDF/SVG 尺寸、背景、600 dpi PNG、PDF 嵌入字体和 SVG 可编辑文字均通过；SVG 编辑性检查通过。
- `figure_accessibility_qa.py` 有灰度差异警告及人工复核项；按上文记录，不作为阻断失败或认证通过。

## 外部参照

- [Nature Research Figure Guide](https://research-figure-guide.nature.com/)：检查最终版面尺寸、简洁性与文字可读性。
- [academic-figure-skill](https://github.com/TingxiYu/academic-figure-skill)：按科学问题定义图型与面板，并做实际图件检查。
- [sci-figure](https://github.com/xiao-yuling/sci-figure)：先锁定输出尺寸和格式，再渲染检查矢量产物。
- [scientific-figure-skills](https://github.com/enesgul23/scientific-figure-skills)：把标签碰撞、图例缺失和拥挤作为明确失败模式。
- [general figure guide](https://github.com/curatedhealth/sciagent-skills/blob/main/skills/scientific-writing/general-figure-guide/SKILL.md)：把画布尺寸、分辨率与版面拥挤作为交付检查项。

## 结果卡

```text
作品：Daxuan Figure Router + Luban 视觉改图规则
改图：Roadmap LDSC-SEG 紧凑子图 v8（v7 保留作比较）
效果：v7 面积较 v6 -10.7%；v8 再较 v7 -16.6%（较 v6 累计 -25.5%）；直接标签 38 → 14；全部 160 个显著记录保持
验证：路由测试 124 passed；v8 PNG/PDF/SVG 尺寸、字体和可编辑性检查通过
边界：未嵌入整篇论文页面；灰度扫描需人工评估
状态：本地技能与图件已更新；未提交或推送 GitHub
```
