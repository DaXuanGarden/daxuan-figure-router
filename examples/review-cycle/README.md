# 评审、修改和复核的可复现例子

下列默认输入是明确标注的合成结果，四行估计和区间不是研究结果。依赖 matplotlib、numpy；工具本体只有标准库。

```bash
python examples/review-cycle/render_demo.py --outdir local-reports/review-demo
python scripts/review_cycle.py init --run local-reports/review-demo/comparison --id A \
  --outdir local-reports/review-demo/review --role scientific --role layout --role export
```

先打开实际 PNG/PDF/SVG，按 [评审协议](../../references/review-and-refinement.md) 添加 review 与 decision packet。生成器只执行数值/artist 核对，**不会伪造视觉 pass 或作者选择**。

同数据生成候选 A 的修改版：

```bash
python examples/review-cycle/render_demo.py \
  --refine-run local-reports/review-demo/comparison --outdir local-reports/review-demo-refined
python scripts/review_cycle.py revise --run local-reports/review-demo/review \
  --packet local-reports/review-demo-refined/revision-receipt.json
# 实际重审新图、记录当前各职责的 packet 后：
python scripts/review_cycle.py check --run local-reports/review-demo/review --for-delivery
python scripts/review_cycle.py report --run local-reports/review-demo/review
```

`--input accepted.tsv --kind forest` 接收具有 cohort、method、estimate、lower、upper 的已接受结果；`--kind evidence` 接收 gene、tissue_label、twas_flag、smr_flag，TRUE/FALSE 标志由上游提供。保留所有输入行，不重新拟合、调整 P/FDR 或筛选基因。

真实项目回放通过 CLI 输入路径，放在被 Git 忽略的 local-reports；公开示例不携带私人数据、路径或作者偏好。生成器是协议演练用的直接 Matplotlib 适配器，不是路由器新增的通用绘图后端。
