# daxuan-figure-router 0.5.0 发布打磨报告

## 1. 验料

目标是把现有科研绘图能力交给正确的执行者，保留已经验收的数值、代码语言和作者选择，并让新服务器能补齐可公开安装的依赖。真实问题成立；差异来自结果保护、多方案与评审复核合同、准确入口导航和可核验的初始化。维持一个路由器，无需另起 Skill 套件。

## 2. 同行与定位

沿用已经核实的八项同行调研，本轮围绕用户明确提出的覆盖与可移植安装继续开发。

| 同行 | 借鉴 | 不直接迁移的部分 |
|---|---|---|
| [OpenAI visualization-strategy-and-critique](https://github.com/openai/plugins/blob/981b02c0c44058b595f3b4180002c3ae3c806d40/plugins/build-web-data-visualization/skills/visualization-strategy-and-critique/SKILL.md) | 按问题分配主绘图与审阅职责 | 网页布局审批不强加给普通论文图 |
| [MatPlotAgent](https://github.com/thunlp/MatPlotAgent/blob/main/workflow.py) | 实际渲染后再读图 | 模型与路径不能直接作为本机入口 |
| [LIDA](https://github.com/microsoft/lida/blob/main/lida/components/viz/vizevaluator.py) | 结构化反馈与理由 | 代码评估不替代成图审阅 |
| [Anthropic skill-creator](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/skill-creator/eval-viewer/generate_review.py) | 产物、反馈与版本对照 | 主观评分不当成期刊认证 |
| [K-Dense scientific-visualization](https://github.com/K-Dense-AI/scientific-agent-skills/tree/5f2bc0341354fd5590aef76a533ada1e1e5b4e62/skills/scientific-visualization) | 具体后端、字体、导出分别核验 | 公开身份与本机定制版本保持区别 |
| [FigMirror](https://github.com/VILA-Lab/FigMirror/tree/11631cc31a3ff9f39e0db661c8e08eb480489803) | Drawer/Reviewer 分工和真实图件复查 | 包外角色配置与未核实的完整包许可不能忽略 |
| [Vivid](https://github.com/yjz211/vivid-illustration-skill/tree/b9d5c1e4f798cbacf77d62b1f48d9e50c8512ab8) | 数据、架构及协调通道分开导航 | 嵌套通道需保留父包与许可 |

定位：按真实任务协调现有科研绘图技能，同时保护研究结果，并提供可追溯的比较、修改和新环境初始化。

## 3. 差距与方向

用户此前已选择 B：实施分工评审、建议采纳、修改后复核；又明确要求覆盖本机技能并改进新服务器安装。本轮继续已确认方向，不重新要求选择。小改图沿短路，多方案和评审按任务进入；自动执行多家风格主控、另建套件和自动模型收费不在范围内。

P0 已处理：pip 目的地可能受环境变量影响；环境状态在重复运行时丢失；venv 创建失败漏报告；公开文档本机路径。
P1 已处理：离线 wheel、有界预算、绘图候选复读队列、新环境实际渲染证明。
仍需独立核对：受限包与宿主服务、部分必需资源、R/Mac/Windows 的现场运行。市场徽章和视频留待后续。

## 4. 实施与验证

- 82 张来源审阅能力卡：34 主执行、21 辅助、25 参考、2 维护。检索仍扫描全部安装元数据，新版本先复读。
- 22 项固定公开来源实际在隔离目录安装齐全；重复运行 0 请求且文件哈希不变。不同公开版本进入准确路径的复读队列。
- 运行环境显式准备，保留已有定制版；pip 清理目的地覆盖和配置，缓存放独立状态目录。
- 可调包管理器预算为 30–3600 秒；离线 wheel 模式关闭包索引，仅接受二进制 wheel。
- 状态查询复核受控解释器和回执，后续只装文件不抹掉已有环境。创建失败转为结构化 blocked。
- 完整本地标准库验证 **243/243**；新增 13 项回归覆盖独立审查发现的问题。
- 全新 Linux/Python 3.10 venv 实际准备约 **124 秒**，随后生成三个合成候选和 PNG/SVG/PDF；数值和区间逐项核对，gallery complete=true。
- 重复准备返回 already_satisfied；只读 status 返回 available。该结果只验证本环境基础 Matplotlib 路线，不能代替全部 Skill 的实际执行与科学读图。
- 独立公开审查未检出作者私人绝对路径与所查凭据模式；归档链接已修正。固定 CI Action 来源已联网核实。

渲染代码、预览与可重建的合成输入见[实际验证说明](../showcase/runtime-smoke.md)和[机器记录](../showcase/runtime-smoke.json)。CI 增加 Python 3.13 的真实候选渲染与集合校验，标准库测试覆盖 Python 3.10/3.13；具体云端状态以对应提交的 Actions 为准。

## 5. 独立审查闭环

| 发现 | 修复 | 验证 |
|---|---|---|
| PIP_TARGET/PREFIX 可绕过 venv 目的地 | 清理 PIP/PYTHON 覆盖、禁用 pip 配置，使用 -I | 环境污染反例与真实新 venv |
| status 把已准备环境显示为 not_prepared | 读取受控回执并重新探测；保留未重装环境 | Python/R 回执、重复文件安装、坏回执与包变更反例 |
| ensurepip 错误未转为可报告失败 | 捕获环境创建错误，保留 Skill 文件阶段结果 | 模拟失败后 blocked 报告仍存在 |
| 复读队列包含大量非绘图 Skill | 按图形候选与版本特定范围决策过滤 | 非绘图与明确排除条目反例 |
| 作者目录与归档链接不可移植 | 相对链接、可重建的公开合成示例 | 独立扫描与逐项链接修正 |

## 6. 九维审查

分数为有证据约束的人工预估，未做新一轮盲测 prompt 基准；不与其他范围的旧分数作直接提升比较。

| 维度 | 权重 | 人工预估 | 依据与限制 |
|---|---:|---:|---|
| 触发与输入 | 7 | 6 | 图形、修改与初始化明确，入口仍较长 |
| 工作流 | 12 | 10 | 单图短路、多方案、复核与配置分开 |
| 失败模式 | 12 | 11 | 源变更、坏包、缺包、创建失败均有反例 |
| 检查点 | 6 | 6 | 区分发现、安装、环境、运行与读图 |
| 可执行性 | 17 | 16 | 实际公开文件安装及全新 venv 出图 |
| 资源整合 | 4 | 3 | 全部已发现候选有卡或范围说明；仍有资源缺项 |
| 架构 | 12 | 11 | 单入口、可移植路径、旧接口兼容 |
| 实测 | 23 | 20 | 243 测试与实际渲染；未逐一验证全部第三方后端 |
| 反例 | 7 | 7 | 数值保护、同名变体、安装隔离与复核边界 |
| 合计 | 100 | 90 | 人工预估，不是审美或期刊认证 |

## 7. 成品改写与后续

已直接实施于 SKILL、README、bootstrap、能力/来源锁表与测试；不需要再手动替换文本。

> 用户要求安装并配置时，连续完成固定来源补缺、明确的独立环境准备、状态复核与来源复读；已有定制版原样保留。文件存在、环境可用和实际图件审阅分别报告。

本轮发布只更新 GitHub 仓库主干，不创建新的 Skill 套件，不代用户运行科学分析，不发布新的收费服务或自动提交统计结果。下一轮从特定后端的真实使用失败、资源缺口和跨平台运行进入。

## 8. 验证结果卡

**daxuan-figure-router 0.5.0** · 82 项来源核验能力 · 22 项可安装公开来源 · 243 项本地测试通过 · 全新 Python 环境实际生成三种候选 · 保留原结果及版本边界。

这是本轮发布记录，不是全部后端兼容或科研结论认证。

![本轮验证结果卡](../showcase/release-card.svg)
