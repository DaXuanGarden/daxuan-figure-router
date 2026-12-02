# 多方法计数与角色示例

明确标注的合成调用，不是研究结果。两组各四个对象；方法之间允许重叠。

```bash
python scripts/summarise_memberships.py --input examples/method-evidence/accepted.tsv --unit gene --group pair --methods MAGMA TWAS SMR --output examples/method-evidence/counts.json
python examples/method-evidence/render.py
```

预览由输出计数生成，展示方法计数与互斥等级堆积的区别。0 支持单独记账，不混入显著并集。
同一对象跨组再次出现时，全局 unique 只计一次；不会把组内计数相加当 unique。
