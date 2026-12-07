# 从栅叠层计算单管工作点

![四端体硅 NMOS 结构示意](figures/gate-stack.svg)

剖面按层次示意。导通时，栅场在界面介质层（IL）下方的硅表面形成电子反型沟道，连接 n⁺ 源区与漏区。图中各层厚度未按比例绘制。

## 输入厚度和相对介电常数

器件 JSON 可以直接指定 `eot_nm`（nm），也可以用 `gate_stack` 对象给出以下四个正数。示例 A、B 的层厚及材料参数均为检验理想平板电容串联关系而选取的建模假设。

| `gate_stack` 字段 | 物理量 | 单位 | 叠层 A | 叠层 B |
|---|---|---|---:|---:|
| `t_hfo2_nm` | HfO₂ 层厚度 | nm | 10 | 15 |
| `k_hfo2` | HfO₂ 相对介电常数 | 无量纲 | 20 | 25 |
| `t_il_nm` | 界面层厚度 | nm | 1.95 | 1.60 |
| `k_il` | 界面层相对介电常数 | 无量纲 | 3.9 | 4.0 |

两层上的电位降相加。令串联电容等于同面积 SiO₂ 电容，取参考介电常数 $k_{\mathrm{SiO_2}}=3.9$，可得

$$
\mathrm{EOT}=k_{\mathrm{SiO_2}}\left(\frac{t_{\mathrm{HfO_2}}}{k_{\mathrm{HfO_2}}}
                          +\frac{t_{\mathrm{IL}}}{k_{\mathrm{IL}}}\right),\qquad
C_{\mathrm{ox}}=\frac{\varepsilon_0 k_{\mathrm{SiO_2}}}{\mathrm{EOT}}.
$$

用 nm 代入第一式得到 nm，将 EOT 换算为 m 后代入第二式得到 F/m²。叠层 A 总厚 11.95 nm，B 总厚 16.60 nm，二者的 $\sum_i t_i/k_i$ 都是 1.00 nm。两组叠层和直接给定的 EOT 均进入同一电容、体效应及漏电流计算。[四端器件方程与材料常数](device.md)

## 命令行复算

```sh
for params in examples/device.json examples/stack-a.json examples/stack-b.json; do
    python3 -m mosdc device --params "$params" --vg 1 --vd 0.25 --vs 0 --vb -0.5
done
```

三组均取 $V_{GS}=1$ V、$V_{DS}=0.25$ V、$V_{SB}=0.5$ V，固定 $W/L=20/10$、$\mu_{\rm eff}=100$ cm²/(V·s)、$N_A=10^{16}$ cm⁻³ 及 $V_{\rm th0}=0.5$ V。求得 $V_{\rm th}=0.516709484341$ V，器件在线性区。

| 输入 | EOT（nm） | $C_{\rm ox}$（F/m²） | $\gamma$（V½） | 总 $I_D$（A） |
|---|---:|---:|---:|---:|
| 直接 EOT | 3.9 | 0.0088541878188 | 0.06507119171482 | 1.58618575967 × 10⁻⁵ |
| 叠层 A | 3.9 | 0.0088541878188 | 0.06507119171482 | 1.58618575967 × 10⁻⁵ |
| 叠层 B | 3.9 | 0.0088541878188 | 0.06507119171482 | 1.58618575967 × 10⁻⁵ |

`python3 -m unittest tests.test_stack -v` 使用绝对容差 10⁻¹² nm、10⁻¹² F/m²、10⁻¹² V½ 和 10⁻¹² A 分别核对四列。等 EOT 结果适用于相同几何、掺杂、迁移率与零体偏阈值的理想模型。实际界面态、固定电荷和散射可以改变阈值及迁移率。
