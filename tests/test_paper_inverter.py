import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    with path.open(newline="") as file:
        return list(csv.DictReader(file))


class PaperInverterTests(unittest.TestCase):
    def test_transfer_curves_obey_supply_bounds_and_current_balance(self):
        with TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, "-m", "mosdc.paper_inverter", "--output-dir", tmp],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            rows = read_csv(Path(tmp) / "transfer.csv")
            self.assertEqual(len(rows), 242)
            worst = 0.0
            for load in (10000, 47000):
                curve = [row for row in rows if float(row["load_ohm"]) == load]
                self.assertEqual([float(row["vin_v"]) for row in curve],
                                 [i / 100 for i in range(121)])
                previous = 1.2
                for row in curve:
                    vout, iload, drain, residual = (
                        float(row[key]) for key in ("vout_v", "iload_a", "id_a", "residual_a")
                    )
                    self.assertEqual(float(row["vdd_v"]), 1.2)
                    self.assertTrue(0 <= vout <= previous)
                    previous = vout
                    self.assertEqual(iload, (1.2 - vout) / load)
                    self.assertEqual(residual, iload - drain)
                    if float(row["vin_v"]) <= 0.07:
                        self.assertEqual((vout, drain), (1.2, 0))
                    worst = max(worst, abs(residual))
                self.assertLess(previous, 0.5)
            self.assertEqual(report["max_abs_residual_a"], worst)
            self.assertEqual(report["current_tolerance_a"], 1e-12)
            self.assertLessEqual(worst, report["current_tolerance_a"])
            self.assertTrue((Path(tmp) / "transfer.png").is_file())

    def test_load_lines_pass_through_the_selected_transfer_points(self):
        with TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, "-m", "mosdc.paper_inverter", "--output-dir", tmp],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            directory = Path(tmp)
            transfer = read_csv(directory / "transfer.csv")
            samples = read_csv(directory / "load-lines.csv")
            for load in (10000, 47000):
                curve = [row for row in samples if int(row["load_ohm"]) == load]
                self.assertEqual(float(curve[0]["vout_v"]), 0)
                self.assertEqual(float(curve[-1]["vout_v"]), 1.2)
                for row in curve:
                    self.assertEqual(float(row["vin_v"]), 0.57)
                    self.assertEqual(float(row["iload_a"]), (1.2 - float(row["vout_v"])) / load)
                marker, = [row for row in curve if int(row["operating_point"])]
                point, = [r for r in transfer if int(r["load_ohm"]) == load and float(r["vin_v"]) == 0.57]
                for key in ("vout_v", "id_a", "iload_a"):
                    self.assertEqual(float(marker[key]), float(point[key]))
                device = subprocess.run(
                    [sys.executable, "-m", "mosdc", "device", "--params",
                     "data/heo2008/calibration/device.json", "--vg", "0.57",
                     "--vd", marker["vout_v"], "--vs", "0", "--vb", "0"],
                    cwd=ROOT, capture_output=True, text=True, check=True,
                )
                independent = json.loads(device.stdout)
                self.assertEqual(independent["id_a"], float(marker["id_a"]))
                self.assertEqual(independent["region"], "saturation" if load == 10000 else "linear")
            self.assertTrue((directory / "load-lines.png").is_file())
