import json
import subprocess
import sys
import unittest

from tests.test_device import PARAMS, ROOT, run_device


def run_inverter(vin, vdd, load_ohm, load_option="--rl-ohm"):
    return subprocess.run(
        [sys.executable, "-m", "mosdc", "inverter", "--params", str(PARAMS),
         "--vin", str(vin), "--vdd", str(vdd), load_option, str(load_ohm)],
        cwd=ROOT, capture_output=True, text=True,
    )


class InverterCommandTests(unittest.TestCase):
    def test_cutoff_returns_supply_endpoint_with_zero_currents(self):
        result = run_inverter(-0.1, 1.2, 10000)
        self.assertEqual(result.returncode, 0, result.stderr)
        point = json.loads(result.stdout)
        self.assertEqual(point["vout_v"], 1.2)
        self.assertEqual(point["iload_a"], 0)
        self.assertEqual(point["id_a"], 0)
        self.assertEqual(point["residual_a"], 0)

    def test_conducting_points_satisfy_device_and_resistor_equations(self):
        vin, vdd = 1.0, 1.2
        for load, region in [(10000, "saturation"), (100000, "linear")]:
            with self.subTest(load_ohm=load):
                result = run_inverter(vin, vdd, load, "--load-ohm")
                self.assertEqual(result.returncode, 0, result.stderr)
                point = json.loads(result.stdout)
                vout = point["vout_v"]
                self.assertTrue(0 < vout < vdd)
                single = run_device(vin, vout, vs=0, vb=0)
                self.assertEqual(single.returncode, 0, single.stderr)
                transistor = json.loads(single.stdout)
                self.assertEqual(transistor["region"], region)
                drain = transistor["id_a"]
                resistor = (vdd - vout) / load
                self.assertEqual(point["id_a"], drain)
                self.assertEqual(point["iload_a"], resistor)
                self.assertEqual(point["residual_a"], resistor - drain)
                self.assertLessEqual(abs(resistor - drain), 1e-12)

    def test_supply_and_resistance_must_be_positive_and_finite(self):
        for vdd, load, field in [(0, 10000, "vdd"), (-1, 10000, "vdd"),
                                 ("inf", 10000, "vdd"), (1.2, 0, "load"),
                                 (1.2, -1000, "load"), (1.2, "nan", "load")]:
            with self.subTest(vdd=vdd, load=load):
                result = run_inverter(1.0, vdd, load)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(field, result.stderr.lower())
                self.assertNotIn("Traceback", result.stderr)
