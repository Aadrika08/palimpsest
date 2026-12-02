"""memory-M4 batch launcher: one runner stage per block-1 row, in the pre-registered order, once each.

Before each row: the tree is clean at the decision's head, every MANIFEST pin matches, the previous launched row's
receipt is complete/drained/rc 0/no survivors with exactly one charged ledger row, and this row has no evidence
directory and no ledger row. Then it writes the row's GO record from computed hashes and runs the row once.
Any refusal, a bad receipt, low disk or an unexpected exception writes HALT and exits; natural row outcomes never
stop the batch (but a driver infrastructure stop returns rc 1 and halts). A row whose directory already exists is
never relaunched; on resume each such row must have a good receipt or be listed in the decision's
reviewed_halted_rows. The would-be GO is validated with run_research_stage.load_go before any directory is made.

    python scripts/run_memory_m4_batch.py --decision EVIDENCE/memory-m4-batch/go-decision.json [--dry-run]

The decision lives outside the repository (it records the tree head).
"""
import argparse
import fcntl
import shutil
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

W = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(W))
from scripts.probe_memory_commitments import census_order  # noqa: E402

EB = Path('/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence')
LEDGER = Path('/home/utkarsh/.local/state/palimpsest/research-ledger.jsonl')
PY = '/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python'
ASSETS = '/home/utkarsh/Work/shraddha/palimpsest/data/assets/flynn'
BATCH = EB/'memory-m4-batch'
SAMPLE_SIZE = 24  # disk: about 1.2 GiB per row, 44 GiB free, driver floor 10 GiB (pre-registered)
HASHED = {'protocol_sha256': 'docs/plans/memory-m4-census-protocol.json',
          'protocol_md_sha256': 'docs/plans/memory-m4-census-protocol.md',
          'manifest_sha256': 'docs/reports/memory-m4/MANIFEST.md',
          'runtime_sha256': 'src/palimpsest/memory_decision_reacquire.py',
          'analysis_sha256': 'scripts/analyze_memory_m4.py',
          'probe_sha256': 'docs/reports/memory-m4/commitment-probe-block1.json',
          'launcher_sha256': 'scripts/run_memory_m4_batch.py'}


def sha(path):
    return hashlib.sha256((W/path).read_bytes()).hexdigest()


def log(**entry):
    BATCH.mkdir(exist_ok=True)
    with (BATCH/'batch.jsonl').open('a') as stream:
        stream.write(json.dumps(dict(entry, at=time.time()))+'\n')


def halt(reason, **detail):
    log(event='halt', reason=reason, **detail)
    (BATCH/'HALT').write_text(json.dumps({'reason': reason, **detail})+'\n')
    raise SystemExit('HALT: '+reason)


def ledger_rows(stage):
    if not LEDGER.exists():
        return []
    rows = [json.loads(line) for line in LEDGER.read_text().splitlines() if line.strip()]
    return [r for r in rows if r.get('stage') == stage]


MIN_FREE_BYTES = int(11.5*2**30)  # driver start floor 10 GiB + one row's ~1.2 GiB raw evidence
CODE_PROTOCOL_SHA256 = 'e0e73aa5756dfb0a11f54fd856fd0fa1f33ecc779aebb0fe791bd8dc65420b36'


def row_go(decision, decision_path, row):
    go = {k: v for k, v in decision.items() if k not in ('note', 'reviewed_halted_rows')}
    go.update(stage='memory-M4-r%d' % row, row=row,
              batch_decision_sha256=hashlib.sha256(decision_path.read_bytes()).hexdigest())
    return go


def validate_go(go, row):
    sys.path.insert(0, str(W/'scripts'))
    import run_research_stage
    tmp = BATCH/('.go-check-r%d.json' % row)
    tmp.write_text(json.dumps(go))
    try:
        run_research_stage.load_go(str(tmp), 'memory', 'memory-M4-r%d' % row)
    finally:
        tmp.unlink()
    if (go.get('lane'), go.get('code_protocol_sha256'), go.get('cpu_quota_k'), go.get('row')) != \
            ('memory', CODE_PROTOCOL_SHA256, 1, row):
        raise ValueError('GO record fields do not bind memory/M4 code protocol/k=1/row')


def preflight(decision):
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=W, text=True).strip()
    dirty = subprocess.check_output(['git', 'status', '--porcelain'], cwd=W, text=True).strip()
    if head != decision['current_tree_head'] or dirty:
        halt('tree not clean at decision head', head=head, dirty=dirty[:500])
    manifest = (W/'docs/reports/memory-m4/MANIFEST.md').read_text()
    bad = [p for p, s in re.findall(r'\| `([^`]+)` \| `([0-9a-f]{64})` \|', manifest) if sha(p) != s]
    if bad:
        halt('manifest pin mismatch', paths=bad)
    for key, path in HASHED.items():
        if decision[key] != sha(path):
            halt('decision hash mismatch', key=key)


