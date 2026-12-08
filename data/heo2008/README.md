# Heo 等（2008）图 3 数字化参考数据

Heo 等研究 Ti/HfO₂/SiO₂ 体硅 nMOSFET。这里重建激光退火能量密度为 600 mJ/cm² 的样品。两张表的电流均为正向漏电流除以栅宽，单位 A/µm。需要总电流（A）时，将该列乘以 20 µm。[论文，DOI 10.1149/1.2960370](https://doi.org/10.1149/1.2960370) · [作者单位保存的 PDF，图 3 位于第 3 页 H278](https://swb.skku.edu/_res/pnpl/etc/2008-16.pdf#page=3)

| 公开文件 | 曲线与用途 |
| --- | --- |
| [fig3a.csv](fig3a.csv) | 输出特性。每个栅过驱动有 13 个漏压位置，从 0 到 1.2 V，间隔 0.1 V。 |
| [fig3b.csv](fig3b.csv) | 转移特性。漏压 0.1 V，栅压从 −0.4 到 1.2 V，沿印刷曲线每隔 0.05 V 取点。 |
| [fig3-redrawn.png](fig3-redrawn.png) | 直接从这两张表独立重绘，点为数字化读数，线连接相邻点。 |

`vov_V` 对应原图图例的栅过驱动，按规格取 $V_{GS}-V_{th}$。`vds_V` 与 `vgs_V` 分别为漏对源和栅对源电压。`id_per_width_A_per_um` 对应纵轴 $I_{DS}/W$。`x_px`、`y_px` 是原嵌入图像上的读点坐标，原点取左上角，纵坐标向下。`read_quality` 记录边框裁切和重叠情况。

## 样品参数

| 量 | 取值 | 来源、性质和使用条件 |
| --- | --- | --- |
| 激光退火能量密度 | 600 mJ/cm² | 作者报告，图 3 图注 |
| 栅长 $L$ | 30 µm | 作者报告，图 3 图注和图内标注 |
| 栅宽 $W$ | 20 µm | 作者报告，图 3 图注 |
| 等效氧化层厚度 EOT | 约 11.7 Å，即 1.17 nm | 作者提取，H277 正文及图 1(c)，600 mJ/cm² 样品 |
| p 型硅衬底受主浓度 $N_A$ | 约 $3\times10^{16}$ cm⁻³ | 作者报告，H276 Experimental，未另作沟道掺杂 |
| 零体偏阈值参数 $V_{th0}$ | 约 +0.07 V | 图 3(b) 及图注报告的阈值，结合下述端口假设使用 |
| $V_S,V_B$ | 均为 0 V，$V_{SB}=0$ | 复现时取源体相连并共用参考电位，图 3 未标注体端接线 |

[工艺与衬底，H276](https://swb.skku.edu/_res/pnpl/etc/2008-16.pdf#page=1) · [EOT，H277](https://swb.skku.edu/_res/pnpl/etc/2008-16.pdf#page=2) · [样品与尺寸，H278](https://swb.skku.edu/_res/pnpl/etc/2008-16.pdf#page=3)

## 如何复核一个点

原 PDF 的第 3 页将图 3(a,b) 嵌入为同一幅 897 × 1259 px 的 JPEG（对象 21）。标定按原图像素进行。横轴坐标与标称采样电压可能因取整相差约 1 px，端框内侧取点会有较大偏移。下列限度按印刷线宽估算，只描述读图分辨率。

| 面板 | 横轴标定 | 纵轴标定与分辨率 |
| --- | --- | --- |
| 3(a) | 216、852 px 对应 0、1.2 V，约 1.89 mV/px | 509.5、32 px 对应 0、$8\times10^{-6}$ A/µm，$I_D/W=(509.5-y)\,8\times10^{-6}/477.5$。每 px 对应 $1.68\times10^{-8}$ A/µm。 |
| 3(b) | 215.5、863.5 px 对应 −0.4、1.2 V，约 2.47 mV/px | 1141、662 px 对应 $10^{-12}$、$10^{-5}$ A/µm，$\log_{10}(I_D/W)=-12+(1141-y)\,7/479$，再取 10 的幂写入 CSV。每 px 对应 0.0146 decade。 |

- **图 3(a)** 的方块、圆、三角、菱形、星依次对应 0、0.25、0.50、0.75、1.00 V。按空心标记的横向中心读数，彩色曲线用距中心 12–23 px 的两侧同色连线分别拟合局部直线，取延伸到中心的纵坐标均值，取至半像素。右端点仅左侧可见，标为 `frame_clipped`。清晰点以 ±2–3 px 估读，约 ±(3–5) × 10⁻⁸ A/µm。各曲线共用原点，标为 `origin_overlap`。零过驱动黑方块下沿被横轴吞没，根据可见上缘和半宽估计中心约 509 px，标为 `axis_overlap`。所得约 $8\times10^{-9}$ A/µm 小于 ±4 px（约 $6.7\times10^{-8}$ A/µm）的判读范围，无法分辨其与零的差别。
- **图 3(b)** 的蓝线没有原始采样标记。在目标栅压最近的图像列上读取蓝色描线像素的纵向中位数，边框处采用内侧可见列。左端两个值与 $10^{-12}$ A/µm 的下限重叠，标为 `floor_overlap`，右端标为 `frame_clipped`。清晰处 ±2 px 的纵向偏差对应约 ±0.029 decade（约 7%），陡峭段还需计入横向定位误差，边框处的横向偏移最高约 0.011 V。CSV 多保留的位数用于重绘和换算。

## 重绘与原图核对

在仓库根目录运行以下命令，需要 Python、Matplotlib 和 Pillow。将 PDF 第 3 页的原生 JPEG 保存为本地文件后，可将 CSV **物理量**按原坐标刻度反算回像素，叠加绿十字检查落点。示例假定论文已下载为 `heo.pdf`。

```sh
python scripts/redraw_heo.py --output /tmp/heo-redrawn.png
python - <<'PY'
from pathlib import Path
import re

pdf = Path("heo.pdf").read_bytes()
image = re.search(rb"21 0 obj\s*<</Length (\d+)/Filter/DCTDecode/Width 897/Height 1259[^\r\n]+>>\s*stream\r?\n?", pdf)
if image is None:
    raise ValueError("Expected the original Fig. 3 JPEG in the cited PDF")
Path("/tmp/heo-fig3.jpg").write_bytes(pdf[image.end():image.end() + int(image[1])])
PY
python scripts/redraw_heo.py --source-image /tmp/heo-fig3.jpg --output /tmp/heo-comparison.png
```

数字化所用 PDF 的 SHA-256 为 `4d511fd3749fc269bd13a3423f49f087a69c92031b46704876bf299dc420808e`。叠在原图上检查，图 3(a) 的彩色十字落在相应原始标记内，例如 1.00 V 过驱动在漏压 0.4 V 处约为 $4.47\times10^{-6}$ A/µm，在 1.2 V 处约为 $6.48\times10^{-6}$ A/µm。图 3(b) 重绘点沿蓝线从印刷下限上升，跨越多个数量级，0 V 附近约 $1.4\times10^{-8}$ A/µm，达到 1.2 V 时约 $1.5\times10^{-6}$ A/µm。该对照检查了标记身份、坐标方向和对数换算。
