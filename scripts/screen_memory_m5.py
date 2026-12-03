"""memory-M5 exact first-divergence screen (no native work).

The escape runtime (src/palimpsest/memory_decision_escape.py) differs from v2-reacquire-v1 only inside the reacquire
branch, and only from the first tick its trigger fires. The simulation is deterministic, so an owner whose recorded
v2-reacquire-v1 run never meets the trigger would replay byte-identically under the escape runtime.

For every owner of the memory-M4 and memory-M4b runs (block 1, 48 rows, 720 owners) this script:
  1. checks that the recorded commands are exactly the v2-reacquire-v1 rule applied to the recorded packets
     (bridge = (cos, sin) of the visible target bearing; reacquire = hard turn on the side of the previous command);
  2. finds the first tick, if any, at which the escape trigger fires on the recorded stream, using the runtime's own
     constants: the target is not visible, the previous tick's decision was a bridge to the same target at
     |bearing| >= ESCAPE_LOST_BEARING_RAD, and tick - waypoint_started_tick >= ESCAPE_MIN_LEG_TICKS.
A row whose owners never diverge is provably unchanged. The diverging rows form the native set.

usage: python scripts/screen_memory_m5.py EVIDENCE_ROOT --output PATH
"""
import argparse
import collections
import glob
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from palimpsest import memory_decision_escape as escape  # noqa: E402

PREFIXES = ('memory-m4', 'memory-m4b')
KINDS = ('memory_bridge', 'memory_reacquire')


def screen_owner(events_path):
    visible, started, last, check = {}, {}, None, collections.Counter()
    divergence, onsets = None, []
    for line in open(events_path):
        e = json.loads(line)
        t = e.get('tick')
        if e['kind'] == 'memory_sensed':
            visible[t] = {x['id']: x['bearing_rad'] for x in e['packet']['landmarks']}
        elif e['kind'] == 'memory_inspected':
            started[t] = e['memory']['supervisor']['waypoint_started_tick']
        elif e['kind'] == 'memory_decision' and e['detail'].get('kind') in KINDS:
            d, target = e['detail'], e['detail']['landmark_id']
            if d['kind'] == 'memory_bridge':
                a = visible[t][target]
                check['bridge_exact' if d['bearing'] == [math.cos(a), math.sin(a)] else 'bridge_mismatch'] += 1
            else:
                side = -1. if last is not None and last['bearing'][1] < 0 else 1.
                expected = [math.cos(side*escape.REACQUIRE_BEARING_RAD), math.sin(side*escape.REACQUIRE_BEARING_RAD)]
                check['reacquire_exact' if d['bearing'] == expected else 'reacquire_mismatch'] += 1
            lost_abeam = (target not in visible[t] and last is not None and last['tick'] == t-1
                          and last['kind'] == 'memory_bridge' and last['landmark_id'] == target
                          and abs(math.atan2(last['bearing'][1], last['bearing'][0])) >= escape.ESCAPE_LOST_BEARING_RAD)
            if lost_abeam:
                age = t - started[t-1]
                onsets.append({'tick': t, 'leg_age': age, 'target': target.rsplit('-', 2)[-2]+'-'+target.rsplit('-', 1)[-1]})
                if divergence is None and age >= escape.ESCAPE_MIN_LEG_TICKS:
                    divergence = {'tick': t, 'leg_age': age, 'target': onsets[-1]['target']}
            last = {'tick': t, 'kind': d['kind'], 'landmark_id': target, 'bearing': d['bearing']}
    return dict(check), divergence, onsets


def screen(evidence_root):
    owners, rows, check, ages = [], collections.defaultdict(list), collections.Counter(), []
    for prefix in PREFIXES:
        for family in sorted(glob.glob(str(Path(evidence_root)/(prefix+'-r*')/'family'))):
            row = int(Path(family).parent.name.rsplit('-r', 1)[1])
            report = json.loads((Path(family)/'report.json').read_text())
            labels = {o['run_id']: o['label'] for o in report['owners']}
            for run in sorted(Path(family, 'runs').iterdir()):
                c, divergence, onsets = screen_owner(run/'recording/events.jsonl')
                check.update(c)
                ages += [o['leg_age'] for o in onsets]
                owners.append({'stage_prefix': prefix, 'row': row, 'label': labels[run.name], 'divergence': divergence,
                               'lost_abeam_onsets': len(onsets)})
                if divergence is not None:
                    rows[row].append({'label': labels[run.name], **divergence})
    ages.sort()
    below = [a for a in ages if a < escape.ESCAPE_MIN_LEG_TICKS]
    above = [a for a in ages if a >= escape.ESCAPE_MIN_LEG_TICKS]
    return {'schema': 'memory-m5-escape-screen-v1', 'native_work': False, 'runtime': escape.RUNTIME,
            'constants': {'lost_bearing_deg': math.degrees(escape.ESCAPE_LOST_BEARING_RAD),
                          'min_leg_ticks': escape.ESCAPE_MIN_LEG_TICKS, 'escape_ticks': escape.ESCAPE_TICKS},
            'owners_screened': len(owners), 'replay_check': dict(sorted(check.items())),
            'lost_abeam_onsets': len(ages), 'onset_leg_age_max_below_threshold': max(below) if below else None,
            'onset_leg_age_min_at_or_above_threshold': min(above) if above else None,
            'diverging_rows': sorted(rows), 'diverging_owners': {str(r): sorted(v, key=lambda x: x['label'])
                                                                 for r, v in sorted(rows.items())},
            'diverging_owner_count': sum(len(v) for v in rows.values()), 'owners': owners}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('evidence_root')
    parser.add_argument('--output', required=True)
    args = parser.parse_args(argv)
    result = screen(args.evidence_root)
    if result['replay_check'].get('bridge_mismatch') or result['replay_check'].get('reacquire_mismatch'):
        raise SystemExit('Recorded commands are not the v2-reacquire-v1 rule: the screen is unavailable')
    with open(args.output, 'x') as out:
        json.dump(result, out, indent=1, sort_keys=True)
        out.write('\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'owners'}, indent=1, sort_keys=True))
    return 0


if __name__ == '__main__':
    sys.exit(main())
