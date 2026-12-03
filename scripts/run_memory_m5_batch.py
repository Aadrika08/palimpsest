"""memory-M5 batch launcher: block-1 rows 12, 20, 22 and 40 under the exit-orbit escape runtime, once each.

DECLARED-EDIT COPY of scripts/run_memory_m4b_batch.py (untouched); tests/test_memory_m5.py pins the exact diff.
Edits: ROWS = (12, 20, 22, 40), the rows the exact replay screen (docs/reports/memory-m5/escape-screen.json) says
diverge; stage memory-M5-rNN, evidence memory-m5-rNN, batch dir memory-m5-batch, decision stage memory-M5; HASHED
paths of the M5 protocol, manifest, escape runtime, analysis and launcher; driver scripts/memory_m5_family.py and its
code protocol; preflight also requires the upstream/fly-gym submodule initialised and clean at UPSTREAM_PIN. The
host stop rules of memory-M4b are kept unchanged.

    python scripts/run_memory_m5_batch.py --decision EVIDENCE/memory-m5-batch/go-decision.json [--dry-run]

memory-M4b docstring follows.
memory-M4b batch launcher: the remaining 24 block-1 rows (census_order()[24:48]), in order, once each.

DECLARED-EDIT COPY of scripts/run_memory_m4_batch.py (untouched); tests/test_memory_m4b.py pins the exact diff.
Edits: ROWS = census_order()[24:48] (the first 24 rows, run by memory-M4, are refused); stage memory-M4b-rNN,
evidence memory-m4b-rNN, batch dir memory-m4b-batch, decision stage memory-M4b; HASHED paths of the M4b protocol,
manifest (whose pins preflight checks), analysis and launcher; host stop rules: HALT before a row unless on AC power, and HALT after a row whose
charged CPU per recorded tick exceeds MAX_CPU_MS_PER_TICK (the slow host regime of memory-M4).

    python scripts/run_memory_m4b_batch.py --decision EVIDENCE/memory-m4b-batch/go-decision.json [--dry-run]

memory-M4 docstring follows.
memory-M4 batch launcher: one runner stage per block-1 row, in the pre-registered order, once each.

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
BATCH = EB/'memory-m5-batch'
ROWS = (12, 20, 22, 40)  # the rows the exact replay screen says diverge (protocol: memory-m5)
AC_ONLINE = Path('/sys/class/power_supply/ACAD/online')
MAX_CPU_MS_PER_TICK = 60.0  # memory-M4, per owner tick: 39.6-45.3 ms (fast regime), 71.7-84.5 ms (slow regime)
HASHED = {'protocol_sha256': 'docs/plans/memory-m5-exit-orbit-protocol.json',
          'protocol_md_sha256': 'docs/plans/memory-m5-exit-orbit-protocol.md',
          'manifest_sha256': 'docs/reports/memory-m5/MANIFEST.md',
          'runtime_sha256': 'src/palimpsest/memory_decision_escape.py',
          'analysis_sha256': 'scripts/analyze_memory_m5.py',
          'probe_sha256': 'docs/reports/memory-m4/commitment-probe-block1.json',
          'launcher_sha256': 'scripts/run_memory_m5_batch.py'}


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
UPSTREAM_PIN = '8d964599119b420de67ee259434d273651a1a76d'  # palimpsest.assets.UPSTREAM_COMMIT
CODE_PROTOCOL_SHA256 = '19c3ac2f2f0eea17303f08e785f6753f7a162ad112b05c83ec2c632cb4e68879'


def row_go(decision, decision_path, row):
    if row not in ROWS:
        raise ValueError('Row %r is not a memory-M5 row' % row)
    go = {k: v for k, v in decision.items() if k not in ('note', 'reviewed_halted_rows')}
    go.update(stage='memory-M5-r%d' % row, row=row,
              batch_decision_sha256=hashlib.sha256(decision_path.read_bytes()).hexdigest())
    return go


def validate_go(go, row):
    sys.path.insert(0, str(W/'scripts'))
    import run_research_stage
    tmp = BATCH/('.go-check-r%d.json' % row)
    tmp.write_text(json.dumps(go))
    try:
        run_research_stage.load_go(str(tmp), 'memory', 'memory-M5-r%d' % row)
    finally:
        tmp.unlink()
    if (go.get('lane'), go.get('code_protocol_sha256'), go.get('cpu_quota_k'), go.get('row')) != \
            ('memory', CODE_PROTOCOL_SHA256, 1, row):
        raise ValueError('GO record fields do not bind memory/M5 code protocol/k=1/row')


def preflight(decision):
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=W, text=True).strip()
    dirty = subprocess.check_output(['git', 'status', '--porcelain'], cwd=W, text=True).strip()
    if head != decision['current_tree_head'] or dirty:
        halt('tree not clean at decision head', head=head, dirty=dirty[:500])
    fly_dir = W/'upstream/fly-gym'
    fly = (subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=fly_dir, text=True).strip()
           if (fly_dir/'.git').exists() else None)  # an uninitialised submodule is invisible to git status
    if fly != UPSTREAM_PIN or subprocess.check_output(['git', 'status', '--porcelain'], cwd=fly_dir, text=True).strip():
        halt('upstream fly-gym not initialised and clean at its pin', head=fly)
    manifest = (W/'docs/reports/memory-m5/MANIFEST.md').read_text()
    bad = [p for p, s in re.findall(r'\| `([^`]+)` \| `([0-9a-f]{64})` \|', manifest) if sha(p) != s]
    if bad:
        halt('manifest pin mismatch', paths=bad)
    for key, path in HASHED.items():
        if decision[key] != sha(path):
            halt('decision hash mismatch', key=key)


def receipt_ok(row):
    path = EB/('memory-m5-r%d' % row)/'receipt/receipt.json'
    if not path.exists():
        return False, 'no receipt'
    receipt = json.loads(path.read_text())
    charged = [r for r in ledger_rows('memory-M5-r%d' % row) if r.get('event') == 'charged']
    ok = (receipt.get('complete') is True and receipt.get('drained') is True and receipt.get('returncode') == 0
          and receipt.get('survivors_killed') == [] and len(charged) == 1)
    return ok, {k: receipt.get(k) for k in ('complete', 'drained', 'returncode', 'survivors_killed')} | {'charged_rows': len(charged)}


def cpu_ms_per_tick(row):
    """Charged CPU per recorded tick over every owner of the row (acquisitions included)."""
    report = json.loads((EB/('memory-m5-r%d' % row)/'family/report.json').read_text())
    ticks = sum(o.get('total_ticks') or 0 for o in report['owners'])
    charged = [r for r in ledger_rows('memory-M5-r%d' % row) if r.get('event') == 'charged']
    return 1000.*charged[0]['cpu_seconds']/ticks


def command(row):
    E = EB/('memory-m5-r%d' % row)
    return [PY, str(W/'scripts/run_research_stage.py'), '--lane', 'memory', '--stage', 'memory-M5-r%d' % row,
            '--cpu-quota-k', '1', '--runtime-max-sec', '1795', '--worst-case-cpu', '1800', '--ledger', str(LEDGER),
            '--go-record', str(E/('go-M5-r%d.json' % row)), '--receipt-dir', str(E/'receipt'), '--',
            '/usr/bin/env', 'PYTHONDONTWRITEBYTECODE=1', 'CUDA_VISIBLE_DEVICES=', 'MUJOCO_GL=egl', 'OMP_NUM_THREADS=1',
            'OPENBLAS_NUM_THREADS=1', 'MKL_NUM_THREADS=1', 'NUMEXPR_NUM_THREADS=1',
            'PYTHONPATH=%s/src:%s/scripts' % (W, W), PY, '-B', str(W/'scripts/memory_m5_family.py'),
            '--stage', 'family', '--row', str(row), '--repo', str(W), '--assets', ASSETS,
            '--output', str(E/'family'), '--phase-root', str(E)]


def run(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--decision', required=True)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    decision_path = Path(args.decision).resolve()
    decision = json.loads(decision_path.read_text())
    if decision.get('decision') != 'GO' or decision.get('stage') != 'memory-M5':
        raise SystemExit('Not a memory-M5 GO decision')
    if (BATCH/'HALT').exists():
        raise SystemExit('HALT present; review and remove it before resuming')
    reviewed = set(decision.get('reviewed_halted_rows', []))
    preflight(decision)
    for row in ROWS:
        E = EB/('memory-m5-r%d' % row)
        if E.exists():  # launched before; never relaunched. A bad one must be listed as reviewed to continue.
            ok, detail = receipt_ok(row)
            if not ok and row not in reviewed:
                halt('earlier row not complete and not reviewed', row=row, detail=detail)
            continue
        if ledger_rows('memory-M5-r%d' % row):
            halt('ledger already has this stage', row=row)
        preflight(decision)
        go = row_go(decision, decision_path, row)
        validate_go(go, row)
        if AC_ONLINE.read_text().strip() != '1':
            halt('host not on AC power', row=row)
        if shutil.disk_usage(EB).free < MIN_FREE_BYTES:
            halt('free disk below the row floor', row=row, free=shutil.disk_usage(EB).free)
        if args.dry_run:
            log(event='dry-run', row=row, command=command(row))
            print(json.dumps({'row': row, 'command': command(row), 'go': go}))
            return 0
        E.mkdir()
        (E/('go-M5-r%d.json' % row)).write_text(json.dumps(go, indent=1)+'\n')
        log(event='launch', row=row)
        with (BATCH/('r%d.log' % row)).open('w') as out:
            rc = subprocess.call(command(row), stdout=out, stderr=subprocess.STDOUT, cwd=W)
        ok, detail = receipt_ok(row)
        log(event='done', row=row, rc=rc, receipt_ok=ok, detail=detail)
        if rc != 0 or not ok:
            halt('row stage not complete', row=row, rc=rc, detail=detail)
        per_tick = cpu_ms_per_tick(row)
        log(event='host-speed', row=row, cpu_ms_per_tick=per_tick)
        if per_tick > MAX_CPU_MS_PER_TICK:
            halt('slow host regime', row=row, cpu_ms_per_tick=per_tick)
    log(event='batch-complete')
    return 0


def main(argv=None):
    """One launcher at a time (file lock); any unexpected exception writes HALT."""
    BATCH.mkdir(exist_ok=True)
    with (BATCH/'lock').open('w') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit('Another memory-M5 launcher holds the lock')
        try:
            return run(argv)
        except SystemExit:
            raise
        except Exception as error:  # noqa: BLE001
            halt('launcher exception', error='%s: %s' % (type(error).__name__, error))


if __name__ == '__main__':
    sys.exit(main())
