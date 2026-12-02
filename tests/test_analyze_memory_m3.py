"""memory-M3 analysis on real data: memory-M2 (row 4) and memory-M1 (row 4) against the committed probe."""
import copy
import json
import unittest
from pathlib import Path

from scripts import analyze_memory_m3 as a

ROOT = Path(__file__).resolve().parents[1]
PROBE = json.loads((ROOT/'docs/reports/memory-m3/commitment-probe.json').read_text())
M1 = json.loads((ROOT/'docs/reports/memory-m1/report.json').read_text())
M2 = json.loads((ROOT/'docs/reports/memory-m2/report.json').read_text())


def patch(report, kind, condition, **values):
    next(r for r in report['owners'] if r['kind'] == kind and r['condition'] == condition).update(values)


class AnalyzeM3Tests(unittest.TestCase):
    def test_m2_row4_meets_probe_predictions(self):
        result = a.analyze(PROBE, {4: M2})
        row = result['rows'][0]
        self.assertTrue(row['controls']['passed'])
        self.assertTrue(row['complete'])
        self.assertEqual(row['change_predictions']['own_minus_no_u'], {'predicted': '<0', 'observed': -315, 'checked': True, 'met': True})
        self.assertEqual(row['reading'], 'complete: predictions all met')
        self.assertEqual((result['predictions_checked'], result['predictions_met']), (2, 2))
        self.assertEqual(sorted(row['reacquire']), ['change/own', 'change/sham', 'null/own', 'null/sham'])

    def test_m1_row4_is_incomplete_and_unchecked(self):
        row = a.analyze(PROBE, {4: M1})['rows'][0]
        self.assertEqual(row['reading'], 'incomplete: descriptive only')
        self.assertFalse(any(p['checked'] for p in row['change_predictions'].values()))
        self.assertEqual(sorted(row['failures']), ['change/own', 'change/sham', 'null/own', 'null/sham'])

    def test_control_failures_block_checks(self):
        for kind, condition in (('no-event', 'swapped'), ('null', 'sham')):
            report = copy.deepcopy(M2)
            patch(report, kind, condition, trace_digest='different')
            row = a.analyze(PROBE, {4: report})['rows'][0]
            self.assertEqual(row['reading'], 'controls-failed: not interpreted')

    def test_wrong_sign_is_not_met(self):
        report = copy.deepcopy(M2)
        patch(report, 'change', 'own', capped_ticks=600)
        patch(report, 'change', 'sham', capped_ticks=600)
        row = a.analyze(PROBE, {4: report})['rows'][0]
        self.assertFalse(row['change_predictions']['own_minus_no_u']['met'])
        self.assertEqual(row['reading'], 'complete: predictions not all met')

    def test_predicted_signs_for_selected_rows(self):
        rows = {r['row']: r for r in PROBE['rows']}
        signs = {row: {x: a.predicted_sign(rows[row]['commitments']['change'], x) for x in ('no-U', 'swapped')}
                 for row in (9, 42, 17)}
        self.assertEqual(signs, {9: {'no-U': '<0', 'swapped': '<0'}, 42: {'no-U': '<0', 'swapped': '<0'},
                                 17: {'no-U': '0', 'swapped': '<0'}})


if __name__ == '__main__':
    unittest.main()
