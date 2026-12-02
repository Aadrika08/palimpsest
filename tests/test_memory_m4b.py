"""memory-M4b: declared-edit launcher (remaining 24 block-1 rows, host stop rules) and pre-registered analysis."""
import difflib
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import analyze_memory_m4b as a4b
from scripts import probe_memory_commitments as probe
from scripts import run_memory_m4b_batch as batch

ROOT = Path(__file__).resolve().parents[1]
DECLARED_DIFF = [
    '-"""memory-M4 batch launcher: one runner stage per block-1 row, in the pre-registered order, once each.',
    '+"""memory-M4b batch launcher: the remaining 24 block-1 rows (census_order()[24:48]), in order, once each.',
    '+',
    '+DECLARED-EDIT COPY of scripts/run_memory_m4_batch.py (untouched); tests/test_memory_m4b.py pins the exact diff.',
    '+Edits: ROWS = census_order()[24:48] (the first 24 rows, run by memory-M4, are refused); stage memory-M4b-rNN,',
    '+evidence memory-m4b-rNN, batch dir memory-m4b-batch, decision stage memory-M4b; HASHED paths of the M4b protocol,',
    '+manifest (whose pins preflight checks), analysis and launcher; host stop rules: HALT before a row unless on AC power, and HALT after a row whose',
    '+charged CPU per recorded tick exceeds MAX_CPU_MS_PER_TICK (the slow host regime of memory-M4).',
    '+',
    '+    python scripts/run_memory_m4b_batch.py --decision EVIDENCE/memory-m4b-batch/go-decision.json [--dry-run]',
    '+',
    '+memory-M4 docstring follows.',
    '+memory-M4 batch launcher: one runner stage per block-1 row, in the pre-registered order, once each.',
    "-BATCH = EB/'memory-m4-batch'",
    '-SAMPLE_SIZE = 24  # disk: about 1.2 GiB per row, 44 GiB free, driver floor 10 GiB (pre-registered)',
    "-HASHED = {'protocol_sha256': 'docs/plans/memory-m4-census-protocol.json',",
    "-          'protocol_md_sha256': 'docs/plans/memory-m4-census-protocol.md',",
    "-          'manifest_sha256': 'docs/reports/memory-m4/MANIFEST.md',",
    "+BATCH = EB/'memory-m4b-batch'",
    '+ROWS = tuple(census_order()[24:48])  # the rows memory-M4 did not run (protocol: memory-m4b)',
    "+AC_ONLINE = Path('/sys/class/power_supply/ACAD/online')",
    '+MAX_CPU_MS_PER_TICK = 60.0  # memory-M4, per owner tick: 39.6-45.3 ms (fast regime), 71.7-84.5 ms (slow regime)',
    "+HASHED = {'protocol_sha256': 'docs/plans/memory-m4b-census-completion-protocol.json',",
    "+          'protocol_md_sha256': 'docs/plans/memory-m4b-census-completion-protocol.md',",
    "+          'manifest_sha256': 'docs/reports/memory-m4b/MANIFEST.md',",
    "-          'analysis_sha256': 'scripts/analyze_memory_m4.py',",
    "+          'analysis_sha256': 'scripts/analyze_memory_m4b.py',",
    "-          'launcher_sha256': 'scripts/run_memory_m4_batch.py'}",
    "+          'launcher_sha256': 'scripts/run_memory_m4b_batch.py'}",
    '+    if row not in ROWS:',
    "+        raise ValueError('Row %r is not a memory-M4b row' % row)",
    "-    go.update(stage='memory-M4-r%d' % row, row=row,",
    "+    go.update(stage='memory-M4b-r%d' % row, row=row,",
    "-        run_research_stage.load_go(str(tmp), 'memory', 'memory-M4-r%d' % row)",
    "+        run_research_stage.load_go(str(tmp), 'memory', 'memory-M4b-r%d' % row)",
    "-    manifest = (W/'docs/reports/memory-m4/MANIFEST.md').read_text()",
    "+    manifest = (W/'docs/reports/memory-m4b/MANIFEST.md').read_text()",
    "-    path = EB/('memory-m4-r%d' % row)/'receipt/receipt.json'",
    "+    path = EB/('memory-m4b-r%d' % row)/'receipt/receipt.json'",
    "-    charged = [r for r in ledger_rows('memory-M4-r%d' % row) if r.get('event') == 'charged']",
    "+    charged = [r for r in ledger_rows('memory-M4b-r%d' % row) if r.get('event') == 'charged']",
    '+def cpu_ms_per_tick(row):',
    '+    """Charged CPU per recorded tick over every owner of the row (acquisitions included)."""',
    "+    report = json.loads((EB/('memory-m4b-r%d' % row)/'family/report.json').read_text())",
    "+    ticks = sum(o.get('total_ticks') or 0 for o in report['owners'])",
    "+    charged = [r for r in ledger_rows('memory-M4b-r%d' % row) if r.get('event') == 'charged']",
    "+    return 1000.*charged[0]['cpu_seconds']/ticks",
    '+',
    '+',
    "-    E = EB/('memory-m4-r%d' % row)",
    "-    return [PY, str(W/'scripts/run_research_stage.py'), '--lane', 'memory', '--stage', 'memory-M4-r%d' % row,",
    "+    E = EB/('memory-m4b-r%d' % row)",
    "+    return [PY, str(W/'scripts/run_research_stage.py'), '--lane', 'memory', '--stage', 'memory-M4b-r%d' % row,",
    "-            '--go-record', str(E/('go-M4-r%d.json' % row)), '--receipt-dir', str(E/'receipt'), '--',",
    "+            '--go-record', str(E/('go-M4b-r%d.json' % row)), '--receipt-dir', str(E/'receipt'), '--',",
    "-    if decision.get('decision') != 'GO' or decision.get('stage') != 'memory-M4':",
    "-        raise SystemExit('Not a memory-M4 GO decision')",
    "+    if decision.get('decision') != 'GO' or decision.get('stage') != 'memory-M4b':",
    "+        raise SystemExit('Not a memory-M4b GO decision')",
    '-    for row in census_order()[:SAMPLE_SIZE]:',
    "-        E = EB/('memory-m4-r%d' % row)",
    '+    for row in ROWS:',
    "+        E = EB/('memory-m4b-r%d' % row)",
    "-        if ledger_rows('memory-M4-r%d' % row):",
    "+        if ledger_rows('memory-M4b-r%d' % row):",
    "+        if AC_ONLINE.read_text().strip() != '1':",
    "+            halt('host not on AC power', row=row)",
    "-        (E/('go-M4-r%d.json' % row)).write_text(json.dumps(go, indent=1)+'\\n')",
    "+        (E/('go-M4b-r%d.json' % row)).write_text(json.dumps(go, indent=1)+'\\n')",
    '+        per_tick = cpu_ms_per_tick(row)',
    "+        log(event='host-speed', row=row, cpu_ms_per_tick=per_tick)",
    '+        if per_tick > MAX_CPU_MS_PER_TICK:',
    "+            halt('slow host regime', row=row, cpu_ms_per_tick=per_tick)",
    "-            raise SystemExit('Another memory-M4 launcher holds the lock')",
    "+            raise SystemExit('Another memory-M4b launcher holds the lock')",
]


