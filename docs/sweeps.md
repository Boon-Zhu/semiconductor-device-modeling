# 单管输出特性与转移特性

在仓库根目录运行命令，需要 Matplotlib。以下两组曲线使用同一份[示例器件参数](../examples/device.json)，源极电位为 2 V，体极为 1.5 V，因此反向体偏 $V_{SB}=0.5$ V。替换 `--params` 可扫描自己的器件。

## 输出特性

每条曲线固定栅源电压 $V_{GS}$，将漏源电压 $V_{DS}$ 从 0 扫至 1.5 V。61 个等距点包括两端。随着漏压升高，电流先上升，在 $V_{DS}=V_{GS}-V_{th}$ 处达到平方律模型的饱和电流。

```sh
python3 -m mosdc sweep output --params examples/device.json --vgs 0.75 1 1.25 1.5 \
  --vs 2 --vb 1.5 --start 0 --stop 1.5 --points 61 --out-dir examples/sweeps
```

![四组固定栅源电压下的输出特性](../examples/sweeps/output.png)

[输出特性 CSV](../examples/sweeps/output.csv) · [器件与扫描参数](../examples/sweeps/output.json)

## 转移特性

每条曲线固定漏源电压 $V_{DS}$，将 $V_{GS}$ 从 −0.5 扫至 1.5 V。本例阈值为 0.516709 V，阈值以下的电流按模型取零。高于阈值后，0.1 V 漏偏压的曲线在过驱动超过 0.1 V 时进入线性区，1 V 漏偏压的曲线在所示范围内保持饱和。

```sh
python3 -m mosdc sweep transfer --params examples/device.json --vds 0.1 1 \
  --vs 2 --vb 1.5 --start -0.5 --stop 1.5 --points 81 --out-dir examples/sweeps
```

![两组固定漏源电压下的转移特性](../examples/sweeps/transfer.png)

[转移特性 CSV](../examples/sweeps/transfer.csv) · [器件与扫描参数](../examples/sweeps/transfer.json)

## 从 CSV 复查单点

每行给出源参考的栅压与漏压、四个对地端电位、总漏电流（A）、阈值（V）与工作区。取下列两行，用行内四端电位独立运行单点命令，按绝对电流容差 $10^{-12}$ A 复查。

| CSV | $V_{GS}$ (V) | $V_{DS}$ (V) | CSV 总漏电流 (A) | 单点与 CSV 的绝对差 (A) |
|---|---:|---:|---:|---:|
| output.csv | 1 | 0.25 | 1.5861857596696446 × 10⁻⁵ | 0 |
| transfer.csv | 1.25 | 0.1 | 1.2099965120898588 × 10⁻⁵ | 0 |

```sh
python3 -m mosdc device --params examples/device.json --vg 3 --vd 2.25 --vs 2 --vb 1.5
python3 -m mosdc device --params examples/device.json --vg 3.25 --vd 2.1 --vs 2 --vb 1.5
```
