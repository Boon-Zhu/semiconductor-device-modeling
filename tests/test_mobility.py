import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class MobilityCalibrationTest(unittest.TestCase):
    def test_paper_fit_can_be_loaded_by_device_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                [sys.executable, "-m", "mosdc.fit_mobility", "--output-dir", tmp],
                check=True, capture_output=True, text=True,
            )
            params = Path(tmp, "device.json")
            device = json.loads(params.read_text())
            self.assertAlmostEqual(device.pop("mu_cm2_v_s"), 165.87954, places=4)
            self.assertEqual(device, dict(eot_nm=1.17, width_um=20, length_um=30,
                                          na_cm3=3e16, vth0_v=0.07))
            point = subprocess.check_output([
                sys.executable, "-m", "mosdc", "device", "--params", str(params),
                "--vg", "0.50", "--vd", "0.10", "--vs", "0", "--vb", "0",
            ], text=True)
            self.assertAlmostEqual(json.loads(point)["id_a"], 12.402597e-6, delta=1e-12)

    def test_points_export_preserves_window_and_width_conversion(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                [sys.executable, "-m", "mosdc.fit_mobility", "--output-dir", tmp],
                check=True, capture_output=True, text=True,
            )
            with Path(tmp, "points.csv").open(newline="") as file:
                points = list(csv.DictReader(file))
            self.assertEqual([float(p["vgs_V"]) for p in points],
                             [i / 100 for i in range(50, 116, 5)])
            self.assertEqual({float(p["vds_V"]) for p in points}, {0.1})
            first = points[0]
            self.assertAlmostEqual(float(first["measured_id_per_width_A_per_um"]),
                                   7.6216e-7, delta=1e-14)
            self.assertAlmostEqual(float(first["measured_id_A"]), 15.2432e-6, delta=1e-12)
            self.assertAlmostEqual(float(first["model_id_A"]), 12.402597e-6, delta=1e-12)
