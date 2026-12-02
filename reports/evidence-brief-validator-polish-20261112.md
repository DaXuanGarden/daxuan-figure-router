# Skill 打磨报告：可执行证据图 brief 门

日期：2026-11-12
对象：`~/.codex/skills/daxuan-figure-router`
本轮范围：只新增文章级 evidence brief 校验器、合成示例和回归测试；不改统计结果、颜色、A1 绘图脚本或已有 FigureBrief schema。

## 改动

新增：

- `scripts/evidence_brief.py`
- `tests/test_evidence_brief.py`
- `examples/evidence-plate/evidence-brief.json`
- `examples/evidence-plate/README.md`

补充：`SKILL.md` 和 `README.md` 增加校验入口，`CHANGELOG.md` 增加变更记录。

校验器强制检查：

1. 主问题、单位和分母是否明确；
2. 是否只有一个 hero panel；
3. 面板切换 `gene×trait-pair`、`gene×tissue` 等单位时是否显式声明；
4. 方法重叠时是否禁止无说明的堆积；
5. 参考图片是否标记为 `style-only`；
6. 是否保持 `analysis_effect: none`。

它不会读取数据、计算 P/FDR、改变阈值或执行绘图脚本。

## 验证门

- 合成 brief：PASS。
- 新增证据 brief 测试：5 个 PASS。
- Router 全量测试：`134 passed，135 subtests passed`。
- 旧版 FigureBrief、comparison、membership、skill bundle 测试保持通过。
- Luban 出生清单：0 FAIL；已有 3 个 WARN 保持不变。

## 与文章图版的关系

该门把 Wang 等 Nature Communications 2026 文章 Fig. 5–6 的组织原则变成输入检查：
总体分布、重点效应、共定位/区域机制和可行动结果应承担不同问题，不能用不同单位的
组织结果去填充主矩阵。参考全文：
<https://pmc.ncbi.nlm.nih.gov/articles/PMC13443626/>。

## 下一轮

- 将 `evidence_brief.py` 接入 `comparison.py plan`，在生成候选图前自动拒绝不完整合同；
- 增加物理尺寸令牌，检查列距、行距、标签边界和面板间隙；
- 为“英雄矩阵 + 轻量摘要 + 独立机制图”增加一个合成离线 gallery。
