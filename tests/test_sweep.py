import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


PARAMS = Path(__file__).resolve().parents[1] / "examples" / "device.json"


def mosdc(*arguments):
    return subprocess.check_output(
        [sys.executable, "-m", "mosdc", *map(str, arguments)], text=True
    )


class SweepTest(unittest.TestCase):
    def test_negative_exponents_in_multi_value_gate_option(self):
        with TemporaryDirectory() as output:
            mosdc("sweep", "output", "--params", PARAMS, "--vgs", "-1e-3", "-2E-2",
                  "--start", 0, "--stop", 1, "--points", 2, "--out-dir", output)
            with (Path(output) / "output.csv").open() as stream:
                rows = list(csv.DictReader(stream))
        self.assertEqual([float(r["vgs_v"]) for r in rows], [-0.001, -0.001, -0.02, -0.02])
        self.assertTrue(all(r["region"] == "cutoff" for r in rows))

    def test_output_curves_agree_with_four_terminal_operating_point(self):
        with TemporaryDirectory() as output:
            mosdc("sweep", "output", "--params", PARAMS, "--vgs", 1, 1.5,
                  "--vs", 2, "--vb", 1.5, "--start", 0, "--stop", 1,
                  "--points", 5, "--out-dir", output)
            with (Path(output) / "output.csv").open() as stream:
                rows = list(csv.DictReader(stream))
        self.assertEqual([(float(r["vgs_v"]), float(r["vds_v"])) for r in rows],
                         [(vg, vd) for vg in (1, 1.5) for vd in (0, .25, .5, .75, 1)])
        sample = rows[1]
        self.assertEqual([float(sample[k]) for k in ("vg_v", "vd_v", "vs_v", "vb_v")],
                         [3, 2.25, 2, 1.5])
        point = json.loads(mosdc("device", "--params", PARAMS, "--vg", 3,
                                 "--vd", 2.25, "--vs", 2, "--vb", 1.5))
        self.assertAlmostEqual(float(sample["id_a"]), point["id_a"], delta=1e-12)

    def test_transfer_curve_agrees_with_four_terminal_operating_point(self):
        with TemporaryDirectory() as output:
            mosdc("sweep", "transfer", "--params", PARAMS, "--vds", 0.25,
                  "--vs", 2, "--vb", 1.5, "--start", -1, "--stop", 1,
                  "--points", 5, "--out-dir", output)
            with (Path(output) / "transfer.csv").open() as stream:
                rows = list(csv.DictReader(stream))
        self.assertEqual([float(r["vgs_v"]) for r in rows], [-1, -.5, 0, .5, 1])
        self.assertTrue(all(float(r["vds_v"]) == 0.25 for r in rows))
        sample = rows[-1]
        self.assertEqual([float(sample[k]) for k in ("vg_v", "vd_v", "vs_v", "vb_v")],
                         [3, 2.25, 2, 1.5])
        point = json.loads(mosdc("device", "--params", PARAMS, "--vg", 3,
                                 "--vd", 2.25, "--vs", 2, "--vb", 1.5))
        self.assertAlmostEqual(float(sample["id_a"]), point["id_a"], delta=1e-12)

    def test_each_figure_has_a_record_of_the_custom_device_and_scan(self):
        from PIL import Image

        params = json.loads(PARAMS.read_text())
        params["width_um"] = 7.25
        with TemporaryDirectory() as directory:
            output = Path(directory)
            custom = output / "custom.json"
            custom.write_text(json.dumps(params))
            for kind, fixed in (("output", "vgs"), ("transfer", "vds")):
                with self.subTest(kind=kind):
                    mosdc("sweep", kind, "--params", custom, "--" + fixed, .75, 1.5,
                          "--vs", 1, "--vb", .5, "--start", 0, "--stop", 2,
                          "--points", 7, "--out-dir", output)
                    metadata = json.loads((output / (kind + ".json")).read_text())
                    self.assertEqual(metadata["device"], params)
                    self.assertEqual(metadata[fixed + "_v"], [.75, 1.5])
                    self.assertEqual([metadata[k] for k in
                                      ("vs_v", "vb_v", "start_v", "stop_v", "points")],
                                     [1, .5, 0, 2, 7])
                    with Image.open(output / (kind + ".png")) as plot:
                        self.assertEqual(plot.format, "PNG")
                        plot.verify()
