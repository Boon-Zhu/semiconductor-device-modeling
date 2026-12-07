import json
from pathlib import Path
import tempfile
import unittest

from tests.test_device import PARAMS, run_device


class StackCommandTests(unittest.TestCase):
    def test_equivalent_stacks_reproduce_direct_eot_working_point(self):
        original = json.loads(PARAMS.read_text())
        other_parameters = {k: v for k, v in original.items() if k != "eot_nm"}
        stacks = [
            {"t_hfo2_nm": 10, "k_hfo2": 20, "t_il_nm": 1.95, "k_il": 3.9},
            {"t_hfo2_nm": 15, "k_hfo2": 25, "t_il_nm": 1.6, "k_il": 4},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "params.json"
            inputs = [original, *({**other_parameters, "gate_stack": stack} for stack in stacks)]
            for params in inputs:
                with self.subTest(params=params):
                    path.write_text(json.dumps(params))
                    result = run_device(1, 0.25, 0, -0.5, params=path)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    point = json.loads(result.stdout)
                    self.assertAlmostEqual(point["eot_nm"], 3.9, delta=1e-12)
                    self.assertAlmostEqual(point["cox_f_m2"], 0.0088541878188, delta=1e-12)
                    self.assertAlmostEqual(point["gamma_sqrt_v"], 0.06507119171482, delta=1e-12)
                    self.assertAlmostEqual(point["id_a"], 15.8618576e-6, delta=1e-12)
                    self.assertEqual(point["region"], "linear")

    def test_rejects_competing_gate_definitions(self):
        params = json.loads(PARAMS.read_text())
        params["gate_stack"] = {"t_hfo2_nm": 2, "k_hfo2": 20, "t_il_nm": 1, "k_il": 3.9}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ambiguous.json"
            path.write_text(json.dumps(params))
            result = run_device(1, 0.25, params=path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("eot_nm", result.stderr)
            self.assertIn("gate_stack", result.stderr)

    def test_invalid_layer_parameter_names_the_field(self):
        params = json.loads(PARAMS.read_text())
        del params["eot_nm"]
        stack = {"t_hfo2_nm": 2, "k_hfo2": 20, "t_il_nm": 1, "k_il": 3.9}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"
            for key, value in [("t_hfo2_nm", -1), ("k_il", 0), ("t_il_nm", True),
                               ("k_hfo2", "20"), ("k_il", float("inf"))]:
                with self.subTest(key=key, value=value):
                    params["gate_stack"] = {**stack, key: value}
                    path.write_text(json.dumps(params))
                    result = run_device(1, 0.25, params=path)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(key, result.stderr)
                    self.assertNotIn("Traceback", result.stderr)
