import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
PARAMS = ROOT / "examples/device.json"


def run_device(vg, vd, vs=0, vb=0, params=PARAMS):
    return subprocess.run(
        [sys.executable, "-m", "mosdc", "device", "--params", str(params),
         "--vg", str(vg), "--vd", str(vd), "--vs", str(vs), "--vb", str(vb)],
        cwd=ROOT, capture_output=True, text=True,
    )


class DeviceCommandTests(unittest.TestCase):
    def point(self, *args, **kwargs):
        result = run_device(*args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_linear_point_and_zero_drain_bias(self):
        point = self.point(1, 0.25)
        self.assertEqual(point["region"], "linear")
        self.assertAlmostEqual(point["vth_v"], 0.5, delta=1e-12)
        self.assertAlmostEqual(point["id_a"], 16.60160215e-6, delta=1e-12)
        self.assertEqual(self.point(1, 0)["id_a"], 0)

    def test_saturation_plateau_and_pinch_off_boundary(self):
        for vd, region in [(0.5 - 1e-6, "linear"), (0.5, "saturation"), (2, "saturation")]:
            with self.subTest(vd=vd):
                point = self.point(1, vd)
                self.assertEqual(point["region"], region)
                self.assertAlmostEqual(point["id_a"], 22.13546955e-6, delta=1e-12)

    def test_cutoff_and_threshold_continuity(self):
        for vg in (-1.0, 0.5 - 1e-6, 0.5):
            with self.subTest(vg=vg):
                point = self.point(vg, 0.25)
                self.assertEqual((point["id_a"], point["region"]), (0, "cutoff"))
        above = self.point(0.5 + 1e-6, 0.25)
        self.assertGreater(above["id_a"], 0)
        self.assertLess(above["id_a"], 1e-12)

    def test_reverse_body_bias_raises_threshold_and_preserves_translation(self):
        unbiased = self.point(1, 0.25)
        biased = self.point(1, 0.25, 0, -0.5)
        self.assertAlmostEqual(biased["vth_v"], 0.516709484341, delta=1e-12)
        self.assertLess(biased["id_a"], unbiased["id_a"])
        translated = self.point(3, 2.25, 2, 1.5)
        self.assertEqual(translated["region"], biased["region"])
        self.assertAlmostEqual(translated["vth_v"], biased["vth_v"], delta=1e-12)
        self.assertAlmostEqual(translated["id_a"], biased["id_a"], delta=1e-12)

    def test_unsupported_drain_and_body_bias_name_the_condition(self):
        for vd, vb, message in [(-0.5, 0, "VDS < 0"), (0.25, 1, "VSB < 0")]:
            with self.subTest(message=message):
                result = run_device(1, vd, 0, vb)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)

    def test_translating_decimal_biases_preserves_both_region_boundaries(self):
        params = ROOT / "data/heo2008/calibration/device.json"
        for vg, vd, region in [(0.07, 0.10, "cutoff"), (0.32, 0.25, "saturation"),
                               (0.07 + 1e-12, 0.10, "saturation"),
                               (0.32, 0.25 - 1e-12, "linear")]:
            original = self.point(vg, vd, params=params)
            self.assertEqual(original["region"], region)
            for offset in (0.1, 1, -2):
                with self.subTest(offset=offset, vg=vg, vd=vd):
                    shifted = self.point(vg + offset, vd + offset, offset, offset, params=params)
                    self.assertEqual(shifted["region"], region)
                    self.assertAlmostEqual(shifted["id_a"], original["id_a"], delta=1e-12)
                    if region == "cutoff":
                        self.assertEqual(shifted["id_a"], 0)
                    else:
                        self.assertGreater(shifted["id_a"], 0)

    def test_negative_scientific_notation_reaches_the_device_model(self):
        self.assertEqual(self.point("-1e-3", 0.1)["region"], "cutoff")
        for vd, vs, condition in [("-1e-3", 0, "VDS < 0"), (0.1, "-1E-3", "VSB < 0")]:
            with self.subTest(condition=condition):
                result = run_device(1, vd, vs=vs)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(condition, result.stderr)

    def test_invalid_device_parameters_identify_the_field(self):
        original = json.loads(PARAMS.read_text())
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"
            for key, value in [("length_um", 0), ("na_cm3", 1), ("mu_cm2_v_s", "100"),
                               ("eot_nm", -2), ("vth0_v", True)]:
                with self.subTest(key=key):
                    path.write_text(json.dumps({**original, key: value}))
                    result = run_device(1, 0.25, params=path)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(key, result.stderr)
                    self.assertNotIn("Traceback", result.stderr)

    def test_nonfinite_terminal_potential_is_rejected(self):
        for vg in ("nan", "inf"):
            with self.subTest(vg=vg):
                result = run_device(vg, 0)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("finite", result.stderr)
