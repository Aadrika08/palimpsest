"""memory-M3 pre-registered analysis (pure; written before any M3 run).

For each row's stage report (report.json owner rows) and the committed 48-row commitment probe, applies
docs/plans/memory-m3-replication-protocol.md:

1. Controls: G-sham (own and sham identical in every kind) and no-event (own, no-U, swapped and sham identical:
   with no cue change the selector and U are never consulted).
2. Completeness: all 12 conditions scored and reached the goal. Otherwise the row is 'incomplete'; contrasts are
   descriptive and failure reasons plus reacquire summaries are listed.
3. Change-kind predictions from the probe's first commitments, for X in {no-U, swapped}:
   own - X == 0 if X commits to own's route; < 0 if X commits to the closure subject and own does not;
   > 0 if own commits to the closure subject and X does not; otherwise unspecified.
   A prediction is checked only when controls pass and the row is complete.

    python scripts/analyze_memory_m3.py PROBE_JSON ROW:REPORT_JSON [ROW:REPORT_JSON ...] [--output OUT.json]
"""
import argparse
import json
import sys

KINDS = ('change', 'null', 'no-event')
CONDITIONS = ('own', 'no-U', 'swapped', 'sham')
FIELDS = ('status', 'goal', 'continuation_ticks', 'path_length_m', 'route_commits', 'trace_digest')


def owners(report):
    rows = {}
    for row in report['owners']:
        key = (row['kind'], row['condition'])
        if key in rows:
            raise ValueError('Duplicate owner row %r' % (key,))
        rows[key] = row
    return rows


def same(a, b):
    return bool(a and b and a.get('status') == 'scored' and b.get('status') == 'scored'
                and all(a.get(f) == b.get(f) for f in FIELDS))


def predicted_sign(commitments, other):
    own, x = commitments['own'], commitments[other]
    if x['route_id'] == own['route_id']:
        return '0'
    if x['closure'] and not own['closure']:
        return '<0'
    if own['closure'] and not x['closure']:
        return '>0'
    return 'unspecified'


def met(sign, value):
    return {'0': value == 0, '<0': value < 0, '>0': value > 0}.get(sign)


def analyze_row(row, report, probe_row):
    cells = owners(report)
    controls = {'g_sham': {k: same(cells.get((k, 'own')), cells.get((k, 'sham'))) for k in KINDS},
                'no_event_identical': all(same(cells.get(('no-event', 'own')), cells.get(('no-event', c)))
                                          for c in CONDITIONS[1:])}
    controls['passed'] = all(controls['g_sham'].values()) and controls['no_event_identical']
    complete = all((cells.get((k, c)) or {}).get('status') == 'scored' and cells[(k, c)].get('goal') is True
                   for k in KINDS for c in CONDITIONS)
    contrasts = {}
    for kind in KINDS:
        own = cells.get((kind, 'own'))
        contrasts[kind] = {('own_minus_' + other.replace('-', '_').lower()):
                           (own['capped_ticks']-cells[(kind, other)]['capped_ticks']
                            if own and own.get('status') == 'scored' and (cells.get((kind, other)) or {}).get('status') == 'scored'
                            else None)
                           for other in ('no-U', 'swapped')}
    predictions = {}
    for other in ('no-U', 'swapped'):
        sign = predicted_sign(probe_row['commitments']['change'], other)
        value = contrasts['change']['own_minus_' + other.replace('-', '_').lower()]
        checked = controls['passed'] and complete and sign != 'unspecified' and value is not None
        predictions['own_minus_' + other.replace('-', '_').lower()] = {
            'predicted': sign, 'observed': value, 'checked': checked, 'met': met(sign, value) if checked else None}
    reading = ('controls-failed: not interpreted' if not controls['passed'] else
               'incomplete: descriptive only' if not complete else
               'complete: predictions ' + ('all met' if all(p['met'] for p in predictions.values() if p['checked'])
                                           else 'not all met'))
    return {'row': row, 'regime': probe_row['regime'], 'change_pattern': probe_row['change_pattern'],
            'controls': controls, 'complete': complete, 'contrasts_change_null_noevent': contrasts,
            'change_predictions': predictions, 'reading': reading,
            'failures': {'%s/%s' % key: {'reason': r.get('supervisor_failure_reason') or r.get('retained_task_failure_reason'),
                                         'status': r.get('status')}
                         for key, r in sorted(cells.items()) if key[1] != 'acquisition' and r.get('goal') is not True},
            'reacquire': {'%s/%s' % key: r.get('reacquire') for key, r in sorted(cells.items())
                          if isinstance(r.get('reacquire'), dict) and r['reacquire'].get('ticks')},
            'infrastructure_stop': report.get('infrastructure_stop'), 'unattempted': report.get('unattempted')}


def analyze(probe, reports):
    rows = {r['row']: r for r in probe['rows']}
    result = {'schema': 'memory-m3-analysis-v1',
              'rows': [analyze_row(row, report, rows[row]) for row, report in sorted(reports.items())]}
    checked = [p for r in result['rows'] for p in r['change_predictions'].values() if p['checked']]
    result['predictions_checked'] = len(checked)
    result['predictions_met'] = sum(1 for p in checked if p['met'])
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('probe')
    parser.add_argument('reports', nargs='+', help='ROW:path/to/report.json')
    parser.add_argument('--output')
    args = parser.parse_args(argv)
    with open(args.probe) as stream:
        probe = json.load(stream)
    reports = {}
    for item in args.reports:
        row, path = item.split(':', 1)
        with open(path) as stream:
            reports[int(row)] = json.load(stream)
    text = json.dumps(analyze(probe, reports), indent=1, sort_keys=True)+'\n'
    if args.output:
        with open(args.output, 'x') as stream:
            stream.write(text)
    sys.stdout.write(text)


if __name__ == '__main__':
    main()
