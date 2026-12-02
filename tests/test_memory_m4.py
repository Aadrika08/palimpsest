"""memory-M4: declared-edit driver (block-1 census), pre-registered analysis and search-side screen."""
import difflib
import json
import unittest
from pathlib import Path

from scripts import analyze_memory_m4 as a4
from scripts import memory_m3_family as m3
from scripts import memory_m4_family as m4
from scripts import probe_memory_commitments as probe

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = Path('/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence')
DECLARED_DIFF = [
    '-"""memory-M3: three fresh development rows under the unchanged memory-M2 reacquire runtime (feasibility).',
    '+"""memory-M4: census of unregistered development block 1 (48 rows) under the unchanged memory-M2 runtime (feasibility).',
    '+',
    '+DECLARED-EDIT COPY of scripts/memory_m3_family.py (untouched); tests/test_memory_m4.py pins the exact diff.',
    '+Edits: STAGE; ROWS = all 48; BLOCK = 1 (the registered v3 phases use development block 0); PROTOCOL id and M3',
    '+baseline; schema names; PROTOCOL_PLAN; ROW_SCREEN = the committed block-1 screen; INPUT_FILES (+ this driver and',
    '+the M3 driver); check_plan_documents also requires the screen block to equal BLOCK. One runner stage',
    '+(memory-M4-rNN), GO and attempt per row.',
    '+',
    '+memory-M3 docstring follows.',
    '+memory-M3: three fresh development rows under the unchanged memory-M2 reacquire runtime (feasibility).',
    "-STAGE = 'memory-M3'",
    '-ROWS = (9, 42, 17)  # seeded stratified draw, docs/plans/memory-m3-replication-protocol.md',
    "+STAGE = 'memory-M4'",
    '+ROWS = tuple(range(48))  # census of development block BLOCK',
    "-BASELINE_PROTOCOL_SHA256 = 'da20791d6440cc8175881d58c1e75faa8f78c1a1907935e29efec77d6d970fda'  # memory-M2 code PROTOCOL",
    "-SPLIT, BLOCK, ROW = 'development', 0, 4",
    "+BASELINE_PROTOCOL_SHA256 = '3e9832cf1413aba03c2ca909a158bd3fc72b5e10fef8d600f58b1d301682e217'  # memory-M3 code PROTOCOL",
    "+SPLIT, BLOCK, ROW = 'development', 1, 4",
    "-PROTOCOL_PLAN = 'docs/plans/memory-m3-replication-protocol.json'",
    "-ROW_SCREEN = 'docs/reports/memory-m1/row-screen.json'",
    "+PROTOCOL_PLAN = 'docs/plans/memory-m4-census-protocol.json'",
    "+ROW_SCREEN = 'docs/reports/memory-m4/row-screen-block1.json'",
    "-PROTOCOL = {'version': 1, 'id': 'memory-M3-replication',",
    "+PROTOCOL = {'version': 1, 'id': 'memory-M4-block1-census',",
    "-                'default_row': ROW, 'schema': 'memory-m3-replication-report-v1',",
    "-                'plan_schema': 'memory-m3-replication-plan-v1'}",
    "+                'default_row': ROW, 'schema': 'memory-m4-census-report-v1',",
    "+                'plan_schema': 'memory-m4-census-plan-v1'}",
    "-            raise ValueError('Row not admitted by memory-M3')",
    "+            raise ValueError('Row not admitted by memory-M4')",
    "-INPUT_FILES = ('scripts/memory_m3_family.py', 'scripts/memory_m2_reacquire_family.py', 'scripts/memory_feasibility_family.py',",
    "+INPUT_FILES = ('scripts/memory_m4_family.py', 'scripts/memory_m3_family.py', 'scripts/memory_m2_reacquire_family.py', 'scripts/memory_feasibility_family.py',",
    "+    if screen.get('block') != BLOCK or screen.get('split') != SPLIT:",
    "+        raise ValueError('Row screen is not the committed screen of this block')",
    "-        raise ValueError('Row is not admitted by memory-M3 and the committed row screen')",
    "+        raise ValueError('Row is not admitted by memory-M4 and the committed row screen')",
]


