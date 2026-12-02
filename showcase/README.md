# Showcase: 四个候选图与一个可恢复选择

![四个候选图](contact-sheet.png)

上图是一次本机已审阅安装的活体验证：同一份五行模拟已接受结果，调用现有 `make-sci-data-figures` forest 入口与 `sci-color-palettes` 取色，生成两个表达形式（区间、参考线连接）和两种样式（冷色圆点、暖色方点与行引导）。画布、数值、区间、行序、参考线和坐标范围固定。它证明比较器、证据和选择链路真实可用，不代表所有绘图后端都能接受同一接口。

- gallery 与结果清单由下方脚本生成到调用者指定的输出目录，不链接作者的本机文件。
- [运行脚本](../examples/comparison/render_demo.py)
- [模拟输入](../examples/comparison/accepted-results.csv)

这份历史截图使用本机 reviewed local source；脚本会检查 pinned receipt，按公开来源复现前需完成依赖文件安装。选择 `intervals-glacier` 已实际写入 append-only history，其他三个候选仍保留，选择状态是待精修。新版的文件安装与运行环境验证分别记录，见[配置说明](../references/portable-setup.md)。