def receipt_ok(row):
    path = EB/('memory-m4-r%d' % row)/'receipt/receipt.json'
    if not path.exists():
        return False, 'no receipt'
    receipt = json.loads(path.read_text())
    charged = [r for r in ledger_rows('memory-M4-r%d' % row) if r.get('event') == 'charged']
    ok = (receipt.get('complete') is True and receipt.get('drained') is True and receipt.get('returncode') == 0
          and receipt.get('survivors_killed') == [] and len(charged) == 1)
    return ok, {k: receipt.get(k) for k in ('complete', 'drained', 'returncode', 'survivors_killed')} | {'charged_rows': len(charged)}


def command(row):
    E = EB/('memory-m4-r%d' % row)
    return [PY, str(W/'scripts/run_research_stage.py'), '--lane', 'memory', '--stage', 'memory-M4-r%d' % row,
            '--cpu-quota-k', '1', '--runtime-max-sec', '1795', '--worst-case-cpu', '1800', '--ledger', str(LEDGER),
            '--go-record', str(E/('go-M4-r%d.json' % row)), '--receipt-dir', str(E/'receipt'), '--',
            '/usr/bin/env', 'PYTHONDONTWRITEBYTECODE=1', 'CUDA_VISIBLE_DEVICES=', 'MUJOCO_GL=egl', 'OMP_NUM_THREADS=1',
            'OPENBLAS_NUM_THREADS=1', 'MKL_NUM_THREADS=1', 'NUMEXPR_NUM_THREADS=1',
            'PYTHONPATH=%s/src:%s/scripts' % (W, W), PY, '-B', str(W/'scripts/memory_m4_family.py'),
            '--stage', 'family', '--row', str(row), '--repo', str(W), '--assets', ASSETS,
            '--output', str(E/'family'), '--phase-root', str(E)]


def run(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--decision', required=True)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    decision_path = Path(args.decision).resolve()
    decision = json.loads(decision_path.read_text())
    if decision.get('decision') != 'GO' or decision.get('stage') != 'memory-M4':
        raise SystemExit('Not a memory-M4 GO decision')
    if (BATCH/'HALT').exists():
        raise SystemExit('HALT present; review and remove it before resuming')
    reviewed = set(decision.get('reviewed_halted_rows', []))
    preflight(decision)
    for row in census_order()[:SAMPLE_SIZE]:
        E = EB/('memory-m4-r%d' % row)
        if E.exists():  # launched before; never relaunched. A bad one must be listed as reviewed to continue.
            ok, detail = receipt_ok(row)
            if not ok and row not in reviewed:
                halt('earlier row not complete and not reviewed', row=row, detail=detail)
            continue
        if ledger_rows('memory-M4-r%d' % row):
            halt('ledger already has this stage', row=row)
        preflight(decision)
        go = row_go(decision, decision_path, row)
        validate_go(go, row)
        if shutil.disk_usage(EB).free < MIN_FREE_BYTES:
            halt('free disk below the row floor', row=row, free=shutil.disk_usage(EB).free)
        if args.dry_run:
            log(event='dry-run', row=row, command=command(row))
            print(json.dumps({'row': row, 'command': command(row), 'go': go}))
            return 0
        E.mkdir()
        (E/('go-M4-r%d.json' % row)).write_text(json.dumps(go, indent=1)+'\n')
        log(event='launch', row=row)
        with (BATCH/('r%d.log' % row)).open('w') as out:
            rc = subprocess.call(command(row), stdout=out, stderr=subprocess.STDOUT, cwd=W)
        ok, detail = receipt_ok(row)
        log(event='done', row=row, rc=rc, receipt_ok=ok, detail=detail)
        if rc != 0 or not ok:
            halt('row stage not complete', row=row, rc=rc, detail=detail)
    log(event='batch-complete')
    return 0


def main(argv=None):
    """One launcher at a time (file lock); any unexpected exception writes HALT."""
    BATCH.mkdir(exist_ok=True)
    with (BATCH/'lock').open('w') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit('Another memory-M4 launcher holds the lock')
        try:
            return run(argv)
        except SystemExit:
            raise
        except Exception as error:  # noqa: BLE001
            halt('launcher exception', error='%s: %s' % (type(error).__name__, error))


if __name__ == '__main__':
    sys.exit(main())
