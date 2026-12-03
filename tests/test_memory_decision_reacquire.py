"""memory-M2 runtime variant: frozen runtime untouched; one declared hunk; identical behaviour when targets are visible."""
import copy
import hashlib
import inspect
import math
import unittest
from pathlib import Path

from palimpsest import memory_decision as frozen
from palimpsest import memory_decision_reacquire as variant
from palimpsest.engine import Engine

from tests.test_memory_decision import DecisionTests


ENGINE_HUNK = [
    '-                 restore_snapshot=None, replace_controller=False, memory_u=None):',
    '+                 restore_snapshot=None, replace_controller=False, memory_u=None,',
    "+                 memory_runtime='v2'):",
    "+        if memory_runtime not in ('v2', 'v2-reacquire-v1', 'v2-reacquire-escape-v1') or (memory_runtime != 'v2' and scenario != 'memory-decision-v2'):",  # memory-M5 adds its runtime
    "+            raise ValueError('unknown memory runtime')",
    '+        self.memory_runtime = memory_runtime',
    "+        if memory_runtime != 'v2':",
    "+            writer.manifest['memory_runtime'] = memory_runtime",
    '+',
    '-             source_bootstrap_mode=None):',
    "+             source_bootstrap_mode=None, memory_runtime='v2'):",
    '-                       restore_snapshot=restore_snapshot, replace_controller=replace_controller, memory_u=memory_u)',
    '+                       restore_snapshot=restore_snapshot, replace_controller=replace_controller, memory_u=memory_u,',
    '+                       memory_runtime=memory_runtime)',
    '-            self.memory,bearing,decisions = memory_decision.advance_memory(self.memory,packet)',
    '+            runtime = memory_decision',
    "+            if self.memory_runtime == 'v2-reacquire-v1':",
    '+                from . import memory_decision_reacquire as runtime',
    "+            elif self.memory_runtime == 'v2-reacquire-escape-v1':",  # memory-M5 dispatch (two lines)
    '+                from . import memory_decision_escape as runtime',
    '+            self.memory,bearing,decisions = runtime.advance_memory(self.memory,packet)',
]


class ReacquireTests(unittest.TestCase):
    def test_frozen_runtime_is_byte_identical(self):
        path = Path(frozen.__file__)
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), variant.FROZEN_SHA256)

    def test_core_is_frozen_copy_with_one_declared_hunk(self):
        old = inspect.getsource(frozen._advance_memory_core)
        self.assertEqual(old.count(variant.OLD_HUNK), 1)
        self.assertEqual(old.replace(variant.OLD_HUNK, variant.NEW_HUNK), inspect.getsource(variant._advance_memory_core))
        for name in ('validate_state', 'initialize', 'inspect', 'goal_allowed', 'mark_goal', 'configure_selector', 'arm',
                     'capture_symbolic', 'CueUnavailable', '_choose', '_transition', '_fail', '_chain'):
            self.assertIs(getattr(variant, name), getattr(frozen, name), name)

    def test_engine_rejects_unknown_or_misplaced_runtime(self):
        for runtime, scenario in (('v3', 'memory-decision-v2'), ('v2-reacquire-v1', 'reproduction')):
            with self.assertRaisesRegex(ValueError, 'unknown memory runtime'):
                Engine(None, None, scenario=scenario, memory_runtime=runtime)

    def test_engine_diff_against_v5_main_is_exactly_the_m2_hunk(self):
        import subprocess
        root = Path(__file__).resolve().parents[1]
        try:
            diff = subprocess.run(['git', 'diff', '--unified=0', '4f91a596', '--', 'src/palimpsest/engine.py'], cwd=root,
                                  capture_output=True, text=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            self.skipTest('git history unavailable')
        lines = [l for l in diff.splitlines() if l[:1] in '+-' and not l.startswith(('+++', '---'))]
        self.assertEqual(lines, ENGINE_HUNK)


class ReacquireBehaviourTests(DecisionTests):
    """Runs every synthetic memory_decision test against the variant; only the missing-bearing test is replaced."""

    def setUp(self):
        super().setUp()
        self.task = variant

    def test_identical_to_frozen_when_targets_are_visible(self):
        a = b = self.task.initialize(self.case)
        for _ in range(40):
            sup = a['supervisor']
            if sup['phase'] == 'await_decision':
                break
            packet = self.packet(target=sup['waypoint_ids'][sup['waypoint_index']])
            self.tick += 1
            a, bearing_a, audit_a = frozen.advance_memory(a, packet)
            b, bearing_b, audit_b = variant.advance_memory(b, packet)
            self.assertEqual((a, bearing_a, audit_a), (b, bearing_b, audit_b))
        self.assertEqual(a['supervisor']['phase'], 'await_decision')

    def test_missing_required_bearing_rejects_without_pose_fallback_and_duplicates_are_exact(self):
        # Replaced: the variant searches instead of raising, then the bridge resumes.
        state = self.task.initialize(self.case)
        packet = self.packet()
        state, _, _ = variant.advance_memory(state, packet)
        hidden = copy.deepcopy(self.packet(tick=1))
        hidden['landmarks'] = []
        hidden['arrivals'] = []
        with self.assertRaises(frozen.CueUnavailable):
            frozen.advance_memory(state, hidden)
        for previous, side in ((None, 1.), (0., 1.), (0.5, 1.), (-0.5, -1.)):  # straight ahead -> left; else continue the side
            prior = copy.deepcopy(state)
            if previous is not None:
                prior['cursor']['bearing'] = [math.cos(previous), math.sin(previous)]
            angle = side*variant.REACQUIRE_BEARING_RAD
            self.assertEqual(variant.advance_memory(prior, hidden)[1], [math.cos(angle), math.sin(angle)])
        searched, bearing, audit = variant.advance_memory(state, hidden)
        reacquire = [item for item in audit if item['kind'] == 'memory_reacquire']
        self.assertEqual(len(reacquire), 1)
        self.assertFalse([item for item in audit if item['kind'] == 'memory_bridge'])
        self.assertEqual(searched['supervisor']['phase'], 'acquire')
        frozen.validate_state(searched)
        visible = self.packet(tick=2)
        _, bearing, audit = variant.advance_memory(searched, visible)
        self.assertEqual([item['kind'] for item in audit if item['kind'] in ('memory_bridge', 'memory_reacquire')],
                         ['memory_bridge'])


if __name__ == '__main__':
    unittest.main()
