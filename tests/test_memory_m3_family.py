"""memory-M3 driver: a declared-edit copy of the memory-M2 driver admitting exactly rows 9, 42 and 17."""
import difflib
import unittest
from pathlib import Path

from scripts import memory_m2_reacquire_family as m2
from scripts import memory_m3_family as m3

ROOT = Path(__file__).resolve().parents[1]
DECLARED_DIFF = [
    '-"""memory-M2: the memory-M1 family rerun under the reacquire runtime (labelled feasibility, NOT v3 development).',
    '+"""memory-M3: three fresh development rows under the unchanged memory-M2 reacquire runtime (feasibility).',
    '+',
    '+DECLARED-EDIT COPY of scripts/memory_m2_reacquire_family.py (that file is untouched); tests/test_memory_m3_family.py',
    '+pins the exact diff. Edits: STAGE; PROTOCOL id, rows (ROWS) instead of row, baseline = memory-M2 code PROTOCOL;',
    '+report/plan schema names; PROTOCOL_PLAN; INPUT_FILES (+ this driver and the M2 driver); protocol_specs admits',
    '+exactly ROWS; check_plan_documents binds ROWS and requires the row in the committed row screen passing_rows;',
    '+--stage family requires --row in ROWS. One runner stage (memory-M3-rNN), GO and attempt per row. ROW (4) stays',
    '+only for the disabled smoke and the screen leftovers.',
    '+',
    '+memory-M2 docstring follows.',
    '+memory-M2: the memory-M1 family rerun under the reacquire runtime (labelled feasibility, NOT v3 development).',
    "-STAGE = 'memory-M2'",
    "+STAGE = 'memory-M3'",
    '+ROWS = (9, 42, 17)  # seeded stratified draw, docs/plans/memory-m3-replication-protocol.md',
    "-BASELINE_PROTOCOL_SHA256 = 'f6cd8624028196596d04bf5f93953de681490f58aa7d5cdb9ba44be83c34bfe2'  # memory-M1 code PROTOCOL",
    "+BASELINE_PROTOCOL_SHA256 = 'da20791d6440cc8175881d58c1e75faa8f78c1a1907935e29efec77d6d970fda'  # memory-M2 code PROTOCOL",
    "-PROTOCOL_PLAN = 'docs/plans/memory-m2-reacquire-protocol.json'",
    "+PROTOCOL_PLAN = 'docs/plans/memory-m3-replication-protocol.json'",
    "-PROTOCOL = {'version': 1, 'id': 'memory-M2-reacquire-family',",
    "+PROTOCOL = {'version': 1, 'id': 'memory-M3-replication',",
    "-    'split': SPLIT, 'block': BLOCK, 'row': ROW, 'kinds': list(KINDS), 'conditions': list(CONDITIONS),",
    "+    'split': SPLIT, 'block': BLOCK, 'rows': list(ROWS), 'kinds': list(KINDS), 'conditions': list(CONDITIONS),",
    "-                'default_row': ROW, 'schema': 'memory-m2-reacquire-family-report-v1',",
    "-                'plan_schema': 'memory-m2-reacquire-family-plan-v1'}",
    "+                'default_row': ROW, 'schema': 'memory-m3-replication-report-v1',",
    "+                'plan_schema': 'memory-m3-replication-plan-v1'}",
    '-        if row != ROW:',
    "-            raise ValueError('Unfrozen family row for memory-M1')",
    '-        return family_specs(ROW)',
    '+        if row not in ROWS:',
    "+            raise ValueError('Row not admitted by memory-M3')",
    '+        return family_specs(row)',
    "-INPUT_FILES = ('scripts/memory_m2_reacquire_family.py', 'scripts/memory_feasibility_family.py',",
    "+INPUT_FILES = ('scripts/memory_m3_family.py', 'scripts/memory_m2_reacquire_family.py', 'scripts/memory_feasibility_family.py',",
    '-def check_plan_documents(repo, protocol_sha256=PROTOCOL_SHA256, row=ROW):',
    '+def check_plan_documents(repo, protocol_sha256=PROTOCOL_SHA256, row=None):',
    "-    if plan.get('code_protocol_sha256') != PROTOCOL_SHA256 or plan.get('row') != ROW:",
    "-        raise ValueError('Protocol document does not bind this code protocol/row')",
    "-    if screen.get('chosen_row') != ROW or screen.get('chosen_row_passes') is not True:",
    "-        raise ValueError('Row screen does not admit the hard-coded ROW')",
    "+    if plan.get('code_protocol_sha256') != PROTOCOL_SHA256 or plan.get('rows') != list(ROWS):",
    "+        raise ValueError('Protocol document does not bind this code protocol/rows')",
    "+    if row not in ROWS or row not in screen.get('passing_rows', []):",
    "+        raise ValueError('Row is not admitted by memory-M3 and the committed row screen')",
    "-    if args.stage == 'family' and args.row is not None:",
    "-        parser.error('--row is only for --stage smoke; memory-M1 uses its frozen row')",
    "+    if args.stage == 'family' and args.row not in ROWS:",
    "+        parser.error('--stage family requires --row in %s' % (ROWS,))",
    "-    row = (SMOKE_DEFAULT_ROW if args.row is None else args.row) if args.stage == 'smoke' else ROW",
    "+    row = (SMOKE_DEFAULT_ROW if args.row is None else args.row) if args.stage == 'smoke' else args.row",
]


class M3DriverTests(unittest.TestCase):
    def test_driver_differs_from_m2_by_exactly_the_declared_edits(self):
        a = (ROOT/'scripts/memory_m2_reacquire_family.py').read_text().splitlines()
        b = (ROOT/'scripts/memory_m3_family.py').read_text().splitlines()
        lines = [l for l in difflib.unified_diff(a, b, n=0, lineterm='')
                 if l[:1] in '+-' and not l.startswith(('+++', '---'))]
        self.assertEqual(lines, DECLARED_DIFF)

    def test_protocol_is_m2_with_rows_and_m2_baseline(self):
        expected = {k: v for k, v in m2.PROTOCOL.items() if k != 'row'}
        expected.update(id='memory-M3-replication', rows=[9, 42, 17], baseline_protocol_sha256=m2.PROTOCOL_SHA256)
        self.assertEqual(m3.PROTOCOL, expected)
        self.assertEqual(m3.PROTOCOL['memory_runtime'], 'v2-reacquire-v1')

    def test_only_selected_rows_are_admitted(self):
        for row in (9, 42, 17):
            self.assertEqual([s['row'] for s in m3.protocol_specs(m3.PROTOCOL_SHA256, row)], [row]*3)
            m3.check_plan_documents(ROOT, m3.PROTOCOL_SHA256, row)
        for row in (4, 0, 47):
            with self.assertRaises(ValueError):
                m3.protocol_specs(m3.PROTOCOL_SHA256, row)
            with self.assertRaises(ValueError):
                m3.check_plan_documents(ROOT, m3.PROTOCOL_SHA256, row)
        with self.assertRaises(SystemExit):
            m3.main(['--stage', 'family', '--repo', '.', '--assets', '.', '--output', 'x', '--phase-root', '.'])


if __name__ == '__main__':
    unittest.main()
