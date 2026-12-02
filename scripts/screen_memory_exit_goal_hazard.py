"""Pure screen (no simulation): exit-to-goal field-of-view hazard on every v3 development family row.

For each row 0..47 and kind, uses memory_decision_world.arrival_analysis(case, include_routes=True) and reports,
for the route-a and route-z exit -> common-goal transitions, unsafe_count / visible_count (the fraction of
legitimate visible exit arrivals whose next landmark, the goal, is unavailable). Written after memory-M1 exposed a
CueUnavailable at that hand-off; descriptive only.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from palimpsest.memory_decision_world import arrival_analysis, make_family_case  # noqa: E402


def screen():
    rows = []
    for row in range(48):
        worst = {}
        for kind in ('change', 'null', 'no-event'):
            case = make_family_case('development', 0, row, kind)
            survey = arrival_analysis(case, include_routes=True)
            transitions = survey['transitions'] if isinstance(survey, dict) else survey
            for t in transitions:
                if t['to'] == case['common_goal_id'] and t['from'].endswith('-exit'):
                    side = 'a' if '-subject-a-' in t['from'] else 'z'
                    frac = t['unsafe_count'] / t['visible_count'] if t['visible_count'] else 1.0
                    worst[side] = max(worst.get(side, 0.0), frac)
        rows.append({'row': row, 'exit_a_unsafe_over_visible': worst.get('a'), 'exit_z_unsafe_over_visible': worst.get('z'),
                     'max': max(worst.values())})
    return rows


if __name__ == '__main__':
    rows = screen()
    values = sorted(r['max'] for r in rows)
    print(json.dumps({'rows': rows, 'min': values[0], 'median': values[len(values) // 2], 'max': values[-1]}, indent=1))
