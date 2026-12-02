"""memory-M2 pre-registered analysis (pure; written before the run).

Reads the memory-M1 and memory-M2 stage reports (report.json, owner rows) and applies
docs/plans/memory-m2-reacquire-protocol.md in order: control C1, gate G-sham, then the exhaustive
readings R-b / R-a, with own-minus-no-U and own-minus-swapped per kind and as the equal-weight family mean.

    python scripts/analyze_memory_m2.py M1_REPORT M2_REPORT [--output OUT.json]
"""
import argparse
import json
import sys

KINDS = ('change', 'null', 'no-event')
CONDITION_FIELDS = ('status', 'goal', 'continuation_ticks', 'path_length_m', 'route_commits', 'trace_digest')
ACQUISITION_FIELDS = ('status', 'path_length_m', 'acquisition_ticks', 'total_ticks')
# Owners that never reached the edited branch in memory-M1 (none raised CueUnavailable).
C1_OWNERS = ([(kind, 'acquisition') for kind in KINDS] + [(kind, c) for kind in KINDS for c in ('no-U', 'swapped')]
             + [('no-event', c) for c in ('own', 'sham')])


def owners(report):
    rows = {}
    for row in report['owners']:
        key = (row['kind'], row['condition'])
        if key in rows:
            raise ValueError('Duplicate owner row %r' % (key,))
        rows[key] = row
    return rows


def control_c1(m1, m2):
    checks = []
    for key in C1_OWNERS:
        old, new = m1.get(key), m2.get(key)
        fields = ACQUISITION_FIELDS if key[1] == 'acquisition' else CONDITION_FIELDS
        if old is None or new is None:
            checks.append({'owner': list(key), 'passed': False, 'reason': 'missing owner row'})
            continue
        diffs = {f: [old.get(f), new.get(f)] for f in fields if old.get(f) != new.get(f)}
        reacquire = new.get('reacquire')
        if not isinstance(reacquire, dict):
            diffs['reacquire'] = [None, reacquire]  # None (e.g. failed acquisition) = not evaluable
        elif reacquire.get('ticks') != 0:
            diffs['reacquire_ticks'] = [0, reacquire.get('ticks')]
        checks.append({'owner': list(key), 'passed': not diffs, 'diffs': diffs})
    return {'passed': all(c['passed'] for c in checks), 'checks': checks}


def gate_sham(m2):
    result = {}
    for kind in KINDS:
        own, sham = m2.get((kind, 'own')), m2.get((kind, 'sham'))
        result[kind] = bool(own and sham and own.get('status') == 'scored' and sham.get('status') == 'scored'
                            and all(own.get(f) == sham.get(f) for f in CONDITION_FIELDS))
    return {'passed': all(result.values()), 'per_kind': result}


def contrasts(m2):
    per_kind = {}
    for kind in KINDS:
        cells = {c: m2.get((kind, c)) for c in ('own', 'no-U', 'swapped')}
        if all(cell and cell.get('status') == 'scored' for cell in cells.values()):
            own = cells['own']['capped_ticks']
            per_kind[kind] = {'own_minus_no_u': own-cells['no-U']['capped_ticks'],
                              'own_minus_swapped': own-cells['swapped']['capped_ticks'],
                              'goal_own_minus_no_u': int(cells['own']['goal'])-int(cells['no-U']['goal']),
                              'goal_own_minus_swapped': int(cells['own']['goal'])-int(cells['swapped']['goal'])}
        else:
            per_kind[kind] = None
    complete = all(per_kind[k] is not None for k in KINDS)
    family = ({name: sum(per_kind[k][name] for k in KINDS)/len(KINDS) for name in per_kind['change']}
              if complete else None)
    return {'per_kind': per_kind, 'family_mean': family}


def analyze(m1_report, m2_report):
    m1, m2 = owners(m1_report), owners(m2_report)
    result = {'schema': 'memory-m2-analysis-v1', 'c1': control_c1(m1, m2)}
    result['g_sham'] = gate_sham(m2)
    result['reacquire'] = {'%s/%s' % key: row.get('reacquire') for key, row in sorted(m2.items())}
    result['failure_reasons'] = {'%s/%s' % key: row.get('supervisor_failure_reason') or row.get('retained_task_failure_reason')
                                 for key, row in sorted(m2.items()) if row.get('goal') is not True}
    result['contrasts_descriptive'] = contrasts(m2)
    if not result['c1']['passed']:
        result['reading'] = 'C1-failed: stop, contrasts not interpreted'
    elif not result['g_sham']['passed']:
        result['reading'] = 'G-sham-failed: contrasts not interpreted'
    elif all(m2.get((kind, c), {}).get('goal') is True for kind in ('change', 'null') for c in ('own', 'sham')):
        result['reading'] = 'R-b: memory contrast measured'
    else:
        result['reading'] = 'R-a: reacquire insufficient'
    result['infrastructure_stop'] = m2_report.get('infrastructure_stop')
    result['unattempted'] = m2_report.get('unattempted')
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('m1_report')
    parser.add_argument('m2_report')
    parser.add_argument('--output')
    args = parser.parse_args(argv)
    with open(args.m1_report) as a, open(args.m2_report) as b:
        result = analyze(json.load(a), json.load(b))
    text = json.dumps(result, indent=1, sort_keys=True)+'\n'
    if args.output:
        with open(args.output, 'x') as stream:
            stream.write(text)
    sys.stdout.write(text)


if __name__ == '__main__':
    main()
