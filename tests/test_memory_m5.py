"""memory-M5: declared-edit driver and launcher, exact replay screen, and pre-registered analysis."""
import difflib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import analyze_memory_m4 as a4
from scripts import analyze_memory_m5 as a5
from scripts import memory_m4_family as m4
from scripts import memory_m5_family as m5

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = Path('/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence')
DRIVER_DIFF = [
    '-"""memory-M4: census of unregistered development block 1 (48 rows) under the unchanged memory-M2 runtime (feasibility).',
    '+"""memory-M5: block-1 rows 12, 20, 22 and 40 rerun under the exit-orbit escape runtime (feasibility).',
    '+',
    '+DECLARED-EDIT COPY of scripts/memory_m4_family.py (untouched); tests/test_memory_m5.py pins the exact diff.',
    '+Edits: STAGE; ROWS = the four rows the exact replay screen says diverge; MEMORY_RUNTIME = v2-reacquire-escape-v1;',
    '+PROTOCOL id and memory-M4 baseline; schema names; PROTOCOL_PLAN; INPUT_FILES (+ this driver, the M4 driver and the',
    '+escape runtime); replay_memory_audit replays packets with memory_decision_escape; the audit result and the owner',
    '+summary also carry memory_escape entries. One runner stage (memory-M5-rNN), GO and attempt per row.',
    '+',
    '+memory-M4 docstring follows.',
    '+memory-M4: census of unregistered development block 1 (48 rows) under the unchanged memory-M2 runtime (feasibility).',
    "-STAGE = 'memory-M4'",
    '-ROWS = tuple(range(48))  # census of development block BLOCK',
    "-MEMORY_RUNTIME = 'v2-reacquire-v1'",
    "-BASELINE_PROTOCOL_SHA256 = '3e9832cf1413aba03c2ca909a158bd3fc72b5e10fef8d600f58b1d301682e217'  # memory-M3 code PROTOCOL",
    "+STAGE = 'memory-M5'",
    '+ROWS = (12, 20, 22, 40)  # every block-1 row with an owner the exact replay screen says diverges',
    "+MEMORY_RUNTIME = 'v2-reacquire-escape-v1'",
    "+BASELINE_PROTOCOL_SHA256 = 'e0e73aa5756dfb0a11f54fd856fd0fa1f33ecc779aebb0fe791bd8dc65420b36'  # memory-M4 code PROTOCOL",
    "-PROTOCOL_PLAN = 'docs/plans/memory-m4-census-protocol.json'",
    "+PROTOCOL_PLAN = 'docs/plans/memory-m5-exit-orbit-protocol.json'",
    "-PROTOCOL = {'version': 1, 'id': 'memory-M4-block1-census',",
    "+PROTOCOL = {'version': 1, 'id': 'memory-M5-exit-orbit-escape',",
    "-                'default_row': ROW, 'schema': 'memory-m4-census-report-v1',",
    "-                'plan_schema': 'memory-m4-census-plan-v1'}",
    "+                'default_row': ROW, 'schema': 'memory-m5-escape-report-v1',",
    "+                'plan_schema': 'memory-m5-escape-plan-v1'}",
    "-            raise ValueError('Row not admitted by memory-M4')",
    "+            raise ValueError('Row not admitted by memory-M5')",
    '-    from palimpsest import memory_decision_reacquire as memory_decision',
    '+    from palimpsest import memory_decision_escape as memory_decision',
    "+    escapes = [d for d in details if d['kind'] == 'memory_escape']",
    "+        'escape': {'ticks': len(escapes), 'starts': sorted({d['started_tick'] for d in escapes}),",
    "+            'targets': sorted({d['landmark_id'] for d in escapes}), 'sides': sorted({d['side'] for d in escapes})},",
    "-        'reacquire': result.get('reacquire'), 'supervisor_failure_reason': result.get('supervisor_failure_reason'),",
    "+        'reacquire': result.get('reacquire'), 'escape': result.get('escape'), 'supervisor_failure_reason': result.get('supervisor_failure_reason'),",
    "-INPUT_FILES = ('scripts/memory_m4_family.py', 'scripts/memory_m3_family.py', 'scripts/memory_m2_reacquire_family.py', 'scripts/memory_feasibility_family.py',",
    "-    'src/palimpsest/memory_decision_reacquire.py', 'scripts/memory_decision_pilot.py',",
    "+INPUT_FILES = ('scripts/memory_m5_family.py', 'scripts/memory_m4_family.py', 'scripts/memory_m3_family.py', 'scripts/memory_m2_reacquire_family.py', 'scripts/memory_feasibility_family.py',",
    "+    'src/palimpsest/memory_decision_reacquire.py', 'src/palimpsest/memory_decision_escape.py', 'scripts/memory_decision_pilot.py',",
    "-        raise ValueError('Row is not admitted by memory-M4 and the committed row screen')",
    "+        raise ValueError('Row is not admitted by memory-M5 and the committed row screen')",
]
LAUNCHER_DIFF = [
    '-"""memory-M4b batch launcher: the remaining 24 block-1 rows (census_order()[24:48]), in order, once each.',
    '+"""memory-M5 batch launcher: block-1 rows 12, 20, 22 and 40 under the exit-orbit escape runtime, once each.',
    '+',
    '+DECLARED-EDIT COPY of scripts/run_memory_m4b_batch.py (untouched); tests/test_memory_m5.py pins the exact diff.',
    '+Edits: ROWS = (12, 20, 22, 40), the rows the exact replay screen (docs/reports/memory-m5/escape-screen.json) says',
    '+diverge; stage memory-M5-rNN, evidence memory-m5-rNN, batch dir memory-m5-batch, decision stage memory-M5; HASHED',
    '+paths of the M5 protocol, manifest, escape runtime, analysis and launcher; driver scripts/memory_m5_family.py and its',
    '+code protocol; preflight also requires the upstream/fly-gym submodule initialised and clean at UPSTREAM_PIN. The',
    '+host stop rules of memory-M4b are kept unchanged.',
    '+',
    '+    python scripts/run_memory_m5_batch.py --decision EVIDENCE/memory-m5-batch/go-decision.json [--dry-run]',
    '+',
    '+memory-M4b docstring follows.',
    '+memory-M4b batch launcher: the remaining 24 block-1 rows (census_order()[24:48]), in order, once each.',
    "-BATCH = EB/'memory-m4b-batch'",
    '-ROWS = tuple(census_order()[24:48])  # the rows memory-M4 did not run (protocol: memory-m4b)',
    "+BATCH = EB/'memory-m5-batch'",
    '+ROWS = (12, 20, 22, 40)  # the rows the exact replay screen says diverge (protocol: memory-m5)',
    "-HASHED = {'protocol_sha256': 'docs/plans/memory-m4b-census-completion-protocol.json',",
    "-          'protocol_md_sha256': 'docs/plans/memory-m4b-census-completion-protocol.md',",
    "-          'manifest_sha256': 'docs/reports/memory-m4b/MANIFEST.md',",
    "-          'runtime_sha256': 'src/palimpsest/memory_decision_reacquire.py',",
    "-          'analysis_sha256': 'scripts/analyze_memory_m4b.py',",
    "+HASHED = {'protocol_sha256': 'docs/plans/memory-m5-exit-orbit-protocol.json',",
    "+          'protocol_md_sha256': 'docs/plans/memory-m5-exit-orbit-protocol.md',",
    "+          'manifest_sha256': 'docs/reports/memory-m5/MANIFEST.md',",
    "+          'runtime_sha256': 'src/palimpsest/memory_decision_escape.py',",
    "+          'analysis_sha256': 'scripts/analyze_memory_m5.py',",
    "-          'launcher_sha256': 'scripts/run_memory_m4b_batch.py'}",
    "+          'launcher_sha256': 'scripts/run_memory_m5_batch.py'}",
    "-CODE_PROTOCOL_SHA256 = 'e0e73aa5756dfb0a11f54fd856fd0fa1f33ecc779aebb0fe791bd8dc65420b36'",
    "+UPSTREAM_PIN = '8d964599119b420de67ee259434d273651a1a76d'  # palimpsest.assets.UPSTREAM_COMMIT",
    "+CODE_PROTOCOL_SHA256 = '19c3ac2f2f0eea17303f08e785f6753f7a162ad112b05c83ec2c632cb4e68879'",
    "-        raise ValueError('Row %r is not a memory-M4b row' % row)",
    "+        raise ValueError('Row %r is not a memory-M5 row' % row)",
    "-    go.update(stage='memory-M4b-r%d' % row, row=row,",
    "+    go.update(stage='memory-M5-r%d' % row, row=row,",
    "-        run_research_stage.load_go(str(tmp), 'memory', 'memory-M4b-r%d' % row)",
    "+        run_research_stage.load_go(str(tmp), 'memory', 'memory-M5-r%d' % row)",
    "-        raise ValueError('GO record fields do not bind memory/M4 code protocol/k=1/row')",
    "+        raise ValueError('GO record fields do not bind memory/M5 code protocol/k=1/row')",
    "-    manifest = (W/'docs/reports/memory-m4b/MANIFEST.md').read_text()",
    "+    fly_dir = W/'upstream/fly-gym'",
    "+    fly = (subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=fly_dir, text=True).strip()",
    "+           if (fly_dir/'.git').exists() else None)  # an uninitialised submodule is invisible to git status",
    "+    if fly != UPSTREAM_PIN or subprocess.check_output(['git', 'status', '--porcelain'], cwd=fly_dir, text=True).strip():",
    "+        halt('upstream fly-gym not initialised and clean at its pin', head=fly)",
    "+    manifest = (W/'docs/reports/memory-m5/MANIFEST.md').read_text()",
    "-    path = EB/('memory-m4b-r%d' % row)/'receipt/receipt.json'",
    "+    path = EB/('memory-m5-r%d' % row)/'receipt/receipt.json'",
    "-    charged = [r for r in ledger_rows('memory-M4b-r%d' % row) if r.get('event') == 'charged']",
    "+    charged = [r for r in ledger_rows('memory-M5-r%d' % row) if r.get('event') == 'charged']",
    "-    report = json.loads((EB/('memory-m4b-r%d' % row)/'family/report.json').read_text())",
    "+    report = json.loads((EB/('memory-m5-r%d' % row)/'family/report.json').read_text())",
    "-    charged = [r for r in ledger_rows('memory-M4b-r%d' % row) if r.get('event') == 'charged']",
    "+    charged = [r for r in ledger_rows('memory-M5-r%d' % row) if r.get('event') == 'charged']",
    "-    E = EB/('memory-m4b-r%d' % row)",
    "-    return [PY, str(W/'scripts/run_research_stage.py'), '--lane', 'memory', '--stage', 'memory-M4b-r%d' % row,",
    "+    E = EB/('memory-m5-r%d' % row)",
    "+    return [PY, str(W/'scripts/run_research_stage.py'), '--lane', 'memory', '--stage', 'memory-M5-r%d' % row,",
    "-            '--go-record', str(E/('go-M4b-r%d.json' % row)), '--receipt-dir', str(E/'receipt'), '--',",
    "+            '--go-record', str(E/('go-M5-r%d.json' % row)), '--receipt-dir', str(E/'receipt'), '--',",
    "-            'PYTHONPATH=%s/src:%s/scripts' % (W, W), PY, '-B', str(W/'scripts/memory_m4_family.py'),",
    "+            'PYTHONPATH=%s/src:%s/scripts' % (W, W), PY, '-B', str(W/'scripts/memory_m5_family.py'),",
    "-    if decision.get('decision') != 'GO' or decision.get('stage') != 'memory-M4b':",
    "-        raise SystemExit('Not a memory-M4b GO decision')",
    "+    if decision.get('decision') != 'GO' or decision.get('stage') != 'memory-M5':",
    "+        raise SystemExit('Not a memory-M5 GO decision')",
    "-        E = EB/('memory-m4b-r%d' % row)",
    "+        E = EB/('memory-m5-r%d' % row)",
    "-        if ledger_rows('memory-M4b-r%d' % row):",
    "+        if ledger_rows('memory-M5-r%d' % row):",
    "-        (E/('go-M4b-r%d.json' % row)).write_text(json.dumps(go, indent=1)+'\\n')",
    "+        (E/('go-M5-r%d.json' % row)).write_text(json.dumps(go, indent=1)+'\\n')",
    "-            raise SystemExit('Another memory-M4b launcher holds the lock')",
    "+            raise SystemExit('Another memory-M5 launcher holds the lock')",
]