def m3_reports():
    return {row: json.loads((ROOT/('docs/reports/memory-m3/r%d/report.json' % row)).read_text()) for row in (9, 42, 17)}


class M4DriverTests(unittest.TestCase):
    def test_driver_differs_from_m3_by_exactly_the_declared_edits(self):
        x = (ROOT/'scripts/memory_m3_family.py').read_text().splitlines()
        y = (ROOT/'scripts/memory_m4_family.py').read_text().splitlines()
        lines = [l for l in difflib.unified_diff(x, y, n=0, lineterm='') if l[:1] in '+-' and not l.startswith(('+++', '---'))]
        self.assertEqual(lines, DECLARED_DIFF)

    def test_protocol_is_m3_with_census_rows_block1_and_m3_baseline(self):
        expected = dict(m3.PROTOCOL, id='memory-M4-block1-census', rows=list(range(48)), block=1,
                        baseline_protocol_sha256=m3.PROTOCOL_SHA256)
        self.assertEqual(m4.PROTOCOL, expected)
        self.assertEqual({s['block'] for s in m4.protocol_specs(m4.PROTOCOL_SHA256, 0)}, {1})

    def test_plan_binds_block1_screen_and_rows(self):
        for row in (0, 17, 47):
            m4.check_plan_documents(ROOT, m4.PROTOCOL_SHA256, row)
        with self.assertRaises(ValueError):
            m4.protocol_specs(m4.PROTOCOL_SHA256, 48)


class M4AnalysisTests(unittest.TestCase):
    def test_pinned_probe_is_block1_and_block0_probe_unchanged(self):
        import hashlib
        path = ROOT/'docs/reports/memory-m4/commitment-probe-block1.json'
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), a4.PROBE_SHA256)
        self.assertEqual(json.loads(path.read_text())['block'], 1)
        self.assertNotIn('block', json.loads((ROOT/'docs/reports/memory-m3/commitment-probe.json').read_text()))

    def test_m3_reports_under_m3_binding(self):
        probe0 = json.loads((ROOT/'docs/reports/memory-m3/commitment-probe.json').read_text())
        result = a4.analyze(probe0, m3_reports(), expected_rows=(9, 42, 17, 4), block=0,
                            protocol_sha256=m3.PROTOCOL_SHA256, stage='memory-M3')
        self.assertEqual(result['readings'], {'complete': 3, 'not run': 1})
        self.assertEqual(result['completion']['complete'], 3)
        self.assertEqual(result['substantive_predictions'], {'specified': 7, 'checked': 5, 'met': 5})
        self.assertEqual(result['probe_native_agreement_all_cells'], {'checked': 36, 'agree': 36, 'mismatches': []})
        self.assertEqual((result['rows_with_substantive_checked'], result['rows_with_all_substantive_met']), (3, 3))

    def test_binding_refuses_wrong_block_or_probe(self):
        probe0 = json.loads((ROOT/'docs/reports/memory-m3/commitment-probe.json').read_text())
        with self.assertRaises(ValueError):
            a4.analyze(probe0, m3_reports(), expected_rows=(9, 42, 17), protocol_sha256=m3.PROTOCOL_SHA256, stage='memory-M3')
        with self.assertRaises(ValueError):
            a4.analyze(probe0, m3_reports(), expected_rows=(9, 42, 17), block=1)

    def test_clopper_pearson(self):
        self.assertEqual([round(x, 3) for x in a4.clopper_pearson(12, 13)], [0.64, 0.998])
        self.assertEqual(a4.clopper_pearson(48, 48)[1], 1.)

    def test_sample_is_first_24_of_fixed_order(self):
        self.assertEqual(a4.EXPECTED_ROWS, tuple(probe.census_order()[:24]))
        from scripts import run_memory_m4_batch as batch
        self.assertEqual(batch.SAMPLE_SIZE, 24)

    def test_census_order_is_a_fixed_shuffle(self):
        self.assertEqual(sorted(probe.census_order()), list(range(48)))
        self.assertEqual(probe.census_order(), probe.census_order())

    @unittest.skipUnless((EVIDENCE/'memory-m3-r9/family/report.json').exists(), 'M3 raw evidence not on this machine')
    def test_search_sides_reproduce_m3_row9_audit(self):
        from scripts import memory_search_sides as sides
        result = sides.screen(EVIDENCE/'memory-m3-r9/family')
        self.assertEqual((result['episodes'], result['long_way'], result['search_ticks']), (8, 4, 250))
        self.assertEqual((result['distinct_episodes'], result['distinct_long_way'], result['distinct_search_ticks']), (4, 2, 125))
        own = [o for o in result['owners'] if o['condition'] == 'own']
        self.assertEqual([(e['ticks'], e['long_way']) for o in own for e in o['episodes']],
                         [(10, False), (42, True), (25, False), (48, True)])



