"""Navigation v5: the Engine.open research-binding allow-list gains exactly NavigationBindingV5."""
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

from palimpsest import (male_navigation_research as nav2, male_navigation_research_v4 as nav4,
                        male_navigation_research_v5 as nav5, male_recovery_heldout, male_recovery_research, male_research)
from palimpsest.engine import Engine

ROOT = Path(__file__).resolve().parents[1]
BASE_COMMIT = '63d06ef'  # main with the v4 allow-list, before v5
V5_FINAL = '4f91a596'  # main before memory-M2 added its memory_runtime hunk
HUNK = ["            if not admitted:",
        "                from .male_navigation_research_v5 import Binding as NavigationBindingV5",
        "                admitted = type(research_binding) is NavigationBindingV5",
        "                if admitted and (restore_snapshot is not None or replace_controller or memory_u is not None):",
        "                    raise ValueError('Navigation research permits only fresh roots')"]
TYPES = (male_research.Binding, male_recovery_research.Binding, male_recovery_heldout.Binding, nav2.Binding, nav4.Binding,
         nav5.Binding)


def make(cls): return object.__new__(cls)


class AllowListV5(unittest.TestCase):
    def open(self, binding, **kw):
        return Engine.open(ROOT, ROOT, ROOT/'unused', controller='male-original', research_binding=binding, **kw)

    def test_every_admitted_type_reaches_its_own_resolve(self):
        for cls in TYPES:
            with patch.object(cls, 'resolve', side_effect=RuntimeError('boundary')) as resolve, patch('palimpsest.records.RunWriter') as writer:
                with self.assertRaisesRegex(RuntimeError, 'boundary'): self.open(make(cls), expected_policy_identity={})
                self.assertEqual(resolve.call_count, 1); writer.assert_not_called()

    def test_subclasses_and_unknown_objects_are_refused_before_resolve(self):
        for cls in TYPES:
            sub = type('Sub', (cls,), {})
            with patch.object(cls, 'resolve') as resolve:
                with self.assertRaisesRegex(ValueError, 'unsupported trusted'): self.open(make(sub))
                resolve.assert_not_called()

    def test_v5_refuses_non_fresh_roots_before_resolve(self):
        with patch.object(nav5.Binding, 'resolve') as resolve:
            for kw in ({'restore_snapshot': {}}, {'replace_controller': True}, {'memory_u': {}}):
                with self.assertRaises(ValueError): self.open(make(nav5.Binding), **kw)
            resolve.assert_not_called()

    def test_engine_diff_against_v4_main_is_exactly_the_v5_hunk(self):
        try:
            diff = subprocess.run(['git', 'diff', '--unified=0', BASE_COMMIT, V5_FINAL, '--', 'src/palimpsest/engine.py'], cwd=ROOT,
                                  capture_output=True, text=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            self.skipTest('git history unavailable')
        lines = [l for l in diff.splitlines() if l[:1] in '+-' and not l.startswith(('+++', '---'))]
        self.assertEqual(lines, ['+' + h for h in HUNK])


if __name__ == '__main__': unittest.main()
