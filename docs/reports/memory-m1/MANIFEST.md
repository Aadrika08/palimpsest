# Memory stage memory-M1: execution manifest (one feasibility family) — DRAFT, not launched

**Status:** draft. The stage needs an independent review and a GO record before launch. It is labelled feasibility and is
**not** the registered v3 development phase.

| Item | Value |
| --- | --- |
| Protocol | `docs/plans/memory-m1-feasibility-family-protocol.json` sha256 `b7b8f68e16afb0565c43a528b3bc39b394663105ea5d29aa475b71772a256feb` |
| Code protocol | `PROTOCOL` in the driver, sha256 `f6cd8624028196596d04bf5f93953de681490f58aa7d5cdb9ba44be83c34bfe2` (scope `feasibility-family-not-v3-development`) |
| Driver | `scripts/memory_feasibility_family.py` sha256 `d215418dc55bbeb1e0aacd9564d93c2ded0a69c0a388e37115f4d30048d13dde` (declared-edit copy) |
| Copied from (unchanged) | `scripts/memory_decision_pilot.py` sha256 `586d22eaf2e6271d91c62553f0022d6c0c701939e5415da5fba6d548de1c6d3c` |
| Helpers (unchanged) | `scripts/verify_memory_transfer.py` `80902c477f40fdceec8019becc4b83e632346f3a0e130678bb77114b5a1790ce`; `scripts/verify_flynn_memory_transfer.py` `a781931b8b4e5706bfb91db2fb31bc810b8cb5d0fa742d39744a967560721c10` |
| Runner | `scripts/run_research_stage.py` sha256 `a76de323489141165ede9a64797bfb20443b86f3b291f9fb8b24022a0df8ed5a` |
| Row screen | `docs/reports/memory-m1/row-screen.json` sha256 `d3ccc0089bf08fe3b02e7ea7f78c1aa972de6c970e72e294e6a97c7c67813d63` (row 4; all 48 rows pass) |
| Histories (memory-M0, regenerated) | `local_cue-history.json` `055b32ef3e3554234b3eb70df15b9d2b424cebc8e5a4901e7edfc3ab42267621`; `paired_cue-history.json` `c7d85452157d7beceacf3be8b3e667008f0d555fa77bcaf26b6a2468912e2729` |
| Cases | `make_family_case('development', 0, 4, kind)`; profile `4273a621…` (+1/+2); case sha256 change `77ba5aff…`, null `6f4ca9fd…`, no-event `8364797b…` |
| Other pins | `uv.lock` `8a7a880d020c1907e221575fda65642241f809fc628a55381f1b6137bff1b732`; `upstream/fly-gym` at `8d96459` |
| Lane / stage | memory / `memory-M1`, k = 1, RuntimeMaxSec 1,795, worst case 1,800 CPU-s |
| Ledger before | memory 64.958 of 43,200 |
| Work | 15 sequential CPU FLYNN owners: 3 acquisitions (≤ 190 s each), then own/no-U/swapped per kind, then 3 shams (≤ 160 s each); internal deadline 1,740 s with outer cap + 30 s admission |
| Expected | about 1,350–1,450 CPU-s (design estimate); memory-M0 measured CPU at about 29% of wall |
| GO | not granted. Requires an independent review, then `go-M1.json` with `protocol_sha256` = `b7b8f68e…` (the protocol file) |

## Command

```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility/scripts/run_research_stage.py \
  --lane memory --stage memory-M1 --cpu-quota-k 1 --runtime-max-sec 1795 --worst-case-cpu 1800 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m1/go-M1.json \
  --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m1/receipt \
  -- \
  /usr/bin/env PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= MUJOCO_GL=egl OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  PYTHONPATH=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility/src:/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility/scripts \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility/scripts/memory_feasibility_family.py \
  --stage family \
  --repo /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility --assets /home/utkarsh/Work/shraddha/palimpsest/data/assets/flynn \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m1/family \
  --phase-root /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m1
```

The driver refuses to run (exit 2, nothing created) unless `/proc/self/cgroup` names the runner's inner `work` leaf. It
creates `work/owner-NN` per owner, and each worker joins that leaf as its first statement. The driver never writes
`work/cgroup.subtree_control`.

## Pre-launch

1. `CUR` (`.worktrees/memory-feasibility`) is clean at the GO's HEAD. Every sha above matches. `upstream/fly-gym` is at `8d96459`.
2. `E/memory-m1` holds only `go-M1.json`. `E/memory-m1/family` and `receipt/` are absent, and there is no `memory-M1` ledger row.
3. Run `PYTHONPATH=src:scripts .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_memory_feasibility_family.py tests/test_memory_decision_pilot.py tests/test_memory_family_runtime.py tests/test_memory_decision_engine.py`. It must be green.
4. The host is quiet and `E` has ≥ 10 GiB free. The worst-case recordings are 3 × 512 + 12 × 384 MiB = 6 GiB, within the 8 GiB phase budget.

## Post-run

1. **Receipt.** It must be complete and drained, with rc 0 and no survivors. There must be a `charged` row.
   The runner's `drained`, `peak_pids` and survivor check read only `work/cgroup.procs`, which lists direct members, not
   the `owner-NN` leaves, so the receipt shows roughly one pid. The proof that each owner drained is its row's
   `cpu.removed: true` in `report.json`. `work_cpu_seconds` is hierarchical and still includes every leaf.
2. **`family/report.json`.** Record verbatim:
   - `status`;
   - the 15 owner rows: status, goal, capped ticks, CPU and per-tick wall;
   - `per_kind`, `family_contrasts` (null and incomplete if any kind is missing), `failed_gates` and `unattempted`.
3. **CPU reconciliation.** Compare `cpu.owners_plus_parent_seconds` with the receipt's `work_cpu_seconds`. The gap is interpreter start-up before each worker joins its leaf. Also check each owner's cgroup CPU against its `rusage_children_seconds`.
4. **Independent audit.** It re-derives scores from the retained `runs/*/worker-report.json`, and checks those reports against `owner_worker_report_sha256` and `owners/NN.json`.

The result is feasibility evidence for one correlated family. It supports no inferential, R2 or v3-development claim.
