# 独立环境的实际绘图验证

2026-12-02，在 Linux/Python 3.10 的全新 venv 中运行本版初始化流程，成功安装
NumPy 2.2.6、Matplotlib 3.10.9 及其二进制依赖。首次准备约 124 秒；
重复准备返回 `already_satisfied`，随后只读 `status` 返回 `available`。
这是本次机器的实际记录，其他平台的依赖可用性需分别验证。

![Synthetic estimates rendered in the new venv](runtime-smoke.png)

四行输入均为合成数据，默认脚本内可重建。生成器输出三个不同排列的候选及
PNG/SVG/PDF，每个候选的 artist 核对原始估计和区间，并组装离线 gallery。
本机实际集合 `complete=true`，未改变原始数值。QA 仍保留 `unreviewed`；
文件和绘图值检查不代替科学审阅、原生矢量审阅或作者偏好确认。

```bash
ROUTER_SKILL="${CODEX_HOME:-$HOME/.codex}/skills/daxuan-figure-router"
python "$ROUTER_SKILL/scripts/bootstrap.py" install --profile default \
  --prepare-python python_core --runtime-timeout 900
# 从 setup-report.json 读取 runtime.python.executable，作为下方的解释器：
<runtime-python> "$ROUTER_SKILL/examples/review-cycle/render_demo.py" \
  --outdir ./figure-demo
python "$ROUTER_SKILL/scripts/comparison.py" check --run ./figure-demo/comparison
```

`--profile default` 不下载第三方 Skill，适合只验证基础绘图环境。
完整依赖文件安装可去掉该参数。生成器与配置说明分别见
[示例代码](../examples/review-cycle/render_demo.py)和[服务器配置](../references/portable-setup.md)。

CI 在 Python 3.10/3.13 上运行完整标准库测试，另在 Python 3.13 上实际生成并检查这些候选。
具体状态以当前提交的 Actions 结果为准。验证元数据见 [runtime-smoke.json](runtime-smoke.json)。
