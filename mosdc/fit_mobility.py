"""Reproduce the Heo Fig. 3(b) mobility extraction with the four-terminal model."""

import argparse
import csv
from dataclasses import asdict, replace
import json
import math
from pathlib import Path

from .device import Device, device_point


FIG3B = Path(__file__).resolve().parents[1] / "data/heo2008/fig3b.csv"
# Mobility of 1 cm²/(V s) gives the linear sensitivity at each measured bias.
UNIT_MOBILITY_DEVICE = Device(eot_nm=1.17, mu_cm2_v_s=1.0, width_um=20.0,
                              length_um=30.0, na_cm3=3e16, vth0_v=0.07)


def calibrate(output_dir):
    unit = UNIT_MOBILITY_DEVICE
    samples = []
    with FIG3B.open(newline="") as source:
        for row in csv.DictReader(source):
            vg = float(row["vgs_V"])
            vd = float(row["vds_V"])
            if vd != 0.1 or vg - unit.vth0_v < 4 * vd or row["read_quality"] != "trace":
                continue
            measured = float(row["id_per_width_A_per_um"]) * unit.width_um
            sensitivity = device_point(unit, vg, vd, 0, 0).id_a
            samples.append((vg, vd, measured, sensitivity))

    if not samples:
        raise ValueError("no Fig. 3(b) points satisfy the fit criteria")
    mobility = (math.fsum(s * current for _, _, current, s in samples) /
                math.fsum(s * s for _, _, _, s in samples))
    fitted = replace(unit, mu_cm2_v_s=mobility)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "device.json").write_text(
        json.dumps(asdict(fitted), indent=2, allow_nan=False) + "\n", encoding="utf-8")
    with (output_dir / "points.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("vgs_V", "vds_V", "measured_id_per_width_A_per_um", "measured_id_A",
                         "model_id_per_width_A_per_um", "model_id_A"))
        for vg, vd, measured, _ in samples:
            predicted = device_point(fitted, vg, vd, 0, 0).id_a
            writer.writerow((vg, vd, f"{measured / unit.width_um:.12g}", f"{measured:.12g}",
                             predicted / unit.width_um, predicted))
    return fitted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="write the fixed paper-device parameters here")
    args = parser.parse_args()
    fitted = calibrate(args.output_dir)
    print(f"mu_eff = {fitted.mu_cm2_v_s:.8g} cm²/(V·s)")


if __name__ == "__main__":
    main()
