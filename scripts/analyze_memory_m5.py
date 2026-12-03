"""memory-M5 pre-registered analysis (pure; written before any M5 run): does the exit-orbit escape fix the orbit?

Rows: block-1 rows 12, 20, 22 and 40, the rows in which the exact replay screen
(docs/reports/memory-m5/escape-screen.json) found an owner whose recorded run meets the escape trigger. Every other
block-1 row is provably unchanged by the escape runtime and is not rerun.

Pre-registered measures (EVIDENCE_ROOT/memory-m5-rNN/family/ against the memory-M4/M4b runs of the same rows):
  S  screen agreement: in each row, the owners with any memory_escape decision are exactly the screen's diverging
     owners, and each one's first memory_escape tick equals the screen's predicted tick;
  I  identity: every non-diverging owner has the same trace_digest, continuation_ticks, capped_ticks, goal and
     acquisition_ticks as its memory-M4/M4b run;
  C  completion: rows 12 and 22 (incomplete in memory-M4) read complete; rows 20 and 40 still read complete;
  P  signed predictions: all six memory-M4 signed (< 0) change-kind predictions of the four rows (analyze_memory_m4
     measures, M5 binding) are checked and met. The '= 0' determinism checks are reported separately; I covers them.
Verdict. S and I are the premise (the screen and deterministic replay). If either fails, or a row has no report or an
infrastructure stop, a status other than complete or unattempted owners, the verdict is 'inconclusive'. Otherwise the fix is 'supported' iff C and P hold, and 'not
supported' if not; the RESULT says which part failed.

Descriptive (reported whatever it shows): for each diverging owner, goal, continuation ticks and escape starts, next
to its memory-M4/M4b run; the change-kind contrasts of the four rows, next to memory-M4/M4b.

    python scripts/analyze_memory_m5.py PROBE_JSON SCREEN_JSON EVIDENCE_ROOT [--output OUT.json]
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import analyze_memory_m4 as m4  # noqa: E402
from scripts import memory_m5_family as m5  # noqa: E402

ROWS = (12, 20, 22, 40)
BASE_PREFIX = {12: 'memory-m4', 20: 'memory-m4', 22: 'memory-m4', 40: 'memory-m4b'}
IDENTITY_FIELDS = ('trace_digest', 'continuation_ticks', 'capped_ticks', 'goal', 'acquisition_ticks')
SIGNED_PREDICTIONS = 6  # rows 12 (2), 20 (1), 22 (2), 40 (1)


def first_escape_tick(family, run_id):
    if run_id is None:  # an unattempted owner has no run
        return 'no recording'
    path = Path(family)/'runs'/run_id/'recording/events.jsonl'
    if not path.exists():
        return 'no recording'
    for line in open(path):
        if '"memory_escape"' in line:
            event = json.loads(line)
            if event['kind'] == 'memory_decision' and event['detail'].get('kind') == 'memory_escape':
                return event['tick']
    return None


def analyze(probe, screen, evidence_root):
    if screen.get('diverging_rows') != list(ROWS):
        raise ValueError('Screen does not name the M5 rows')
    reports, launched, rows = {}, set(), []
    support, premise_broken = {'S': True, 'I': True, 'C': True}, []
    for row in ROWS:
        stage_dir = Path(evidence_root)/('memory-m5-r%d' % row)
        family = stage_dir/'family'
        if stage_dir.exists():
            launched.add(row)
        if not (family/'report.json').exists():
            support['C'] = False
            premise_broken.append('row %d has no report' % row)
            continue
        report = reports[row] = json.loads((family/'report.json').read_text())
        if (report.get('infrastructure_stop') is not None or report.get('status') != 'complete'
                or report.get('unattempted')):
            premise_broken.append('row %d infrastructure stop, incomplete status or unattempted owners' % row)
        base = json.loads((Path(evidence_root)/('%s-r%d' % (BASE_PREFIX[row], row))/'family/report.json').read_text())
        base_owners = {o['label']: o for o in base['owners']}
        predicted = {d['label']: d['tick'] for d in screen['diverging_owners'][str(row)]}
        owners = []
        for o in report['owners']:
            tick = first_escape_tick(family, o['run_id'])
            b = base_owners[o['label']]
            entry = {'label': o['label'], 'diverged': tick is not None, 'first_escape_tick': tick,
                     'predicted_tick': predicted.get(o['label']), 'goal': o.get('goal'),
                     'continuation_ticks': o.get('continuation_ticks'), 'base_goal': b.get('goal'),
                     'base_continuation_ticks': b.get('continuation_ticks'),
                     'base_failure_reason': b.get('supervisor_failure_reason'),
                     'failure_reason': o.get('supervisor_failure_reason'), 'escape': o.get('escape')}
            if tick != predicted.get(o['label']):
                entry['screen_mismatch'] = True
                support['S'] = False
            if o['label'] not in predicted:
                same = all(o.get(k) == b.get(k) for k in IDENTITY_FIELDS)
                entry['identical_to_base'] = same
                support['I'] &= same
            owners.append(entry)
        rows.append({'row': row, 'base_stage_prefix': BASE_PREFIX[row], 'owners': owners})
    measures = m4.analyze(probe, reports, launched=launched, expected_rows=ROWS, block=1,
                          protocol_sha256=m5.PROTOCOL_SHA256, stage=m5.STAGE)
    readings = {r['row']: r['reading'] for r in measures['rows']}
    support['C'] &= all(readings.get(row) == 'complete' for row in ROWS)
    checked = measures['substantive_predictions']
    support['P'] = (checked['specified'] == checked['checked'] == checked['met'] == SIGNED_PREDICTIONS)
    if not (support['S'] and support['I']):
        premise_broken.append('screen agreement (S) or identity (I) failed')
    verdict = ('inconclusive' if premise_broken else 'supported' if support['C'] and support['P'] else 'not supported')
    return {'schema': 'memory-m5-analysis-v1', 'rows': list(ROWS), 'support': support, 'verdict': verdict,
            'premise_broken': premise_broken, 'readings': readings, 'measures': measures, 'owners': rows}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('probe')
    parser.add_argument('screen')
    parser.add_argument('evidence_root')
    parser.add_argument('--output')
    args = parser.parse_args(argv)
    raw = Path(args.probe).read_bytes()
    if hashlib.sha256(raw).hexdigest() != m4.PROBE_SHA256:
        raise SystemExit('Probe file sha256 differs from the pinned block-1 probe')
    screen_raw = Path(args.screen).read_bytes()
    pinned = json.loads((Path(__file__).resolve().parents[1]/'docs/plans/memory-m5-exit-orbit-protocol.json').read_text())
    if hashlib.sha256(screen_raw).hexdigest() != pinned['escape_screen']['sha256']:
        raise SystemExit('Screen file sha256 differs from the protocol pin')
    result = analyze(json.loads(raw), json.loads(screen_raw), args.evidence_root)
    text = json.dumps(result, indent=1, sort_keys=True)+'\n'
    if args.output:
        with open(args.output, 'x') as stream:
            stream.write(text)
    sys.stdout.write(text)


if __name__ == '__main__':
    main()
