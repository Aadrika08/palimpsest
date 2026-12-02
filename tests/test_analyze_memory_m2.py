"""memory-M2 pre-registered analysis on the real memory-M1 report (synthetic M2 variants)."""
import copy
import json
import unittest
from pathlib import Path

from scripts import analyze_memory_m2 as a

M1 = json.loads((Path(__file__).resolve().parents[1]/'docs/reports/memory-m1/report.json').read_text())


def m2_like_m1():
    report = copy.deepcopy(M1)
    for row in report['owners']:
        row['reacquire'] = {'ticks': 0}
    return report


def patch(report, kind, condition, **values):
    row = next(r for r in report['owners'] if r['kind'] == kind and r['condition'] == condition)
    row.update(values)


class AnalyzeM2Tests(unittest.TestCase):
    def test_m1_replayed_as_m2_is_control_clean_and_reacquire_insufficient(self):
        result = a.analyze(M1, m2_like_m1())
        self.assertTrue(result['c1']['passed'])
        self.assertTrue(result['g_sham']['passed'])
        self.assertEqual(result['reading'], 'R-a: reacquire insufficient')
        self.assertEqual(result['contrasts_descriptive']['family_mean']['own_minus_no_u'], 354)

    def test_own_and_sham_reaching_goal_is_r_b_with_contrasts(self):
        report = m2_like_m1()
        for kind in ('change', 'null'):
            for condition in ('own', 'sham'):
                patch(report, kind, condition, goal=True, capped_ticks=300, continuation_ticks=300, reacquire={'ticks': 4})
        result = a.analyze(M1, report)
        self.assertEqual(result['reading'], 'R-b: memory contrast measured')
        self.assertEqual(result['contrasts_descriptive']['per_kind']['change']['own_minus_no_u'], 300-534)
        self.assertEqual(result['contrasts_descriptive']['per_kind']['null']['own_minus_swapped'], 300-204)

    def test_any_control_owner_change_fails_c1(self):
        for change in ({'path_length_m': 1.0}, {'reacquire': {'ticks': 1}}, {'reacquire': None}):
            report = m2_like_m1()
            patch(report, 'change', 'no-U', **change)
            result = a.analyze(M1, report)
            self.assertFalse(result['c1']['passed'], change)
            self.assertTrue(result['reading'].startswith('C1-failed'))
        report = m2_like_m1()
        patch(report, 'null', 'acquisition', acquisition_ticks=1)
        self.assertFalse(a.analyze(M1, report)['c1']['passed'])

    def test_sham_divergence_blocks_readings(self):
        report = m2_like_m1()
        patch(report, 'null', 'sham', trace_digest='x')
        self.assertEqual(a.analyze(M1, report)['reading'], 'G-sham-failed: contrasts not interpreted')


if __name__ == '__main__':
    unittest.main()
