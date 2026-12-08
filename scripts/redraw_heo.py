"""Redraw digitized Fig. 3 of Heo et al. (2008) from the two reference tables."""
import argparse
import csv
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw


DATA = Path(__file__).resolve().parents[1] / "data" / "heo2008"


def read_table(panel):
    with (DATA / f"fig3{panel}.csv").open(encoding="utf-8") as source:
        return list(csv.DictReader(source))


def redraw(output):
    plt.rcParams["svg.fonttype"] = "none"
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.3), layout="constrained")
    rows = read_table("a")
    styles = [
        (0, "s", "#242424"), (0.25, "o", "#cf660d"), (0.5, "^", "#214f89"),
        (0.75, "D", "#ae729f"), (1.0, "*", "#933f35"),
    ]
    for vov, marker, color in styles:
        group = [row for row in rows if float(row["vov_V"]) == vov]
        a.plot([float(row["vds_V"]) for row in group],
               [float(row["id_per_width_A_per_um"]) for row in group],
               color=color, marker=marker, markersize=4, markerfacecolor="white",
               label=f"{vov:.2f} V")
    a.set(title="(a) Output characteristics", xlabel="VDS (V)",
          ylabel="ID/W (A/µm)", xlim=(0, 1.2), ylim=(0, 8e-6))
    a.legend(title="Gate overdrive", frameon=False)
    rows = read_table("b")
    b.semilogy([float(row["vgs_V"]) for row in rows],
               [float(row["id_per_width_A_per_um"]) for row in rows], ".-", color="#214f89")
    b.set(title="(b) Transfer at VDS = 0.1 V", xlabel="VGS (V)",
          ylabel="ID/W (A/µm)", xlim=(-0.4, 1.2), ylim=(1e-12, 1e-5))
    fig.savefig(output, dpi=180)
    plt.close(fig)


def compare(source_image, output):
    with Image.open(source_image) as source:
        if source.size != (897, 1259):
            raise ValueError("Fig. 3 image must have the original 897 × 1259 pixels")
        overlay = source.convert("RGB")
    draw = ImageDraw.Draw(overlay)
    for panel in ("a", "b"):
        for row in read_table(panel):
            density = float(row["id_per_width_A_per_um"])
            if panel == "a":
                x = 216 + float(row["vds_V"]) * (852 - 216) / 1.2
                y = 509.5 - density * (509.5 - 32) / 8e-6
            else:
                x = 215.5 + (float(row["vgs_V"]) + 0.4) * 648 / 1.6
                y = 1141 - (math.log10(density) + 12) * (1141 - 662) / 7
            x, y = round(x), round(y)
            draw.line((x - 3, y, x + 3, y), fill="#008463")
            draw.line((x, y - 3, x, y + 3), fill="#008463")
    overlay.save(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="Output figure (PNG, SVG or PDF)")
    parser.add_argument("--source-image", type=Path, help="Overlay points on the native Fig. 3 JPG (PNG output)")
    args = parser.parse_args()
    if args.source_image:
        compare(args.source_image, args.output)
    else:
        redraw(args.output)