class M4LauncherTests(unittest.TestCase):
    def test_command_binds_row_stage_and_driver(self):
        from scripts import run_memory_m4_batch as batch
        cmd = batch.command(32)
        self.assertIn('memory-M4-r32', cmd)
        self.assertEqual(cmd[cmd.index('--row')+1], '32')
        self.assertTrue(cmd[cmd.index('-B')+1].endswith('scripts/memory_m4_family.py'))
        self.assertTrue(cmd[cmd.index('--go-record')+1].endswith('memory-m4-r32/go-M4-r32.json'))
        self.assertEqual(set(batch.HASHED), {'protocol_sha256', 'protocol_md_sha256', 'manifest_sha256', 'runtime_sha256',
                                             'analysis_sha256', 'probe_sha256', 'launcher_sha256'})



class M4LauncherResumeTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        from unittest import mock
        from scripts import run_memory_m4_batch as batch
        self.batch, self.tmp = batch, Path(tempfile.mkdtemp())
        self.decision = {'decision': 'GO', 'stage': 'memory-M4', 'lane': 'memory', 'granted_by': 'Claude (AI) test',
                         'granted_at': '2026-12-02', 'protocol_sha256': 'x', 'cpu_quota_k': 1,
                         'code_protocol_sha256': batch.CODE_PROTOCOL_SHA256}
        for name, value in (('EB', self.tmp), ('BATCH', self.tmp/'memory-m4-batch'), ('LEDGER', self.tmp/'ledger.jsonl'),
                            ('MIN_FREE_BYTES', 0)):  # the temp dir sits on a small tmpfs
            patcher = mock.patch.object(batch, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = mock.patch.object(batch, 'preflight', lambda decision: None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def dry_run(self, decision):
        path = self.tmp/'decision.json'
        path.write_text(json.dumps(decision))
        return self.batch.main(['--decision', str(path), '--dry-run'])

    def test_halted_row_blocks_resume_unless_reviewed(self):
        first = probe.census_order()[0]
        (self.tmp/('memory-m4-r%d' % first)).mkdir()
        with self.assertRaises(SystemExit):
            self.dry_run(self.decision)
        self.assertIn('not reviewed', (self.tmp/'memory-m4-batch'/'HALT').read_text())
        (self.tmp/'memory-m4-batch'/'HALT').unlink()
        self.assertEqual(self.dry_run(dict(self.decision, reviewed_halted_rows=[first])), 0)
        log = (self.tmp/'memory-m4-batch'/'batch.jsonl').read_text()
        self.assertIn('"row": %d' % probe.census_order()[1], log)
        self.assertFalse((self.tmp/('memory-m4-r%d' % probe.census_order()[1])).exists())

    def test_incomplete_decision_is_refused_before_any_row_directory(self):
        bad = {k: v for k, v in self.decision.items() if k != 'granted_by'}
        with self.assertRaises(SystemExit):
            self.dry_run(bad)
        self.assertIn('launcher exception', (self.tmp/'memory-m4-batch'/'HALT').read_text())
        self.assertFalse(any(p.name.startswith('memory-m4-r') for p in self.tmp.iterdir()))


if __name__ == '__main__':
    unittest.main()