class M4bLauncherTests(unittest.TestCase):
    def test_launcher_differs_from_m4_by_exactly_the_declared_edits(self):
        x = (ROOT/'scripts/run_memory_m4_batch.py').read_text().splitlines()
        y = (ROOT/'scripts/run_memory_m4b_batch.py').read_text().splitlines()
        lines = [l for l in difflib.unified_diff(x, y, n=0, lineterm='') if l[:1] in '+-' and not l.startswith(('+++', '---'))]
        self.assertEqual(lines, DECLARED_DIFF)

    def test_rows_are_the_24_rows_m4_did_not_run(self):
        order = probe.census_order()
        self.assertEqual(batch.ROWS, tuple(order[24:48]))
        self.assertFalse(set(batch.ROWS) & set(order[:24]))
        self.assertEqual(sorted(batch.ROWS + tuple(order[:24])), list(range(48)))
        with self.assertRaises(ValueError):
            batch.row_go({}, ROOT/'README.md', order[0])

    def test_command_binds_m4b_stage_and_unchanged_driver(self):
        row = batch.ROWS[0]
        cmd = batch.command(row)
        self.assertIn('memory-M4b-r%d' % row, cmd)
        self.assertTrue(cmd[cmd.index('-B')+1].endswith('scripts/memory_m4_family.py'))
        self.assertTrue(cmd[cmd.index('--go-record')+1].endswith('memory-m4b-r%d/go-M4b-r%d.json' % (row, row)))

    def test_threshold_separates_the_m4_host_regimes(self):
        per_tick = []
        for path in (ROOT/'docs/reports/memory-m4').glob('r*/report.json'):
            report = json.loads(path.read_text())
            ledger = [json.loads(l) for l in (path.parent/'ledger-rows.jsonl').read_text().splitlines()]
            cpu = [r['cpu_seconds'] for r in ledger if r['event'] == 'charged'][0]
            per_tick.append(1000*cpu/sum(o['total_ticks'] or 0 for o in report['owners']))
        fast, slow = [v for v in per_tick if v < batch.MAX_CPU_MS_PER_TICK], [v for v in per_tick if v > batch.MAX_CPU_MS_PER_TICK]
        self.assertEqual((len(fast), len(slow)), (12, 12))
        self.assertLess(max(fast), 50)
        self.assertGreater(min(slow), 70)


