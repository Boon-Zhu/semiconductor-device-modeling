import csv
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "heo2008"


class HeoReferenceTest(unittest.TestCase):
    def test_output_curves_retain_the_five_printed_traces(self):
        with (DATA / "fig3a.csv").open() as source:
            rows = list(csv.DictReader(source))
        # Approximate independent readings at the right frame, in A/µm.
        endpoints = {0.0: 0, 0.25: 0.25e-6, 0.50: 1.45e-6, 0.75: 3.58e-6, 1.00: 6.47e-6}
        self.assertEqual({float(row["vov_V"]) for row in rows}, set(endpoints))
        for vov, expected in endpoints.items():
            curve = [row for row in rows if float(row["vov_V"]) == vov]
            self.assertEqual([float(row["vds_V"]) for row in curve], [i / 10 for i in range(13)])
            self.assertAlmostEqual(float(curve[-1]["id_per_width_A_per_um"]), expected, delta=0.06e-6)

    def test_transfer_curve_preserves_the_log_axis_and_drain_bias(self):
        with (DATA / "fig3b.csv").open() as source:
            rows = list(csv.DictReader(source))
        self.assertEqual({float(row["vds_V"]) for row in rows}, {0.1})
        values = {float(row["vgs_V"]): float(row["id_per_width_A_per_um"]) for row in rows}
        # Read three well-separated points against the printed logarithmic ticks.
        for voltage, lower, upper in [(-0.25, 1e-12, 2e-11), (0, 8e-9, 2e-8), (1.0, 1e-6, 2e-6)]:
            self.assertTrue(lower < values[voltage] < upper)

    def test_reader_can_redraw_both_panels_from_the_published_tables(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "reference.svg"
            subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "redraw_heo.py"), "--output", str(output)],
                cwd=directory, check=True,
            )
            svg = ET.parse(output).getroot()
            labels = set(svg.itertext())
            self.assertTrue({"VDS (V)", "VGS (V)", "ID/W (A/µm)", "1.00 V"} <= labels)

    def test_comparison_places_points_on_the_original_axis_scales(self):
        from PIL import Image

        with tempfile.TemporaryDirectory() as directory:
            original = Path(directory) / "canvas.png"
            output = Path(directory) / "comparison.png"
            Image.new("RGB", (897, 1259), "white").save(original)
            subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "redraw_heo.py"),
                 "--source-image", str(original), "--output", str(output)],
                cwd=directory, check=True,
            )
            with Image.open(output) as overlay:
                # Original printed star near (0.4 V, 4.47 µA/µm) and blue trace at VGS=0 V.
                for x, y in [(428, 243), (378, 858)]:
                    area = overlay.crop((x - 2, y - 2, x + 3, y + 3))
                    self.assertLess(area.convert("L").getextrema()[0], 200)
