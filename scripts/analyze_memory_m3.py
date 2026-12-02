"""memory-M3 pre-registered analysis (pure; written before any M3 run; revised by the pre-GO review).

For each row's stage report (report.json) and the committed 48-row commitment probe, applies
docs/plans/memory-m3-replication-protocol.md in this order:

0. Binding: the report's family row, code protocol and stage must equal the expected ones; the probe file sha256
   must equal PROBE_SHA256 (checked in main). Rows are exactly EXPECTED_ROWS; a row without a report is 'not run'.
1. Infrastructure: a stage stop, unattempted owners or a non-complete stage reads
   'incomplete: stopped/unattempted' (a search-caused bypass is pre-registered as incomplete).
2. Probe/native agreement: each change-kind condition's first native route commitment must equal the probe's;
   otherwise 'probe/native mismatch: not interpreted'.
3. Controls: G-sham (own and sham identical in every kind) and no-event identity (own, no-U, swapped, sham).
4. Completeness: all 12 conditions scored and reached the goal; otherwise 'incomplete: descriptive only'.
5. Change-kind predictions from the probe's first commitments, for X in {no-U, swapped}:
   '<0' if X commits to the closure subject and own does not; '>0' in the reverse case; '0' if X commits to own's
   route; otherwise unspecified. Signed predictions ('<0'/'>0') are the substantive tally; '0' predictions are a
   separate determinism/specificity check and are not counted as replications.

    python scripts/analyze_memory_m3.py PROBE_JSON ROW:REPORT_JSON [ROW:REPORT_JSON ...] [--output OUT.json]
"""
import argparse
import hashlib
import json
import sys

KINDS = ('change', 'null', 'no-event')
CONDITIONS = ('own', 'no-U', 'swapped', 'sham')
FIELDS = ('status', 'goal', 'continuation_ticks', 'path_length_m', 'route_commits', 'trace_digest')
EXPECTED_ROWS = (9, 42, 17)
EXPECTED_PROTOCOL_SHA256 = '3e9832cf1413aba03c2ca909a158bd3fc72b5e10fef8d600f58b1d301682e217'
EXPECTED_STAGE = 'memory-M3'
PROBE_SHA256 = '01dd4ff4659d9e3e4be67d1fc14cc1a5664fae344e3f509761a643b57ca94e8d'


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


def name(other):
    return 'own_minus_' + other.replace('-', '_').lower()


