"""memory-M5 runtime variant: reacquire runtime untouched; one declared hunk; identical unless the escape trigger fires."""
import copy
import hashlib
import inspect
import math
import unittest
from pathlib import Path

from palimpsest import memory_decision as frozen
from palimpsest import memory_decision_reacquire as reacquire
from palimpsest import memory_decision_escape as variant
from palimpsest.engine import Engine

from tests.test_memory_decision_reacquire import ReacquireBehaviourTests


class EscapeStaticTests(unittest.TestCase):
    def test_reacquire_and_frozen_runtimes_are_byte_identical(self):
        self.assertEqual(hashlib.sha256(Path(reacquire.__file__).read_bytes()).hexdigest(), variant.REACQUIRE_SHA256)
        self.assertEqual(hashlib.sha256(Path(frozen.__file__).read_bytes()).hexdigest(), reacquire.FROZEN_SHA256)

    def test_core_is_reacquire_copy_with_one_declared_hunk(self):
        old = inspect.getsource(reacquire._advance_memory_core)
        self.assertEqual(old.count(variant.OLD_HUNK), 1)
        self.assertEqual(old.replace(variant.OLD_HUNK, variant.NEW_HUNK), inspect.getsource(variant._advance_memory_core))
        for name in ('validate_state', 'initialize', 'inspect', 'goal_allowed', 'mark_goal', 'configure_selector', 'arm',
                     'capture_symbolic', 'CueUnavailable', '_choose', '_transition', '_fail', '_chain'):
            self.assertIs(getattr(variant, name), getattr(reacquire, name), name)
        self.assertEqual((variant.ESCAPE_LOST_BEARING_RAD, variant.ESCAPE_MIN_LEG_TICKS, variant.ESCAPE_TICKS),
                         (math.radians(70), 125, 15))

    def test_engine_accepts_escape_runtime_only_in_memory_scenario(self):
        with self.assertRaisesRegex(ValueError, 'unknown memory runtime'):
            Engine(None, None, scenario='reproduction', memory_runtime='v2-reacquire-escape-v1')


class EscapeBehaviourTests(ReacquireBehaviourTests):
    """Every synthetic memory_decision and reacquire test, run against the escape variant, plus the escape itself."""

    def setUp(self):
        super().setUp()
        self.task = variant

    def leg(self, ticks, lost_angle):
        """Bridge to the first acquisition target for `ticks` ticks, the last one with the target at `lost_angle`."""
        state = self.task.initialize(self.case)
        target = state['supervisor']['waypoint_ids'][0]
        xy = self.case['landmarks'][target]
        for k in range(ticks):
            if k == ticks-1:
                self.yaw = math.atan2(xy[1]-self.position[1], xy[0]-self.position[0]) - lost_angle
            state, bearing, audit = self.task.advance_memory(state, self.packet(tick=k))
            self.assertEqual([a['kind'] for a in audit if a['kind'].startswith(('memory_b', 'memory_r', 'memory_e'))],
                             ['memory_bridge'])
        self.assertAlmostEqual(math.atan2(bearing[1], bearing[0]), lost_angle)
        return state, target

    def hidden(self, tick):
        packet = copy.deepcopy(self.packet(tick=tick))
        packet['landmarks'] = []
        packet['arrivals'] = []
        return packet

    def kinds(self, audit):
        return [a for a in audit if a['kind'] in ('memory_bridge', 'memory_reacquire', 'memory_escape')]

    def test_escape_goes_straight_then_turns_on_the_lost_side(self):
        start = variant.ESCAPE_MIN_LEG_TICKS  # the loss is seen at leg age exactly 125
        state, target = self.leg(start, math.radians(-85))
        self.assertEqual(state['supervisor']['waypoint_started_tick'], 0)
        for k in range(variant.ESCAPE_TICKS):
            state, bearing, audit = self.task.advance_memory(state, self.hidden(start+k))
            (entry,) = self.kinds(audit)
            self.assertEqual((entry['kind'], bearing, entry['started_tick'], entry['side'], entry['landmark_id']),
                             ('memory_escape', [1., 0.], start, -1., target))
            frozen.validate_state(state)
        state, bearing, audit = self.task.advance_memory(state, self.hidden(start+variant.ESCAPE_TICKS))
        (entry,) = self.kinds(audit)
        right = -variant.REACQUIRE_BEARING_RAD
        self.assertEqual((entry['kind'], bearing), ('memory_reacquire', [math.cos(right), math.sin(right)]))
        # The cursor side rule then continues the hard turn; a visible target resumes the bridge.
        state, bearing, audit = self.task.advance_memory(state, self.hidden(start+variant.ESCAPE_TICKS+1))
        self.assertEqual(bearing, [math.cos(right), math.sin(right)])
        state, bearing, audit = self.task.advance_memory(state, self.packet(tick=start+variant.ESCAPE_TICKS+2))
        self.assertEqual([a['kind'] for a in self.kinds(audit)], ['memory_bridge'])

    def test_left_loss_escapes_to_the_left(self):
        start = variant.ESCAPE_MIN_LEG_TICKS + 1
        state, _ = self.leg(start, math.radians(80))
        for k in range(variant.ESCAPE_TICKS+1):
            state, bearing, audit = self.task.advance_memory(state, self.hidden(start+k))
        left = variant.REACQUIRE_BEARING_RAD
        self.assertEqual(bearing, [math.cos(left), math.sin(left)])

    def test_visible_target_during_escape_resumes_bridge(self):
        start = variant.ESCAPE_MIN_LEG_TICKS + 1
        state, _ = self.leg(start, math.radians(-85))
        state, _, _ = self.task.advance_memory(state, self.hidden(start))
        state, _, audit = self.task.advance_memory(state, self.packet(tick=start+1))
        self.assertEqual([a['kind'] for a in self.kinds(audit)], ['memory_bridge'])

    def test_no_escape_below_age_or_angle_thresholds_matches_reacquire(self):
        for ticks, angle in ((variant.ESCAPE_MIN_LEG_TICKS-1, math.radians(-85)),     # leg age 124 at the loss
                             (variant.ESCAPE_MIN_LEG_TICKS+1, math.radians(-65))):     # lost at 65 deg, not abeam
            self.tick, self.position, self.yaw = 0, self.case['start_pose'][:2], 0.
            state, _ = self.leg(ticks, angle)
            a, bearing_a, audit_a = self.task.advance_memory(copy.deepcopy(state), self.hidden(ticks))
            b, bearing_b, audit_b = reacquire.advance_memory(copy.deepcopy(state), self.hidden(ticks))
            self.assertEqual((a, bearing_a, audit_a), (b, bearing_b, audit_b))
            self.assertEqual([x['kind'] for x in self.kinds(audit_a)], ['memory_reacquire'])

    def test_ongoing_search_never_starts_an_escape(self):
        # A search that began young (not an abeam loss) keeps the M2 rule even after the leg passes the age threshold.
        state, _ = self.leg(2, math.radians(-30))
        for k in range(2, variant.ESCAPE_MIN_LEG_TICKS+10):
            a, bearing, audit = self.task.advance_memory(state, self.hidden(k))
            b = reacquire.advance_memory(copy.deepcopy(state), self.hidden(k))
            self.assertEqual((a, bearing, audit), b)
            state = a


if __name__ == '__main__':
    unittest.main()
