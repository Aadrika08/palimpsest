"""memory-M4b pre-registered analysis (pure; written before any M4b run): completion of the block-1 census.

Primary: the memory-M4 measures (scripts/analyze_memory_m4.analyze, unchanged) on the 24 rows memory-M4 did not run,
census_order()[24:48], read from EVIDENCE_ROOT/memory-m4b-rNN/family/. A row never launched reads 'not run', a
launched row without a report 'launched, no report'; both stay in every denominator.

Secondary (reported whatever it shows): the full census of development block 1, all 48 rows, combining the
memory-M4 rows (EVIDENCE_ROOT/memory-m4-rNN/) and the memory-M4b rows. Block 1 has 48 rows, so this is the whole
block and no further extension of it exists.

Both use the memory-M4 binding: code protocol e0e73aa5..., report stage 'memory-M4' (the driver is unchanged; the
runner stages are memory-M4b-rNN), block 1, the pinned block-1 probe.

    python scripts/analyze_memory_m4b.py PROBE_JSON EVIDENCE_ROOT [--output OUT.json]
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import analyze_memory_m4 as m4  # noqa: E402
from scripts.probe_memory_commitments import census_order  # noqa: E402

M4_ROWS = tuple(census_order()[:24])
M4B_ROWS = tuple(census_order()[24:48])
CENSUS_ROWS = tuple(census_order())


def collect(evidence_root, rows_by_prefix):
    """Reports, search screens and launched rows for {row: stage-directory prefix}."""
    from scripts import memory_search_sides
    reports, searches, launched = {}, {}, set()
    for row, prefix in rows_by_prefix.items():
        stage_dir = Path(evidence_root)/('%s-r%d' % (prefix, row))
        family = stage_dir/'family'
        if stage_dir.exists():
            launched.add(row)
        if (family/'report.json').exists():
            reports[row] = json.loads((family/'report.json').read_text())
            try:
                searches[row] = memory_search_sides.screen(family)
            except Exception as error:  # noqa: BLE001  a screen failure must not abort the primary measures
                searches[row] = {'error': '%s: %s' % (type(error).__name__, error)}
    return reports, searches, launched


def analyze(probe, evidence_root):
    m4b = collect(evidence_root, {row: 'memory-m4b' for row in M4B_ROWS})
    census = collect(evidence_root, {**{row: 'memory-m4' for row in M4_ROWS}, **{row: 'memory-m4b' for row in M4B_ROWS}})
    primary = m4.analyze(probe, m4b[0], m4b[1], launched=m4b[2], expected_rows=M4B_ROWS)
    secondary = m4.analyze(probe, census[0], census[1], launched=census[2], expected_rows=CENSUS_ROWS)
    return {'schema': 'memory-m4b-analysis-v1', 'block': m4.BLOCK, 'primary_m4b_rows': primary,
            'secondary_block1_census': secondary}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('probe')
    parser.add_argument('evidence_root')
    parser.add_argument('--output')
    args = parser.parse_args(argv)
    raw = Path(args.probe).read_bytes()
    if hashlib.sha256(raw).hexdigest() != m4.PROBE_SHA256:
        raise SystemExit('Probe file sha256 differs from the pinned block-1 probe')
    text = json.dumps(analyze(json.loads(raw), args.evidence_root), indent=1, sort_keys=True)+'\n'
    if args.output:
        with open(args.output, 'x') as stream:
            stream.write(text)
    sys.stdout.write(text)


if __name__ == '__main__':
    main()
