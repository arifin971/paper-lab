import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import math
import unittest

import run


class TestRun(unittest.TestCase):
    def test_baseline_vd_matches_grid_formula(self):
        rows, cols = 64, 64
        vd = run.baseline_vd(rows, cols)
        expected = (rows * rows - 1) / (3.0 * rows)
        self.assertAlmostEqual(vd, expected, places=7)

    def test_build_terrain_shape_and_range(self):
        rows, cols = 12, 8
        terrain = run.build_terrain(rows, cols)
        self.assertEqual(len(terrain), rows)
        for row in terrain:
            self.assertEqual(len(row), cols)
            for height in row:
                self.assertTrue(0.0 <= height <= 1.0)
                self.assertTrue(math.isfinite(height))

    def test_run_swarm_small_returns_finite_metrics(self):
        result = run.run_swarm(False, seed=7, rows=16, cols=16, n_agents=10, steps=40)
        self.assertIn("dc", result)
        self.assertIn("vd", result)
        self.assertIsInstance(result["dc"], int)
        self.assertGreaterEqual(result["dc"], 0)
        self.assertLessEqual(result["vd"], 15)
        self.assertTrue(math.isfinite(result["vd"]))

    def test_pass_rule_toy_values(self):
        baseline = {"vd": 20.0}
        method = {"vd": 10.0, "dc": 200}
        control = {"vd": 20.0, "dc": 200}
        self.assertTrue(run.evaluate_pass(baseline, method, control))

        bad = {"vd": 14.0, "dc": 200}
        self.assertFalse(run.evaluate_pass(baseline, bad, control))

    def test_parse_args(self):
        seed, out = run.parse_args(["--seed", "1", "--out", "results.json"])
        self.assertEqual(seed, 1)
        self.assertEqual(out, "results.json")


if __name__ == "__main__":
    unittest.main()
