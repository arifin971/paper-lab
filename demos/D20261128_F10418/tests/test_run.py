import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import random
import unittest

import run


class TestGenerateSubtasks(unittest.TestCase):
    def test_counts_and_values(self):
        rng = random.Random(42)
        items = run.generate_subtasks(rng, n_tasks=2, n_subtasks=3)
        self.assertEqual(len(items), 6)
        for item in items:
            self.assertTrue(0.05 <= item['d'] <= 0.95)
            self.assertIn(item['lead'], (0.0, 1.0))
            self.assertIn(item['worker'], (0.0, 1.0))

    def test_estimate_bins_known(self):
        items = [
            {'d': 0.1, 'lead': 1.0, 'worker': 1.0},
            {'d': 0.1, 'lead': 0.0, 'worker': 1.0},
            {'d': 0.4, 'lead': 1.0, 'worker': 0.0},
            {'d': 0.8, 'lead': 1.0, 'worker': 0.0},
        ]
        stats = run.estimate_bins(items)
        self.assertEqual(stats['counts'], [2, 1, 1])
        self.assertEqual(stats['lead_rate'][0], 0.5)
        self.assertEqual(stats['worker_rate'][0], 1.0)


class TestRouting(unittest.TestCase):
    def test_rule_decisions_and_evaluation(self):
        items = [
            {'d': 0.1, 'lead': 1.0, 'worker': 0.0},
            {'d': 0.4, 'lead': 1.0, 'worker': 0.0},
            {'d': 0.8, 'lead': 1.0, 'worker': 0.0},
        ]
        lead_rate = [0.9, 0.8, 0.7]
        worker_rate = [0.85, 0.6, 0.4]
        decisions = run.rule_decisions(items, lead_rate, worker_rate, 0.10)
        self.assertEqual(decisions, [True, False, False])
        metrics = run.evaluate_decisions(items, decisions)
        self.assertAlmostEqual(metrics['accuracy'], 2.0 / 3.0)
        self.assertAlmostEqual(metrics['cost'], 2.15)
        self.assertEqual(metrics['routed'], 1)


class TestBuildResults(unittest.TestCase):
    def test_keys_and_types(self):
        results = run.build_results(0)
        expected = {'claim', 'level', 'metric', 'baseline', 'method', 'control', 'seeds', 'pass', 'hardware', 'started_utc', 'secs'}
        self.assertEqual(set(results), expected)
        self.assertEqual(results['seeds'], [0, 100])
        self.assertIsInstance(results['pass'], bool)
        self.assertTrue(0.0 <= results['baseline']['accuracy'] <= 1.0)
        self.assertTrue(0.0 <= results['method']['accuracy'] <= 1.0)
        self.assertTrue(0.0 <= results['control']['accuracy'] <= 1.0)
        self.assertGreater(results['secs'], 0)
        self.assertGreater(results['baseline']['cost'], results['method']['cost'])


if __name__ == '__main__':
    unittest.main()
