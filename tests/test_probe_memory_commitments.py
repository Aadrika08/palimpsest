"""The 48-row commitment probe reproduces row 4's known first commitments (memory-M1/M2)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ProbeTests(unittest.TestCase):
    def test_published_probe_has_row4_avoid_pattern_and_balanced_strata(self):
        data = json.loads((ROOT/'docs/reports/memory-m3/commitment-probe.json').read_text())
        row4 = data['rows'][4]
        self.assertEqual(row4['change_pattern'], 'avoid')
        self.assertTrue(row4['commitments']['change']['no-U']['closure'])
        self.assertFalse(row4['commitments']['change']['own']['closure'])
        self.assertEqual(sum(data['summary'].values()), 48)
        self.assertFalse(data['native_work'])

    def test_probe_function_matches_published_row4(self):
        from scripts import probe_memory_commitments as probe, memory_m2_reacquire_family as driver
        from palimpsest.memory_decision_world import make_family_case
        histories = driver.load_histories(ROOT)
        case = make_family_case('development', 0, 4, 'change')
        live = driver.symbolic_commitments(case, driver.mapped_histories(case['regime'], histories))
        data = json.loads((ROOT/'docs/reports/memory-m3/commitment-probe.json').read_text())
        self.assertEqual({c: v['route_id'] for c, v in live.items()},
                         {c: v['route_id'] for c, v in data['rows'][4]['commitments']['change'].items()})


if __name__ == '__main__':
    unittest.main()
