import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def read_table(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


class PredictionTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.output = Path(directory.name)
        subprocess.run([sys.executable, "-m", "mosdc.predict_output",
                        "--output-dir", str(self.output)], check=True)

    def test_fixed_gate_voltages_and_current_units(self):
        points = read_table(self.output / "prediction.csv")
        for vov, vg in [(0, 0.07), (0.25, 0.32), (0.50, 0.57), (0.75, 0.82), (1, 1.07)]:
            curve = [p for p in points if float(p["vov_V"]) == vov]
            self.assertEqual([float(p["vds_V"]) for p in curve], [i / 100 for i in range(121)])
            for p in curve:
                self.assertAlmostEqual(float(p["vgs_V"]), vg)
                self.assertAlmostEqual(float(p["predicted_A_per_um"]) * 20, float(p["id_A"]))
        point = points[-1]
        self.assertAlmostEqual(float(point["predicted_A_per_um"]), 8.16e-6, delta=0.01e-6)

    def test_comparison_preserves_reference_and_threshold_reading(self):
        points = read_table(self.output / "comparison.csv")
        self.assertEqual(len(points), 65)
        threshold = [p for p in points if float(p["vov_V"]) == 0]
        self.assertEqual({p["segment"] for p in threshold}, {"threshold"})
        self.assertEqual({float(p["predicted_A_per_um"]) for p in threshold}, {0})
        self.assertAlmostEqual(max(float(p["absolute_error_A_per_um"]) for p in threshold),
                               8.377e-9, delta=1e-14)
        corner = next(p for p in points if float(p["vds_V"]) == 0.5 and float(p["vov_V"]) == 0.5)
        self.assertEqual(corner["segment"], "saturation")
        self.assertEqual(float(corner["measured_A_per_um"]), 1.4408e-6)
        self.assertEqual(corner["read_quality"], "marker")
        self.assertAlmostEqual(float(corner["signed_error_A_per_um"]), 0.60e-6, delta=0.01e-6)

    def test_segment_metrics_include_every_point_at_its_nominal_bias(self):
        summary = read_table(self.output / "errors.csv")
        counts = {(float(p["vov_V"]), p["segment"]): int(p["points"]) for p in summary}
        self.assertEqual(counts.pop((0, "threshold")), 13)
        self.assertEqual(counts, {(0.25, "low_vds"): 3, (0.25, "saturation"): 10,
                                  (0.5, "low_vds"): 5, (0.5, "saturation"): 8,
                                  (0.75, "low_vds"): 8, (0.75, "saturation"): 5,
                                  (1, "low_vds"): 10, (1, "saturation"): 3})
        for p in summary:
            if p["segment"] == "threshold":
                self.assertEqual(p["relative_mae_percent"], "")
                self.assertAlmostEqual(float(p["mae_A_per_um"]), 7.73e-9, delta=1e-11)
            if float(p["vov_V"]) == 1.0 and p["segment"] == "saturation":
                self.assertAlmostEqual(float(p["mae_A_per_um"]), 1.70e-6, delta=0.01e-6)
                self.assertAlmostEqual(float(p["relative_mae_percent"]), 26.3, delta=0.1)

    def test_figure_is_delivered_with_its_fixed_parameters(self):
        from PIL import Image

        with Image.open(self.output / "overlay.png") as image:
            self.assertEqual(image.format, "PNG")
            self.assertGreaterEqual(image.width, 1000)
            image.verify()
        params = json.loads((self.output / "device.json").read_text())
        fixed = Path(__file__).resolve().parents[1] / "data/heo2008/calibration/device.json"
        self.assertEqual(params, json.loads(fixed.read_text()))
