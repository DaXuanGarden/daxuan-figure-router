# 新服务器安装与适配

路由器扫描用户技能、Agent 技能、当前项目和插件缓存。完整索引保留所有来源；
82 张已审阅能力卡用于按职责、语言和任务过滤。通用图、GWAS、单细胞、Vivid、
FigMirror、架构与机制、地图/交通及展示辅助分别登记，不要求把所有技能当成主绘图者。

## 一次初始化

以下命令适用于包含 `scripts/bootstrap.py` 的版本。仓库 clone 或 `npx skills add`
只安装路由器，不会自动执行本命令；Codex 接到“安装并配置绘图环境”的请求后可连续完成。

```bash
ROUTER_SKILL="${CODEX_HOME:-$HOME/.codex}/skills/daxuan-figure-router"
python "$ROUTER_SKILL/scripts/bootstrap.py" plan
python "$ROUTER_SKILL/scripts/bootstrap.py" install --prepare-python python_core
python "$ROUTER_SKILL/scripts/bootstrap.py" status
python "$ROUTER_SKILL/scripts/skill_inventory.py"
```

初始化默认选择 `core_figures`：先安装有核实公开来源的核心项，再报告其余核心缺项。
八项清单见[核心绘图能力](core-figure-stack.md)。缺少需授权的个人副本时，安装会返回非零，
并保留已经成功安装的公开项；这表示核心集合尚未完整，不等于全部安装失败。
`--summary` 显示简短状态，默认 JSON 和 `setup-report.json` 保留完整证据。
仅想装公开核心项可显式选 `--profile core_public`；需要扩展时用
`--profile all_public`（当前 22 个公开来源，核心公开项优先）。每项固定 commit、SKILL SHA-256、
许可证路径，安装器核对下载内容并保存 receipt。优先读取固定版本的 Git 树与所选目录；
API 不可用时尝试有界 ZIP，不为一个子目录强行下载无限大的综合仓库。
下载失败、体积超限、身份不符、依赖缺失或安装目标冲突都保留具体原因。

已有同名身份始终跳过，定制文件和源码不会被公开同名版本覆盖。仅补齐一个来源：

```bash
python "$ROUTER_SKILL/scripts/bootstrap.py" install --skill daxuan-r-writing
```

`--profile python_starter`/`r_starter` 选择较小集合；`--profile current_complete`
列出全部已审阅本地身份，未核实和宿主专用项会明确阻塞，不宣称全部安装成功。
无 `--prepare-*` 时只安装 Skill 文件。底层 `skill_bundle.py` 的空默认集合保持兼容。

## 环境与路径

Python 可选 `python_core`（NumPy/Matplotlib）或 `python_scientific`（再加 pandas、
SciPy、seaborn、Pillow、PyMuPDF）。只使用二进制 wheel，写入独立 venv，记录实际版本。
R 可选 `--prepare-r r_ggplot`，需机器已有 Rscript，缺少的 CRAN 包写入独立用户库。
R 的源包安装可能仍需系统编译工具，失败会报告。不会安装系统软件或改全局包库。
Python 安装清理宿主 pip 的目标目录和配置覆盖，并使用独立缓存；不会继承 `PIP_TARGET`
或 `PIP_PREFIX`。已准备的环境保留回执，`status` 重新检查，后续只装文件也不丢失记录。

慢网络可以延长单条包安装命令的预算；默认 Python 240 秒、R 600 秒，覆盖范围为
30–3600 秒。它与 pip 单次网络读取的 15 秒超时不同：

```bash
python "$ROUTER_SKILL/scripts/bootstrap.py" install \
  --prepare-python python_core --runtime-timeout 900
```

没有外网的计算节点可从可信机器准备与目标 Python/操作系统相容的二进制 wheel 集合，
然后显式指定目录。此模式关闭包索引，缺少依赖会失败，不自动回退联网：

```bash
python "$ROUTER_SKILL/scripts/bootstrap.py" install --profile default \
  --prepare-python python_core --wheelhouse /srv/wheels
```

这里 `--profile default` 表示只准备运行环境，不下载 Skill 文件；若 Skill 已安装，
也可保留 `all_public`。wheel 需包含全部传递依赖，且遵循各包许可证。

默认状态目录为 Skill 目标根的同级 `figure-router`。`setup-report.json` 记录：

- 已有、已安装及失败的 Skill，来源版本、许可证和缺项原因，以及八项优先集合的真实安装覆盖；
- 实际解释器、包版本、R 库路径与所选环境配置；
- 字体工具、R、导出软件和 SUMO 是否在 PATH；生成服务需在当前宿主另行验证；
- 迁移后的能力命中、来源待审阅与缺失的必需资源。

绘图使用报告中的 Python executable，或向 R 设置报告中的 `R_LIBS_USER`。
同配置且包版本未变时，重复初始化跳过 Python 包安装；R 只安装仍缺失的包。
包约束在 `runtime-profiles.json`，它不是跨所有平台统一的二进制锁文件。
专用绘图包、期刊字体和服务应根据当前入口继续补齐，常规环境不能证明每个模板已跑通。

可显式指定目标根及状态目录：

```bash
python "$ROUTER_SKILL/scripts/bootstrap.py" install \
  --target /srv/codex/skills --scan-root /srv/codex/skills \
  --state-dir /srv/codex/figure-runtime --prepare-python python_core
```

迁移匹配需要已登记的根相对路径和准确 SKILL hash。路径改变可以适配；
内容改变仍需复读，不按名称或任意文件副本继承已审阅能力。

## 不能统一搬走的内容

| 内容 | 当前处理 |
|---|---|
| 有固定版本、明确许可证的公开来源 | 自动补齐缺项，保留许可证和校验记录 |
| 本机定制版、未核实来源或授权分发内容 | 保留已有内容；缺项列出具体原因，不下载一个相似名字来替代 |
| Vivid 嵌套通道 | 保留整个父包及其许可；不能把通道独立复制为完整安装 |
| FigMirror | 需额外 Agent 角色配置与宿主支持；未核实完整包许可证前不自动公开分发 |
| 官方插件与图像生成服务 | 通过支持的宿主安装和检查，普通文件复制不能提供服务 |
| Cell 部分远程客户端 | 核对操作系统、宿主、兄弟依赖和服务；初始化不提交收费请求 |

不迁移密钥、登录态和活动作业。所有第三方安装钩子均不执行。
Skill 已找到、文件安装完成、依赖可见、入口已运行和成图已审阅是不同的状态。

## 持续覆盖

`skill_inventory.py` 报告已核验来源、已解释的范围外条目与未知/变更项。
范围外仅表示写作、计划、仿真等元数据未构成独立绘图入口，不证明这些流程没有任何图。
未知项仍可用 `skill_index.py show/review` 找到。按原文核实入口和资源后更新能力卡，
无需为增加覆盖而加载全部技能或改写用户的科学分析。