def analyze_row(row, report, probe_row, *, protocol_sha256=EXPECTED_PROTOCOL_SHA256, stage=EXPECTED_STAGE):
    if (report.get('family') or {}).get('row') != row or report.get('protocol_sha256') != protocol_sha256 \
            or report.get('stage') != stage or probe_row['row'] != row:
        raise ValueError('Report/probe does not bind row %r, protocol and stage' % row)
    cells = owners(report)
    infrastructure = bool(report.get('infrastructure_stop') or report.get('unattempted') or report.get('status') != 'complete')
    commits = {c: ((cells.get(('change', c)) or {}).get('route_commits') or [{}])[0].get('route_id') for c in CONDITIONS}
    probe_commits = {c: probe_row['commitments']['change'][c]['route_id'] for c in CONDITIONS}
    agreement = {c: commits[c] == probe_commits[c] for c in CONDITIONS if commits[c] is not None}
    precommit_failure = any(commits[c] is None and (cells.get(('change', c)) or {}).get('status') == 'scored'
                            and cells[('change', c)].get('goal') is not True for c in CONDITIONS)
    controls = {'g_sham': {k: same(cells.get((k, 'own')), cells.get((k, 'sham'))) for k in KINDS},
                'no_event_identical': all(same(cells.get(('no-event', 'own')), cells.get(('no-event', c)))
                                          for c in CONDITIONS[1:])}
    controls['passed'] = all(controls['g_sham'].values()) and controls['no_event_identical']
    complete = all((cells.get((k, c)) or {}).get('status') == 'scored' and cells[(k, c)].get('goal') is True
                   for k in KINDS for c in CONDITIONS)
    contrasts = {}
    for kind in KINDS:
        own = cells.get((kind, 'own'))
        contrasts[kind] = {name(other): (own['capped_ticks']-cells[(kind, other)]['capped_ticks']
                                         if own and own.get('status') == 'scored'
                                         and (cells.get((kind, other)) or {}).get('status') == 'scored' else None)
                           for other in ('no-U', 'swapped')}
    if infrastructure:
        reading = 'incomplete: stopped/unattempted'
    elif precommit_failure:
        reading = 'incomplete: descriptive only'
    elif not all(agreement.values()) or len(agreement) != len(CONDITIONS):
        reading = 'probe/native mismatch: not interpreted'
    elif not controls['passed']:
        reading = 'controls-failed: not interpreted'
    elif not complete:
        reading = 'incomplete: descriptive only'
    else:
        reading = 'complete'
    predictions = {}
    for other in ('no-U', 'swapped'):
        sign = predicted_sign(probe_row['commitments']['change'], other)
        value = contrasts['change'][name(other)]
        checked = reading == 'complete' and sign != 'unspecified' and value is not None
        predictions[name(other)] = {'predicted': sign, 'observed': value, 'checked': checked,
                                    'role': 'determinism-check' if sign == '0' else 'substantive',
                                    'met': met(sign, value) if checked else None}
    return {'row': row, 'regime': probe_row['regime'], 'change_pattern': probe_row['change_pattern'],
            'reading': reading, 'infrastructure_stop': report.get('infrastructure_stop'),
            'unattempted': report.get('unattempted'), 'probe_native_agreement': agreement,
            'controls': controls, 'complete': complete, 'contrasts': contrasts, 'change_predictions': predictions,
            'failures': {'%s/%s' % key: {'reason': r.get('supervisor_failure_reason') or r.get('retained_task_failure_reason'),
                                         'status': r.get('status')}
                         for key, r in sorted(cells.items()) if key[1] != 'acquisition' and r.get('goal') is not True},
            'reacquire': {'%s/%s' % key: r.get('reacquire') for key, r in sorted(cells.items())
                          if isinstance(r.get('reacquire'), dict) and r['reacquire'].get('ticks')}}


def analyze(probe, reports, *, expected_rows=EXPECTED_ROWS, **binding):
    if set(reports) - set(expected_rows):
        raise ValueError('Unexpected rows %r' % sorted(set(reports)-set(expected_rows)))
    probe_rows = {r['row']: r for r in probe['rows']}
    rows = [analyze_row(row, reports[row], probe_rows[row], **binding) if row in reports
            else {'row': row, 'reading': 'not run'} for row in expected_rows]
    predictions = [p for r in rows for p in r.get('change_predictions', {}).values()]
    substantive = [p for p in predictions if p['role'] == 'substantive']
    checks = [p for p in predictions if p['role'] == 'determinism-check']
    specified = sum(1 for row in expected_rows for other in ('no-U', 'swapped')
                    if predicted_sign(probe_rows[row]['commitments']['change'], other) in ('<0', '>0'))
    return {'schema': 'memory-m3-analysis-v2', 'rows': rows,
            'substantive_predictions': {'specified': specified, 'checked': sum(p['checked'] for p in substantive),
                                        'met': sum(1 for p in substantive if p['met'])},
            'determinism_checks': {'checked': sum(p['checked'] for p in checks),
                                   'met': sum(1 for p in checks if p['met'])}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('probe')
    parser.add_argument('reports', nargs='+', help='ROW:path/to/report.json')
    parser.add_argument('--output')
    args = parser.parse_args(argv)
    with open(args.probe, 'rb') as stream:
        raw = stream.read()
    if hashlib.sha256(raw).hexdigest() != PROBE_SHA256:
        raise SystemExit('Probe file sha256 differs from the pinned probe')
    reports = {}
    for item in args.reports:
        row, path = item.split(':', 1)
        with open(path) as stream:
            reports[int(row)] = json.load(stream)
    text = json.dumps(analyze(json.loads(raw), reports), indent=1, sort_keys=True)+'\n'
    if args.output:
        with open(args.output, 'x') as stream:
            stream.write(text)
    sys.stdout.write(text)


if __name__ == '__main__':
    main()