class M4bLauncherStopRuleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.ac = self.tmp/'ac-online'
        self.ac.write_text('1\n')
        self.decision = {'decision': 'GO', 'stage': 'memory-M4b', 'lane': 'memory', 'granted_by': 'Claude (AI) test',
                         'granted_at': '2026-12-02', 'protocol_sha256': 'x', 'cpu_quota_k': 1,
                         'code_protocol_sha256': batch.CODE_PROTOCOL_SHA256}
        for name, value in (('EB', self.tmp), ('BATCH', self.tmp/'memory-m4b-batch'), ('LEDGER', self.tmp/'ledger.jsonl'),
                            ('MIN_FREE_BYTES', 0), ('AC_ONLINE', self.ac)):
            patcher = mock.patch.object(batch, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = mock.patch.object(batch, 'preflight', lambda decision: None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def dry_run(self, decision):
        path = self.tmp/'decision.json'
        path.write_text(json.dumps(decision))
        return batch.main(['--decision', str(path), '--dry-run'])

    def test_dry_run_starts_at_the_first_m4b_row(self):
        self.assertEqual(self.dry_run(self.decision), 0)
        self.assertIn('"row": %d' % batch.ROWS[0], (self.tmp/'memory-m4b-batch'/'batch.jsonl').read_text())

    def test_m4_decision_is_refused(self):
        with self.assertRaises(SystemExit):
            self.dry_run(dict(self.decision, stage='memory-M4'))

    def test_off_ac_halts_before_any_row_directory(self):
        self.ac.write_text('0\n')
        with self.assertRaises(SystemExit):
            self.dry_run(self.decision)
        self.assertIn('host not on AC power', (self.tmp/'memory-m4b-batch'/'HALT').read_text())
        self.assertFalse(any(p.name.startswith('memory-m4b-r') for p in self.tmp.iterdir()))

    def test_cpu_per_tick_is_charged_cpu_over_all_owner_ticks(self):
        row = batch.ROWS[0]
        family = self.tmp/('memory-m4b-r%d' % row)/'family'
        family.mkdir(parents=True)
        (family/'report.json').write_text(json.dumps({'owners': [{'total_ticks': 600}, {'total_ticks': 400}, {'total_ticks': None}]}))
        (self.tmp/'ledger.jsonl').write_text(json.dumps({'stage': 'memory-M4b-r%d' % row, 'event': 'charged', 'cpu_seconds': 75.0})+'\n')
        self.assertAlmostEqual(batch.cpu_ms_per_tick(row), 75.0)


class M4bAnalysisTests(unittest.TestCase):
    def test_census_reproduces_m4_on_its_rows_and_m4b_rows_read_not_run(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        for row in a4b.M4_ROWS:
            family = tmp/('memory-m4-r%d' % row)/'family'
            family.mkdir(parents=True)
            shutil.copyfile(ROOT/('docs/reports/memory-m4/r%d/report.json' % row), family/'report.json')
        probe1 = json.loads((ROOT/'docs/reports/memory-m4/commitment-probe-block1.json').read_text())
        result = a4b.analyze(probe1, tmp)
        m4 = json.loads((ROOT/'docs/reports/memory-m4/analysis.json').read_text())
        census, primary = result['secondary_block1_census'], result['primary_m4b_rows']
        self.assertEqual(primary['readings'], {'not run': 24})
        self.assertEqual(primary['substantive_predictions']['specified'], 35)
        self.assertEqual(census['readings'], {'complete': 22, 'incomplete: descriptive only': 2, 'not run': 24})
        self.assertEqual(census['probe_native_agreement_all_cells'], m4['probe_native_agreement_all_cells'])
        self.assertEqual(census['substantive_predictions'], dict(m4['substantive_predictions'], specified=72))
        by_row = {r['row']: r for r in census['rows']}
        for row in m4['rows']:
            self.assertEqual(by_row[row['row']]['reading'], row['reading'])
            self.assertEqual(by_row[row['row']]['change_predictions'], row['change_predictions'])


if __name__ == '__main__':
    unittest.main()
