"""Predict Heo Fig. 3(a) with the parameters extracted from Fig. 3(b)."""

import argparse
from collections import defaultdict
import csv
from dataclasses import asdict
import json
from pathlib import Path
from statistics import mean

from .device import Device
from .sweep import sweep_points


DATA = Path(__file__).resolve().parents[1] / "data/heo2008"
OVERDRIVES_V = (0.0, 0.25, 0.50, 0.75, 1.0)


def write_table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def compare(predictions):
    by_bias = {(p["vov_V"], p["vds_V"]): p for p in predictions}
    rows = []
    with (DATA / "fig3a.csv").open(encoding="utf-8", newline="") as stream:
        for sample in csv.DictReader(stream):
            vov, vds = float(sample["vov_V"]), float(sample["vds_V"])
            point = by_bias[vov, vds]
            measured = float(sample["id_per_width_A_per_um"])
            error = point["predicted_A_per_um"] - measured
            segment = "low_vds" if vds < vov else "saturation"
            rows.append(dict(**point, measured_A_per_um=measured,
                             segment="threshold" if vov == 0 else segment,
                             signed_error_A_per_um=error, absolute_error_A_per_um=abs(error),
                             read_quality=sample["read_quality"]))
    return rows


def summarize(comparison):
    groups = defaultdict(list)
    for point in comparison:
        groups[point["vov_V"], point["segment"]].append(point)
    summary = []
    for (vov, segment), points in groups.items():
        mae = mean(p["absolute_error_A_per_um"] for p in points)
        measured_mean = mean(p["measured_A_per_um"] for p in points)
        summary.append(dict(vov_V=vov, segment=segment, points=len(points),
                            mae_A_per_um=mae,
                            signed_mean_error_A_per_um=mean(p["signed_error_A_per_um"] for p in points),
                            max_abs_error_A_per_um=max(p["absolute_error_A_per_um"] for p in points),
                            relative_mae_percent=100 * mae / measured_mean if vov > 0 else None))
    return summary


def plot_overlay(predictions, comparison, path):
    from matplotlib.figure import Figure
    from matplotlib.lines import Line2D

    fig = Figure(figsize=(11, 4.8), layout="constrained")
    full, detail = fig.subplots(ncols=2, width_ratios=[1.35, 1])
    styles = zip(OVERDRIVES_V, ("#555555", "#bc5422", "#087e78", "#8c529a", "#2165a0"),
                 ("s", "o", "^", "D", "*"))
    for vov, color, marker in styles:
        curve = [p for p in predictions if p["vov_V"] == vov]
        samples = [p for p in comparison if p["vov_V"] == vov]
        for ax in ((full, detail) if vov <= 0.25 else (full,)):
            ax.plot([p["vds_V"] for p in curve], [p["predicted_A_per_um"] for p in curve],
                    color=color, lw=1.8, label=f"{vov:.2f} V")
            ax.plot([p["vds_V"] for p in samples], [p["measured_A_per_um"] for p in samples],
                    ls="none", marker=marker, ms=5.5, markerfacecolor="white", markeredgecolor=color)
    fig.suptitle("Heo et al. (2008)   ·   Fig. 3(a) output characteristics", fontsize=14)
    full.set_title("All five gate overdrives", loc="left")
    detail.set_title("0 and 0.25 V   ·   expanded current scale", loc="left")
    for ax in (full, detail):
        ax.set_xlabel(r"Drain-to-source voltage $V_{DS}$ (V)")
        ax.set_ylabel(r"Drain current per width $I_D/W$ (A/µm)")
        ax.ticklabel_format(axis="y", style="sci", scilimits=(0, 0), useMathText=True)
        ax.grid(alpha=0.22)
        ax.set_axisbelow(True)
    full.legend(title=r"$V_{GS}-V_{th}$", loc="upper left", ncols=2)
    detail.legend(handles=[Line2D([], [], color="black", label="Fixed-parameter model"),
                           Line2D([], [], marker="o", ls="none", color="black", mfc="white",
                                  label="Digitized Fig. 3(a)")], loc="center right", bbox_to_anchor=(1, 0.26))
    fig.savefig(path, dpi=180)


def predict(output_dir):
    device = Device.from_json(DATA / "calibration/device.json")
    scan_v = [i / 100 for i in range(121)]
    predictions = []
    for vov in OVERDRIVES_V:
        vgs = device.vth0_v + vov
        for point in sweep_points(device, "output", vgs, scan_v):
            predictions.append(dict(vov_V=vov, vgs_V=vgs, vds_V=point["vds_v"],
                                    id_A=point["id_a"],
                                    predicted_A_per_um=point["id_a"] / device.width_um))
    output_dir.mkdir(parents=True, exist_ok=True)
    write_table(output_dir / "prediction.csv", predictions)
    comparison = compare(predictions)
    write_table(output_dir / "comparison.csv", comparison)
    write_table(output_dir / "errors.csv", summarize(comparison))
    (output_dir / "device.json").write_text(json.dumps(asdict(device), indent=2) + "\n",
                                            encoding="utf-8")
    plot_overlay(predictions, comparison, output_dir / "overlay.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path, help="prediction output directory")
    predict(parser.parse_args().output_dir)


if __name__ == "__main__":
    main()
