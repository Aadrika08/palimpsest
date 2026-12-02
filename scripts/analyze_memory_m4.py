"""memory-M4 pre-registered analysis (pure; written before any M4 run): census of development block 1.

The sample is the first 24 rows of the pre-registered block-1 order (disk-limited). Per row, the memory-M3 per-row logic (scripts/analyze_memory_m3.analyze_row) with the M4 binding (row, code protocol,
stage, block 1, pinned block-1 probe). Across the 24 sampled rows (a row never launched reads 'not run', a launched
row without a report reads 'launched, no report'; both stay in every denominator), the primary measures are:

* the count of rows at each reading;
* completion: rows reading 'complete' out of the 24 sampled rows, with an exact Clopper-Pearson 95% interval;
* probe/native first-commitment agreement over all kind x condition cells of reported rows;
* signed change-kind predictions: specified / checked / met, with the row as the unit (one closure trajectory per row);
  '0' predictions are determinism checks, reported separately.

Secondary: reacquire searches per owner and the long-way rate from scripts/memory_search_sides.py (pure, from the
recorded pose plus case geometry). null and no-event contrasts are descriptive.

    python scripts/analyze_memory_m4.py PROBE_JSON EVIDENCE_ROOT [--output OUT.json]

EVIDENCE_ROOT holds memory-m4-rNN/family/ for each run row.
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import analyze_memory_m3 as m3  # noqa: E402

SAMPLE_SIZE = 24  # first rows of the pre-registered census order; disk-limited (protocol)
from scripts.probe_memory_commitments import census_order  # noqa: E402
EXPECTED_ROWS = tuple(census_order()[:SAMPLE_SIZE])
BLOCK = 1
EXPECTED_PROTOCOL_SHA256 = 'e0e73aa5756dfb0a11f54fd856fd0fa1f33ecc779aebb0fe791bd8dc65420b36'
EXPECTED_STAGE = 'memory-M4'
PROBE_SHA256 = '1f9e30070aec9388f3379a5d0f3bf0b13f5fd4839e0ed3fe6bbf775af81463c7'  # docs/reports/memory-m4/commitment-probe-block1.json


def clopper_pearson(k, n, alpha=.05):
    if n == 0:
        return [None, None]

    def cdf(x, p):
        return sum(math.comb(n, i)*p**i*(1-p)**(n-i) for i in range(x+1))

    def solve(f):
        lo, hi = 0., 1.
        for _ in range(100):
            mid = (lo+hi)/2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo+hi)/2
    lower = 0. if k == 0 else solve(lambda p: 1-cdf(k-1, p) < alpha/2)
    upper = 1. if k == n else solve(lambda p: cdf(k, p) > alpha/2)
    return [lower, upper]


def all_cell_agreement(report, probe_row):
    cells = m3.owners(report)
    result = {'checked': 0, 'agree': 0, 'mismatches': []}
    for kind in m3.KINDS:
        for condition in m3.CONDITIONS:
            commits = (cells.get((kind, condition)) or {}).get('route_commits') or []
            if not commits:
                continue
            result['checked'] += 1
            if commits[0].get('route_id') == probe_row['commitments'][kind][condition]['route_id']:
                result['agree'] += 1
            else:
                result['mismatches'].append([kind, condition])
    return result


def analyze(probe, reports, searches=None, *, launched=None, expected_rows=EXPECTED_ROWS, block=BLOCK,
            protocol_sha256=EXPECTED_PROTOCOL_SHA256, stage=EXPECTED_STAGE):
    if probe.get('block', 0) != block:
        raise ValueError('Probe is not of block %d' % block)
    if set(reports)-set(expected_rows):
        raise ValueError('Unexpected rows %r' % sorted(set(reports)-set(expected_rows)))
    probe_rows = {r['row']: r for r in probe['rows']}
    rows, agreement = [], {'checked': 0, 'agree': 0, 'mismatches': []}
    for row in expected_rows:
        if row not in reports:
            rows.append({'row': row, 'reading': 'launched, no report' if row in (launched or ()) else 'not run'})
            continue
        report = reports[row]
        if (report.get('family') or {}).get('block') != block:
            raise ValueError('Report of row %d is not block %d' % (row, block))
        result = m3.analyze_row(row, report, probe_rows[row], protocol_sha256=protocol_sha256, stage=stage)
        cells = all_cell_agreement(report, probe_rows[row])
        result['all_cell_agreement'] = cells
        agreement['checked'] += cells['checked']
        agreement['agree'] += cells['agree']
        agreement['mismatches'] += [[row]+m for m in cells['mismatches']]
        if searches is not None and row in searches:
            found = searches[row]
            result['search_sides'] = ({'error': found['error']} if 'error' in found else
                                      {k: found[k] for k in ('distinct_episodes', 'distinct_long_way', 'distinct_search_ticks')})
        rows.append(result)
    readings = {}
    for r in rows:
        readings[r['reading']] = readings.get(r['reading'], 0)+1
    complete = sum(r['reading'] == 'complete' for r in rows)
    predictions = [p for r in rows for p in r.get('change_predictions', {}).values()]
    substantive = [p for p in predictions if p['role'] == 'substantive']
    determinism = [p for p in predictions if p['role'] == 'determinism-check']
    specified = sum(1 for row in expected_rows for other in ('no-U', 'swapped')
                    if m3.predicted_sign(probe_rows[row]['commitments']['change'], other) in ('<0', '>0'))
    row_level = [r for r in rows if r.get('change_predictions')
                 and any(p['role'] == 'substantive' and p['checked'] for p in r['change_predictions'].values())]
    with_search = [r['search_sides'] for r in rows if 'search_sides' in r and 'error' not in r['search_sides']]
    return {'schema': 'memory-m4-analysis-v1', 'block': block, 'rows': rows, 'readings': readings,
            'completion': {'complete': complete, 'of': len(expected_rows),
                           'clopper_pearson_95': clopper_pearson(complete, len(expected_rows))},
            'probe_native_agreement_all_cells': agreement,
            'substantive_predictions': {'specified': specified, 'checked': sum(p['checked'] for p in substantive),
                                        'met': sum(1 for p in substantive if p['met'])},
            'rows_with_all_substantive_met': sum(1 for r in row_level
                                                 if all(p['met'] for p in r['change_predictions'].values()
                                                        if p['role'] == 'substantive' and p['checked'])),
            'rows_with_substantive_checked': len(row_level),
            'determinism_checks': {'checked': sum(p['checked'] for p in determinism),
                                   'met': sum(1 for p in determinism if p['met'])},
            'searches': {'rows_screened': len(with_search),
                         'rows_screen_error': sum(1 for r in rows if 'error' in r.get('search_sides', {})),
                         'distinct_episodes': sum(s['distinct_episodes'] for s in with_search),
                         'distinct_long_way': sum(s['distinct_long_way'] for s in with_search),
                         'distinct_search_ticks': sum(s['distinct_search_ticks'] for s in with_search)}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('probe')
    parser.add_argument('evidence_root')
    parser.add_argument('--output')
    args = parser.parse_args(argv)
    raw = Path(args.probe).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PROBE_SHA256:
        raise SystemExit('Probe file sha256 differs from the pinned block-1 probe')
    from scripts import memory_search_sides
    reports, searches, launched = {}, {}, set()
    for row in EXPECTED_ROWS:
        stage_dir = Path(args.evidence_root)/('memory-m4-r%d' % row)
        family = stage_dir/'family'
        if stage_dir.exists():
            launched.add(row)
        if (family/'report.json').exists():
            reports[row] = json.loads((family/'report.json').read_text())
            try:
                searches[row] = memory_search_sides.screen(family)
            except Exception as error:  # noqa: BLE001  a screen failure must not abort the primary measures
                searches[row] = {'error': '%s: %s' % (type(error).__name__, error)}
    text = json.dumps(analyze(json.loads(raw), reports, searches, launched=launched), indent=1, sort_keys=True)+'\n'
    if args.output:
        with open(args.output, 'x') as stream:
            stream.write(text)
    sys.stdout.write(text)


if __name__ == '__main__':
    main()
