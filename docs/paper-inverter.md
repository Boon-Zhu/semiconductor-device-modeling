# Heo 论文器件的电阻负载反相器

采用 Heo 等 600 mJ/cm² 样品的固定模型，电源取 1.2 V，电阻取 10 kΩ 和 47 kΩ。这三个电路参数是本例选定的仿真条件。源、体均接地，输入电位等于栅源电压，输出电位等于漏源电压。器件采用 EOT 1.17 nm、栅宽 20 µm、栅长 30 µm、衬底掺杂 $3\times10^{16}$ cm⁻³ 和零体偏阈值 +0.07 V。常数有效迁移率 165.87954 cm²/(V·s) 由图 3(b) 提取，求解时载入保留完整精度的文件。[固定器件参数](../data/heo2008/calibration/device.json) · [论文参数来源与迁移率提取](mobility.md)

## 传输特性

从 0 至 1.2 V 每隔 0.01 V 解一个工作点，每种负载各 121 点。在 $V_{in}\le0.07$ V 时，模型截止，两个输出都等于 1.2 V。提高输入电压会增加器件的下拉电流。当输入达到 1.2 V 时，10 kΩ 电路输出 0.284051 V，47 kΩ 电路输出 0.067349 V。[全部工作点与支路电流 CSV](../examples/paper-inverter/transfer.csv)

![两种负载的反相器传输特性](../examples/paper-inverter/transfer.png)

## 负载线交点

取 $V_{in}=0.57$ V，此时栅过驱动为 0.50 V。下图的黑线是该栅压下的总漏电流，虚线给出负载电流 $(1.2\,\mathrm V-V_{out})/R_L$。增大电阻使同一输出电压下的负载电流减小，交点向左移动。在 10 kΩ 交点处漏压超过 0.50 V，达到饱和，而 47 kΩ 对应的漏压在线性区内。CSV 以 A 保存总电流，绘图时乘 $10^6$ 转为 µA。[负载线和器件曲线 CSV](../examples/paper-inverter/load-lines.csv)

![栅压 0.57 V 时的器件输出特性、两条负载线和交点坐标](../examples/paper-inverter/load-lines.png)

| 负载 (kΩ) | 交点输出 (V) | 漏电流 (µA) | 负载电流 (µA) | 有符号残差 (A) | 工作区 |
|---:|---:|---:|---:|---:|---|
| 10 | 0.7920198284 | 40.79801716 | 40.79801716 | $+6.78\times10^{-21}$ | 饱和 |
| 47 | 0.1614745140 | 22.09628694 | 22.09628694 | 0 | 线性 |

传输图使用逐点求解结果。负载线图的圆点取自同一批工作点，曲线的电压采样另外包含这两个精确交点。按负载筛选负载线 CSV 中 `operating_point=1` 的行，输出电压、漏电流和负载电流均与传输 CSV 中输入 0.57 V 的对应行一致。上表和图中标注经过四舍五入。

## 逐点验证与复算

对每一行检查 $0\le V_{out}\le V_{DD}$，并按有符号残差 $I_L-I_D$ 检查 $|I_L-I_D|\le10^{-12}$ A。两条曲线的输出电压范围分别为 [0.284051, 1.2] V 和 [0.067349, 1.2] V。10 kΩ 和 47 kΩ 的最大绝对残差分别为 $1.3553\times10^{-20}$ A 和 $3.3881\times10^{-21}$ A，242 点全部通过。这些残差衡量固定模型下的节点电流平衡。论文实验数据和模型预测误差另见论文对照报告。

从仓库根目录运行以下命令可重绘两张图并生成 CSV。第二、三条命令分别复算 47 kΩ 的交点和对应的四端漏电流。

```sh
python3 -m mosdc.paper_inverter --output-dir /tmp/heo-inverter
python3 -m mosdc inverter --params data/heo2008/calibration/device.json --vin 0.57 --vdd 1.2 --load-ohm 47000
python3 -m mosdc device --params data/heo2008/calibration/device.json --vg 0.57 --vd 0.16147451404645938 --vs 0 --vb 0
python3 -m unittest tests.test_paper_inverter -v
```
