"""memory-M3 analysis on real data: memory-M2 (row 4) and memory-M1 (row 4) against the committed probe."""
import copy
import hashlib
import json
import unittest
from pathlib import Path

from scripts import analyze_memory_m3 as a
from scripts import probe_memory_commitments as probe

ROOT = Path(__file__).resolve().parents[1]
PROBE_PATH = ROOT/'docs/reports/memory-m3/commitment-probe.json'
PROBE = json.loads(PROBE_PATH.read_text())
M1 = json.loads((ROOT/'docs/reports/memory-m1/report.json').read_text())
M2 = json.loads((ROOT/'docs/reports/memory-m2/report.json').read_text())
M1_BIND = {'expected_rows': (4,), 'protocol_sha256': M1['protocol_sha256'], 'stage': 'memory-M1'}
M2_BIND = {'expected_rows': (4,), 'protocol_sha256': M2['protocol_sha256'], 'stage': 'memory-M2'}


def patch(report, kind, condition, **values):
    next(r for r in report['owners'] if r['kind'] == kind and r['condition'] == condition).update(values)


def row4(report, bind=M2_BIND):
    return a.analyze(PROBE, {4: report}, **bind)


class AnalyzeM3Tests(unittest.TestCase):
    def test_probe_pin_and_draw_reproduce(self):
        self.assertEqual(hashlib.sha256(PROBE_PATH.read_bytes()).hexdigest(), a.PROBE_SHA256)
        self.assertEqual(probe.draw_rows(PROBE), list(a.EXPECTED_ROWS))

    def test_m2_row4_meets_probe_predictions(self):
        result = row4(M2)
        row = result['rows'][0]
        self.assertEqual(row['reading'], 'complete')
        self.assertEqual(row['change_predictions']['own_minus_no_u'],
                         {'predicted': '<0', 'observed': -315, 'checked': True, 'met': True, 'role': 'substantive'})
        self.assertEqual(result['substantive_predictions'], {'specified': 2, 'checked': 2, 'met': 2})
        self.assertEqual(sorted(row['reacquire']), ['change/own', 'change/sham', 'null/own', 'null/sham'])

    def test_m1_row4_is_incomplete_and_unchecked(self):
        row = row4(M1, M1_BIND)['rows'][0]
        self.assertEqual(row['reading'], 'incomplete: descriptive only')
        self.assertFalse(any(p['checked'] for p in row['change_predictions'].values()))

    def test_infrastructure_stop_reads_incomplete_not_controls_failed(self):
        report = copy.deepcopy(M2)
        report.update(status='infrastructure_failure', infrastructure_stop={'owner': 'change/own'},
                      unattempted=['null/sham', 'no-event/sham'])
        for row in report['owners']:
            if row['condition'] == 'sham':
                row.update(status='unattempted', trace_digest=None)
        self.assertEqual(row4(report)['rows'][0]['reading'], 'incomplete: stopped/unattempted')

    def test_probe_native_mismatch_blocks_checks(self):
        report = copy.deepcopy(M2)
        no_u = next(r for r in report['owners'] if r['kind'] == 'change' and r['condition'] == 'no-U')
        own = next(r for r in report['owners'] if r['kind'] == 'change' and r['condition'] == 'own')
        no_u['route_commits'] = copy.deepcopy(own['route_commits'])
        result = row4(report)
        self.assertEqual(result['rows'][0]['reading'], 'probe/native mismatch: not interpreted')
        self.assertEqual(result['substantive_predictions']['checked'], 0)

    def test_control_failures_block_checks(self):
        for kind, condition in (('no-event', 'swapped'), ('null', 'sham')):
            report = copy.deepcopy(M2)
            patch(report, kind, condition, trace_digest='different')
            self.assertEqual(row4(report)['rows'][0]['reading'], 'controls-failed: not interpreted')

    def test_wrong_sign_is_not_met(self):
        report = copy.deepcopy(M2)
        patch(report, 'change', 'own', capped_ticks=600)
        patch(report, 'change', 'sham', capped_ticks=600)
        self.assertFalse(row4(report)['rows'][0]['change_predictions']['own_minus_no_u']['met'])

    def test_binding_refuses_mislabelled_or_unexpected_reports(self):
        with self.assertRaises(ValueError):
            a.analyze(PROBE, {17: M2}, expected_rows=(17,), protocol_sha256=M2['protocol_sha256'], stage='memory-M2')
        with self.assertRaises(ValueError):
            a.analyze(PROBE, {4: M2})  # default binding: M3 protocol/stage/rows

    def test_missing_rows_are_not_run_against_denominator(self):
        result = a.analyze(PROBE, {})
        self.assertEqual([r['reading'] for r in result['rows']], ['not run']*3)
        self.assertEqual(result['substantive_predictions'], {'specified': 5, 'checked': 0, 'met': 0})

    def test_predicted_signs_for_selected_rows(self):
        rows = {r['row']: r for r in PROBE['rows']}
        signs = {row: {x: a.predicted_sign(rows[row]['commitments']['change'], x) for x in ('no-U', 'swapped')}
                 for row in (9, 42, 17)}
        self.assertEqual(signs, {9: {'no-U': '<0', 'swapped': '<0'}, 42: {'no-U': '<0', 'swapped': '<0'},
                                 17: {'no-U': '0', 'swapped': '<0'}})


if __name__ == '__main__':
    unittest.main()
