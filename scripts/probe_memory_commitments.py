"""Pure screen (no simulation): symbolic first commitments for every v3 development row, kind and condition.

Reuses the memory-M1/M2 evaluator-only probe (symbolic_commitments: teleport between authored landmarks, open
passages, scheduled cue token; no physics or policy). For each row it classifies the change kind:

* avoid      own commits to a non-closure route while no-U commits to the closure subject (memory benefit predicted)
* same       own and no-U commit to the same route (contrast predicted 0 at the first commitment)
* walks_in   own commits to the closure subject while no-U does not (memory cost predicted)

and reports specificity (swapped's route differs from own's) per kind. Descriptive; not a native prediction.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO/'src'))
from scripts import memory_m2_reacquire_family as driver  # noqa: E402
from palimpsest.memory_decision_world import make_family_case  # noqa: E402

KINDS = ('change', 'null', 'no-event')


def probe(repo=REPO, block=0):
    histories = driver.load_histories(repo)
    rows = []
    for row in range(48):
        kinds = {}
        for kind in KINDS:
            case = make_family_case('development', block, row, kind)
            commits = driver.symbolic_commitments(case, driver.mapped_histories(case['regime'], histories))
            kinds[kind] = {c: {'route_id': v['route_id'], 'closure': v['commits_to_closure_subject']}
                           for c, v in commits.items()}
        change = kinds['change']
        own, no_u = change['own'], change['no-U']
        pattern = ('same' if own['route_id'] == no_u['route_id'] else
                   'avoid' if no_u['closure'] and not own['closure'] else
                   'walks_in' if own['closure'] and not no_u['closure'] else 'other')
        case = make_family_case('development', block, row, 'change')
        rows.append({'row': row, 'regime': case['regime'], 'change_pattern': pattern,
                     'specific': {k: kinds[k]['swapped']['route_id'] != kinds[k]['own']['route_id'] for k in KINDS},
                     'own_equals_sham': all(kinds[k]['own'] == kinds[k]['sham'] for k in KINDS),
                     'no_event_all_equal': len({v['route_id'] for v in kinds['no-event'].values()}) == 1,
                     'commitments': kinds})
    summary = {}
    for r in rows:
        key = '%s/%s/specific-change=%s' % (r['regime'], r['change_pattern'], r['specific']['change'])
        summary[key] = summary.get(key, 0)+1
    result = {'schema': 'memory-commitment-probe-v1', 'native_work': False, 'rows': rows, 'summary': summary}
    if block:  # ponytail: block 0 output stays byte-identical to the pinned memory-M3 probe
        result['block'] = block
    return result


def draw_rows(probe_result, seed=20261202):
    """memory-M3 row draw: random.Random(seed).choice(sorted(stratum)) per stratum, in this order:
    paired_cue/avoid; local_cue/avoid excluding row 4; same (either regime, excluding row 4)."""
    import random
    rng = random.Random(seed)
    rows = probe_result['rows']
    strata = (('paired_cue', 'avoid'), ('local_cue', 'avoid'), (None, 'same'))
    return [rng.choice(sorted(r['row'] for r in rows if r['change_pattern'] == pattern and r['row'] != 4
                              and (regime is None or r['regime'] == regime)))
            for regime, pattern in strata]



def census_order(seed=20261203):
    """memory-M4 launch order: random.Random(seed).shuffle(list(range(48))), fixed before any M4 run."""
    import random
    order = list(range(48))
    random.Random(seed).shuffle(order)
    return order


if __name__ == '__main__':
    print(json.dumps(probe(block=int(sys.argv[1]) if len(sys.argv) > 1 else 0), indent=1, sort_keys=True))
