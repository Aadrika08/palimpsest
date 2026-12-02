"""Pure evaluator-only screen of reacquire searches in a memory family stage directory (no simulation).

For every scored condition owner in FAMILY_DIR/report.json, groups consecutive memory_reacquire decisions on the
same target into episodes. For each episode it reads the recorded pose at the episode start and the case geometry
(evaluator-only; the runtime never sees it) and reports the target bearing relative to yaw, the side the rule chose,
the shorter side, and whether the search went the long way.

    python scripts/memory_search_sides.py FAMILY_DIR
"""
import glob
import json
import math
import sys
from pathlib import Path

import numpy as np


def _wrap(angle):
    return (angle+math.pi) % (2*math.pi)-math.pi


def _arrays(run):
    out = {}
    for path in sorted(glob.glob(str(run/'recording/chunks/*.npz'))):
        with np.load(path) as chunk:
            for key in ('pose', 'revision'):
                out.setdefault(key, []).append(chunk[key])
    return {k: np.concatenate(v) for k, v in out.items()}


def episodes_for_owner(run):
    events = [json.loads(line) for line in (run/'recording/events.jsonl').open()]
    case = json.loads((run/'recording/manifest.json').read_text())['memory_case']
    arrays = _arrays(run)
    revisions = [int(r) for r in arrays['revision']]

    def pose_at(tick):  # pose recorded for the command applied at tick (revision tick+1 when present)
        for revision in (tick+1, tick+2, tick):
            if revision in revisions:
                return arrays['pose'][revisions.index(revision)]
        raise ValueError('No recorded pose near tick %d' % tick)

    searches = [e['detail'] for e in events if e['kind'] == 'memory_decision' and e['detail']['kind'] == 'memory_reacquire']
    grouped = []
    for d in searches:
        if grouped and d['tick'] == grouped[-1][-1]['tick']+1 and d['landmark_id'] == grouped[-1][-1]['landmark_id']:
            grouped[-1].append(d)
        else:
            grouped.append([d])
    result = []
    for group in grouped:
        start, target = group[0], group[0]['landmark_id']
        pose = pose_at(start['tick'])
        tx, ty = case['landmarks'][target]
        bearing = math.degrees(_wrap(math.atan2(ty-pose[1], tx-pose[0])-pose[2]))
        chosen = 'left' if start['bearing'][1] > 0 else 'right'
        shorter = 'left' if bearing > 0 else 'right'
        result.append({'first_tick': start['tick'], 'ticks': len(group), 'target': target, 'phase': start['phase'],
                       'target_bearing_deg': round(bearing, 3), 'chosen': chosen, 'shorter': shorter,
                       'long_way': chosen != shorter,
                       'turn_needed_deg': round(abs(bearing)-90 if chosen == shorter else 270-abs(bearing), 3)})
    return result


def screen(family_dir):
    family_dir = Path(family_dir)
    report = json.loads((family_dir/'report.json').read_text())
    owners = []
    for row in report['owners']:
        if row['condition'] == 'acquisition' or row.get('status') != 'scored':
            continue
        owners.append({'kind': row['kind'], 'condition': row['condition'], 'run_id': row['run_id'],
                       'episodes': episodes_for_owner(family_dir/'runs'/row['run_id'])})
    episodes = [e for o in owners for e in o['episodes']]
    # Distinct episodes exclude sham, whose trace equals own's (gate G-sham).
    distinct = [e for o in owners if o['condition'] != 'sham' for e in o['episodes']]
    return {'schema': 'memory-search-sides-v1', 'native_work': False, 'row': report['family']['row'],
            'block': report['family'].get('block'), 'owners': owners, 'episodes': len(episodes),
            'long_way': sum(e['long_way'] for e in episodes), 'search_ticks': sum(e['ticks'] for e in episodes),
            'distinct_episodes': len(distinct), 'distinct_long_way': sum(e['long_way'] for e in distinct),
            'distinct_search_ticks': sum(e['ticks'] for e in distinct)}


if __name__ == '__main__':
    print(json.dumps(screen(sys.argv[1]), indent=1, sort_keys=True))
