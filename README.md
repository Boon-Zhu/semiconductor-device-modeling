# 高 k 栅叠层长沟道 Si NMOS 直流模型

输入器件参数和四端电压，计算漏电流、阈值和工作区。电阻负载反相器用同一个四端模型求解输出电压。示例和命令从仓库根目录运行。

## 运行

单管工作点可以直接用 Python 运行。复现图形和全套验收时，在 Python 3.12 环境安装绘图依赖。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m mosdc device --params examples/device.json --vg 1 --vd 0.25 --vs 0 --vb -0.5
python -m unittest discover -v
```

这组示例在反向体偏 0.5 V 下给出阈值约 0.51671 V、漏电流约 15.862 µA，处于线性区。四端输入为相对同一参考点的电压（V），程序支持 $V_{DS}\ge0$、$V_{SB}\ge0$ 和负栅压。单管输出总电流用 A，论文图 3 的纵轴用 A/µm。

## 器件模型与验收

| 要复查的内容 | 说明与产物 |
| --- | --- |
| 渐变沟道近似、平方律推导、体效应和参数单位 | [器件方程与解析特例](docs/device.md) |
| HfO₂/SiO₂ 栅叠层、结构示意和等 EOT 自检 | [栅叠层工作点](docs/gate-stack.md) |
| 单管输出特性与转移特性 | [扫描命令、曲线、CSV 与单点复算](docs/sweeps.md) |
| 论文图 3 的原始出处、数字化、读图误差及样品参数 | [Heo 等的参考曲线](data/heo2008/README.md) |
