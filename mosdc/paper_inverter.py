"""Generate the Heo 600 mJ/cm² resistor-load inverter experiment."""

import argparse
import csv
from dataclasses import asdict
import json
from pathlib import Path

from matplotlib.figure import Figure

from .device import Device, device_point
from .inverter import CURRENT_TOL_A, solve_inverter


PARAMETERS = Path(__file__).resolve().parents[1] / "data/heo2008/calibration/device.json"
VDD_V = 1.2
SELECTED_VIN_V = 0.57
LOADS_OHM = (10000, 47000)
SWEEP_V = tuple(i / 100 for i in range(121))


def write_rows(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def transfer(device, output_dir):
    fig = Figure(figsize=(6.4, 4.4), layout="constrained")
    ax = fig.subplots()
    rows = []
    for load in LOADS_OHM:
        curve = []
        for vin in SWEEP_V:
            point = solve_inverter(device, vin, VDD_V, load)
            if not (0 <= point.vout_v <= VDD_V and abs(point.residual_a) <= CURRENT_TOL_A):
                raise ValueError(f"invalid operating point at Vin={vin:g} V, R={load} ohm")
            curve.append({"vdd_v": VDD_V, "load_ohm": load, "vin_v": vin, **asdict(point)})
        rows.extend(curve)
        ax.plot([r["vin_v"] for r in curve], [r["vout_v"] for r in curve],
                label=f"{load / 1000:g} kΩ")
    ax.set(xlabel="Input voltage (V)", ylabel="Output voltage (V)",
           title=f"Resistor-load inverter  ·  VDD = {VDD_V:g} V")
    ax.grid(alpha=0.25)
    ax.legend(title="Load resistance")
    fig.savefig(output_dir / "transfer.png", dpi=160)
    write_rows(output_dir / "transfer.csv", rows)
    return rows


def load_lines(device, operating_points, output_dir):
    fig = Figure(figsize=(6.4, 4.4), layout="constrained")
    ax = fig.subplots()
    selected = [p for p in operating_points if p["vin_v"] == SELECTED_VIN_V]
    voltages = sorted(set(SWEEP_V).union(p["vout_v"] for p in selected))
    drain = [device_point(device, SELECTED_VIN_V, v, 0, 0).id_a for v in voltages]
    ax.plot(voltages, [i * 1e6 for i in drain], color="black", label="NMOS drain current")
    rows = []
    for point in selected:
        load = point["load_ohm"]
        iload = [(VDD_V - v) / load for v in voltages]
        line, = ax.plot(voltages, [i * 1e6 for i in iload], linestyle="--",
                        label=f"{load / 1000:g} kΩ load")
        for v, id_a, iload_a in zip(voltages, drain, iload):
            rows.append({"vin_v": SELECTED_VIN_V, "vdd_v": VDD_V, "load_ohm": load,
                         "vout_v": v, "id_a": id_a, "iload_a": iload_a,
                         "operating_point": int(v == point["vout_v"])})
        vout, current_ua = point["vout_v"], point["id_a"] * 1e6
        ax.plot(vout, current_ua, "o", color=line.get_color())
        ax.annotate(f"({vout:.3f} V, {current_ua:.2f} µA)", (vout, current_ua),
                    xytext=(8, 10 if vout >= SELECTED_VIN_V else -20),
                    textcoords="offset points", color=line.get_color())
    ax.set(xlabel="Output / drain voltage (V)", ylabel="Total current (µA)",
           title=f"DC load lines  ·  Vin = {SELECTED_VIN_V:g} V, VDD = {VDD_V:g} V")
    ax.grid(alpha=0.25)
    ax.legend()
    fig.savefig(output_dir / "load-lines.png", dpi=160)
    write_rows(output_dir / "load-lines.csv", rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    device = Device.from_json(PARAMETERS)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = transfer(device, args.output_dir)
    load_lines(device, rows, args.output_dir)
    print(json.dumps({"points": len(rows), "current_tolerance_a": CURRENT_TOL_A,
                      "max_abs_residual_a": max(abs(row["residual_a"]) for row in rows)}))


if __name__ == "__main__":
    main()
