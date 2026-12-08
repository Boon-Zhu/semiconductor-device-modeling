# 四端长沟道体硅 NMOS

在仓库根目录运行以下命令。四端电位均以同一参考地为零，单位 V。

```sh
python3 -m mosdc device --params examples/device.json --vg 3 --vd 2.25 --vs 2 --vb 1.5
```

该点的 $V_{GS}=1$ V、$V_{DS}=0.25$ V、$V_{SB}=0.5$ V。输出字段 `id_a` 给出由漏流向源的总电流 $1.58618576\times10^{-5}$ A，`vth_v` 给出阈值 0.5167094843 V，`region` 为 `linear`。模型要求 $V_{DS}=V_D-V_S\ge0$、$V_{SB}=V_S-V_B\ge0$，允许负栅源电压。

## 输入与材料常数

示例参数均为解析自检选定的建模假设。JSON 使用数值和下列单位。

| 字段 | 示例 | 含义及单位 |
|---|---:|---|
| `eot_nm` | 3.9 | 等效 SiO₂ 厚度，nm |
| `mu_cm2_v_s` | 100 | 常数有效电子迁移率，cm²/(V·s) |
| `width_um` | 20 | 沟道宽度，μm |
| `length_um` | 10 | 沟道长度，μm |
| `na_cm3` | 1.0 × 10¹⁶ | p 型衬底受主浓度，cm⁻³，要求高于所取本征浓度 |
| `vth0_v` | 0.5 | 零体偏阈值，V |

取均匀掺杂、完全电离和 300 K。硅的本征载流子浓度取 $n_i=1.0\times10^{10}$ cm⁻³，相对介电常数取 11.7。[Ioffe Institute 硅能带与载流子浓度](https://www.ioffe.ru/SVA/NSM/Semicond/Si/bandstr.html) · [硅材料参数](https://www.ioffe.ru/SVA/NSM/Semicond/Si/basic.html)

等效氧化物取 $k_{\mathrm{SiO_2}}=3.9$，$C_{\rm ox}=\varepsilon_0 k_{\mathrm{SiO_2}}/\mathrm{EOT}$（F/m²），分母厚度换算成 m。取 $\varepsilon_0=8.8541878188\times10^{-12}$ F/m、$q=1.602176634\times10^{-19}$ C、$k_B=1.380649\times10^{-23}$ J/K。[NIST 真空介电常数](https://physics.nist.gov/cgi-bin/cuu/Value?ep0)

## 从反型层电荷到漏电流

费米势幅值与体效应系数分别为

$$
\phi_F=\frac{k_BT}{q}\ln\frac{N_A}{n_i},\qquad
\gamma=\frac{\sqrt{2q\varepsilon_{\rm Si}N_A}}{C_{\rm ox}}.
$$

对数中两个浓度使用相同单位。根号内取 $N_A$ 的 m⁻³ 数值，得到 $\gamma$ 的单位 V½。反向体偏升高时耗尽电荷增加，阈值为

$$
V_{\rm th}=V_{\rm th0}+\gamma\left(\sqrt{2\phi_F+V_{SB}}-\sqrt{2\phi_F}\right).
$$

取沟道坐标 $x$ 自源指向漏，局部沟道电位 $V(x)$ 相对源极。渐变沟道近似下，强反型层面电荷 $Q_i(x)=-C_{\rm ox}(V_{\rm ov}-V(x))$，其中 $V_{\rm ov}=V_{GS}-V_{\rm th}$；本模型在沟道上使用同一源端阈值。漏电流大小服从漂移关系 $I_D=W\mu_{\rm eff}[-Q_i(x)]\,dV/dx$。稳态电流沿沟道守恒，从 0 积分到有效沟道末端电位 $u$ 得

$$
I_D=\frac{W}{L}\mu_{\rm eff} C_{\rm ox}\int_0^u(V_{\rm ov}-V)\,dV
   =\beta\left(V_{\rm ov}u-\frac{u^2}{2}\right).
$$

$\mu_{\rm eff}$ 采用 m²/(V·s)，$\beta$ 单位 A/V²。对于 $V_{\rm ov}\le0$，`cutoff` 给出 0 A。正过驱动下，当 $V_{DS}<V_{\rm ov}$，`linear` 取 $u=V_{DS}$。达到夹断时，`saturation` 取 $u=V_{\rm ov}$，电流为 $\beta V_{\rm ov}^2/2$。该近似忽略亚阈值扩散、迁移率随场变化及沟道长度调制。[MIT 6.012 MOSFET 大信号模型](https://ocw.mit.edu/courses/6-012-microelectronic-devices-and-circuits-fall-2009/33eea31f564b67fc47cd9c2796500669_MIT6_012F09_lec11.pdf)

## 复查示例工作点

数值上以源端局部过驱动 $V_G-V_S-V_{th}$ 判定截止，以漏端局部过驱动 $V_G-V_D-V_{th}$ 判定夹断。若局部过驱动的绝对值小于三个参与量各自半个浮点间距之和，按边界值零处理。这样四端同时平移引起的末位舍入仍给出相同的边界工作区。

运行 `python3 -m unittest tests.test_device -v`。示例 $\beta=1.77083756376\times10^{-4}$ A/V²。零体偏取 $V_{GS}=1$ V，漏压从 0、0.25、0.5 到 2 V 时，总电流依次为 0、16.60160215、22.13546955、22.13546955 μA。夹断边界左侧距边界 1 μV 处与饱和电流在 10⁻¹² A 内相符。

在 $V_{DS}=0.25$ V、$V_{SB}=0$ V 时，阈值两侧各取 1 μV。阈值处及以下为 0 A，阈值上侧电流约为 $8.85\times10^{-17}$ A。测试使用 10⁻¹² A 绝对电流容差及 10⁻¹² V 阈值容差；对于理论零电流直接检查等于零。反向体偏 0.5 V 时阈值增量为 0.016709484341 V。栅、漏、源、体同时抬升 2 V 后，以上容差同样适用。

从 HfO₂ 与界面层的实际厚度求工作点时，使用 `gate_stack` 指定两层参数。结构图及三组等 EOT 的命令行对照见[栅叠层工作点](gate-stack.md)。
