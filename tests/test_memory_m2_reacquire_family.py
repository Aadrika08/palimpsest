"""memory-M2 driver: a declared-edit copy of the memory-M1 driver bound to the reacquire runtime."""
import difflib
import unittest
from pathlib import Path

from scripts import memory_feasibility_family as m1
from scripts import memory_m2_reacquire_family as m2

ROOT = Path(__file__).resolve().parents[1]
DECLARED_DIFF = [
    '-"""memory-M1: one feasibility family (labelled feasibility, NOT the registered v3 development phase).',
    '+"""memory-M2: the memory-M1 family rerun under the reacquire runtime (labelled feasibility, NOT v3 development).',
    '+',
    '+DECLARED-EDIT COPY of scripts/memory_feasibility_family.py (memory-M1; that file is untouched). The edits, each',
    '+asserted by tests/test_memory_m2_reacquire_family.py: STAGE, PROTOCOL id/scope/memory_runtime/baseline, report',
    '+and plan schema names, PROTOCOL_PLAN, INPUT_FILES (+ this driver and the variant runtime), Engine.open',
    '+memory_runtime=MEMORY_RUNTIME, native_manifest_matches requires it, the independent packet replay uses',
    '+memory_decision_reacquire, and the CLI drops --stage smoke. Everything below this paragraph is the M1 text.',
    '+',
    '+memory-M1 docstring follows.',
    "-STAGE = 'memory-M1'",
    "+STAGE = 'memory-M2'",
    "+MEMORY_RUNTIME = 'v2-reacquire-v1'",
    "+BASELINE_PROTOCOL_SHA256 = 'f6cd8624028196596d04bf5f93953de681490f58aa7d5cdb9ba44be83c34bfe2'  # memory-M1 code PROTOCOL",
    "-PROTOCOL_PLAN = 'docs/plans/memory-m1-feasibility-family-protocol.json'",
    "+PROTOCOL_PLAN = 'docs/plans/memory-m2-reacquire-protocol.json'",
    "-PROTOCOL = {'version': 1, 'id': 'memory-M1-feasibility-family',",
    "+PROTOCOL = {'version': 1, 'id': 'memory-M2-reacquire-family',",
    "+    'memory_runtime': MEMORY_RUNTIME, 'baseline_protocol_sha256': BASELINE_PROTOCOL_SHA256,",
    "-                'default_row': ROW, 'schema': 'memory-m1-feasibility-family-report-v1',",
    "-                'plan_schema': 'memory-m1-feasibility-family-plan-v1'}",
    "+                'default_row': ROW, 'schema': 'memory-m2-reacquire-family-report-v1',",
    "+                'plan_schema': 'memory-m2-reacquire-family-plan-v1'}",
    "-            run_id=job['run_id'], max_bytes=limit, storage_budget=storage,",
    "+            run_id=job['run_id'], max_bytes=limit, storage_budget=storage, memory_runtime=MEMORY_RUNTIME,",
    '-    from palimpsest import memory_decision',
    '+    from palimpsest import memory_decision_reacquire as memory_decision',
    "-        and manifest.get('memory_decision_pilot_job') == job)",
    "+        and manifest.get('memory_decision_pilot_job') == job",
    "+        and manifest.get('memory_runtime') == MEMORY_RUNTIME)",
    "+    searches = [d for d in details if d['kind'] == 'memory_reacquire']",
    "+        'reacquire': {'ticks': len(searches), 'first_tick': searches[0]['tick'] if searches else None,",
    "+            'last_tick': searches[-1]['tick'] if searches else None,",
    "+            'episodes': sum(1 for i, d in enumerate(searches) if i == 0 or d['tick'] != searches[i-1]['tick']+1),",
    "+            'phases': sorted({d['phase'] for d in searches}), 'targets': sorted({d['landmark_id'] for d in searches}),",
    "+            'sides': sorted({1 if d['bearing'][1] > 0 else -1 for d in searches})},",
    "+        'supervisor_failure_reason': report['final_memory']['supervisor'].get('failure_reason'),",
    "+        'reacquire': result.get('reacquire'), 'supervisor_failure_reason': result.get('supervisor_failure_reason'),",
    "-INPUT_FILES = ('scripts/memory_feasibility_family.py', 'scripts/memory_decision_pilot.py',",
    "+INPUT_FILES = ('scripts/memory_m2_reacquire_family.py', 'scripts/memory_feasibility_family.py',",
    "+    'src/palimpsest/memory_decision_reacquire.py', 'scripts/memory_decision_pilot.py',",
    "-    parser.add_argument('--stage', required=True, choices=('family', 'smoke', 'worker', 'screen'))",
    "+    parser.add_argument('--stage', required=True, choices=('family', 'worker', 'screen'))",
]


class M2DriverTests(unittest.TestCase):
    def test_driver_differs_from_m1_by_exactly_the_declared_edits(self):
        a = (ROOT/'scripts/memory_feasibility_family.py').read_text().splitlines()
        b = (ROOT/'scripts/memory_m2_reacquire_family.py').read_text().splitlines()
        lines = [l for l in difflib.unified_diff(a, b, n=0, lineterm='')
                 if l[:1] in '+-' and not l.startswith(('+++', '---'))]
        self.assertEqual(lines, DECLARED_DIFF)

    def test_protocol_is_m1_plus_runtime_identity(self):
        extra = {'id': 'memory-M2-reacquire-family', 'memory_runtime': 'v2-reacquire-v1',
                 'baseline_protocol_sha256': m1.PROTOCOL_SHA256}
        self.assertEqual(m2.PROTOCOL, {**m1.PROTOCOL, **extra})
        self.assertEqual(m2.protocol_mode(m2.PROTOCOL_SHA256)['stage'], 'memory-M2')
        with self.assertRaises(ValueError):
            m2.protocol_mode(m1.PROTOCOL_SHA256)

    def test_committed_plan_binds_this_code_protocol(self):
        m2.check_plan_documents(ROOT)


if __name__ == '__main__':
    unittest.main()