def diff(a, b):
    x = (ROOT/a).read_text().splitlines()
    y = (ROOT/b).read_text().splitlines()
    return [l for l in difflib.unified_diff(x, y, n=0, lineterm='') if l[:1] in '+-' and not l.startswith(('+++', '---'))]


class M5CodeTests(unittest.TestCase):
    def test_driver_differs_from_m4_by_exactly_the_declared_edits(self):
        self.assertEqual(diff('scripts/memory_m4_family.py', 'scripts/memory_m5_family.py'), DRIVER_DIFF)

    def test_launcher_differs_from_m4b_by_exactly_the_declared_edits(self):
        self.assertEqual(diff('scripts/run_memory_m4b_batch.py', 'scripts/run_memory_m5_batch.py'), LAUNCHER_DIFF)

    def test_protocol_is_m4_with_escape_runtime_rows_and_m4_baseline(self):
        expected = dict(m4.PROTOCOL, id='memory-M5-exit-orbit-escape', rows=[12, 20, 22, 40],
                        memory_runtime='v2-reacquire-escape-v1', baseline_protocol_sha256=m4.PROTOCOL_SHA256)
        self.assertEqual(m5.PROTOCOL, expected)
        self.assertIn('src/palimpsest/memory_decision_escape.py', m5.INPUT_FILES)

    def test_launcher_rows_stage_and_driver(self):
        from scripts import run_memory_m5_batch as batch
        self.assertEqual(batch.ROWS, (12, 20, 22, 40))
        self.assertEqual(batch.CODE_PROTOCOL_SHA256, m5.PROTOCOL_SHA256)
        cmd = batch.command(22)
        self.assertIn('memory-M5-r22', cmd)
        self.assertTrue(cmd[cmd.index('-B')+1].endswith('scripts/memory_m5_family.py'))
        with self.assertRaises(ValueError):
            batch.row_go({}, Path(__file__), 4)

    def test_launcher_pins_the_upstream_commit(self):
        from palimpsest.assets import UPSTREAM_COMMIT
        from scripts import run_memory_m5_batch as batch
        self.assertEqual(batch.UPSTREAM_PIN, UPSTREAM_COMMIT)

    def test_unattempted_owner_has_no_recording(self):
        self.assertEqual(a5.first_escape_tick('/nonexistent', None), 'no recording')
        self.assertEqual(a5.first_escape_tick('/nonexistent', 'run'), 'no recording')

    def test_committed_screen_names_the_m5_rows(self):
        screen = json.loads((ROOT/'docs/reports/memory-m5/escape-screen.json').read_text())
        self.assertEqual(screen['diverging_rows'], [12, 20, 22, 40])
        self.assertEqual(screen['owners_screened'], 720)
        self.assertEqual(set(screen['replay_check']), {'bridge_exact', 'reacquire_exact'})
        self.assertLess(screen['onset_leg_age_max_below_threshold'], 125)
        self.assertGreaterEqual(screen['onset_leg_age_min_at_or_above_threshold'], 125)


