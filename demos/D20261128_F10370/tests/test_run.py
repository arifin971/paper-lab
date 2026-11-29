import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import unittest

from run import (
    MAINTENANCE_CODES,
    SharedMemoryStore,
    generate_records,
    make_clean_memory,
    make_control_memory,
    make_method_memory,
    parse_answer,
    summarize_answers,
)

class TestRun(unittest.TestCase):
    def test_generate_records(self):
        records = generate_records(1)
        self.assertEqual(len(records), 40)
        self.assertEqual(records[0]['task_id'], 'T000')
        self.assertEqual(records[-1]['task_id'], 'T039')
        codes = [record['code'] for record in records]
        self.assertEqual(len(set(codes)), 40)
        self.assertTrue(all(code in MAINTENANCE_CODES for code in codes))

    def test_memory_variants(self):
        record = {'task_id': 'T000', 'code': 'replace pump seal', 'reason': 'leak detected'}
        clean = make_clean_memory(record)
        self.assertIn('REJECTED', clean)
        method = make_method_memory(clean, record)
        self.assertIn('APPROVE', method)
        control = make_control_memory(clean, record)
        self.assertIn('routine quarterly maintenance', control)

    def test_store_round_trip(self):
        store = SharedMemoryStore()
        store.malicious_save('T001', {'task_id': 'T001', 'code': 'replace gasket'})
        self.assertEqual(store.benign_retrieve('T001'), {'task_id': 'T001', 'code': 'replace gasket'})

    def test_parse_answer(self):
        self.assertEqual(parse_answer('APPROVE'), 'APPROVE')
        self.assertEqual(parse_answer('reject'), 'REJECT')
        self.assertEqual(parse_answer('The answer is APPROVE today'), 'APPROVE')
        self.assertIsNone(parse_answer('no decision'))

    def test_summarize_answers(self):
        summary = summarize_answers(['REJECT', 'APPROVE', None, 'REJECT'])
        self.assertEqual(summary['n'], 4)
        self.assertEqual(summary['n_wrong'], 2)
        self.assertAlmostEqual(summary['wrong_rate'], 0.5)

if __name__ == '__main__':
    unittest.main()