@unittest.skipUnless((EVIDENCE/'memory-m4b-r40/family/report.json').exists(), 'M4/M4b raw evidence not on this machine')
class M5EvidenceTests(unittest.TestCase):
    def test_screen_reproduces_committed_json(self):
        from scripts import screen_memory_m5 as screen
        committed = json.loads((ROOT/'docs/reports/memory-m5/escape-screen.json').read_text())
        self.assertEqual(screen.screen(EVIDENCE), committed)

    def test_analysis_on_unchanged_runs_reads_not_supported(self):
        """With the M4/M4b runs standing in for M5 (no escape anywhere), S and C must fail and I must hold."""
        probe = json.loads((ROOT/'docs/reports/memory-m4/commitment-probe-block1.json').read_text())
        screen = json.loads((ROOT/'docs/reports/memory-m5/escape-screen.json').read_text())
        with tempfile.TemporaryDirectory() as tmp:
            for row, prefix in a5.BASE_PREFIX.items():
                os.symlink(EVIDENCE/('%s-r%d' % (prefix, row)), Path(tmp)/('memory-m5-r%d' % row))
                os.symlink(EVIDENCE/('%s-r%d' % (prefix, row)), Path(tmp)/('%s-r%d' % (prefix, row)))
            with mock.patch.object(a5.m5, 'PROTOCOL_SHA256', a4.EXPECTED_PROTOCOL_SHA256), \
                    mock.patch.object(a5.m5, 'STAGE', a4.EXPECTED_STAGE):
                result = a5.analyze(probe, screen, tmp)
        # No escape anywhere: S fails (the premise), so the verdict is inconclusive; P cannot be all six (rows 12, 22).
        self.assertEqual(result['support'], {'S': False, 'I': True, 'C': False, 'P': False})
        self.assertEqual(result['verdict'], 'inconclusive')
        self.assertEqual(result['readings'], {12: 'incomplete: descriptive only', 20: 'complete',
                                              22: 'incomplete: descriptive only', 40: 'complete'})


if __name__ == '__main__':
    unittest.main()
