# Memory stage memory-M1-smoke: execution manifest (infrastructure smoke before memory-M1) — DRAFT, not launched

**Status:** draft; needs a GO record. This smoke precedes memory-M1. It is not a feasibility result and produces no contrast.

**Caps live in code.** The M1 caps are in the code `PROTOCOL`. Raising them changes M1's code hash (`f6cd8624…`) and the smoke's `base_protocol_sha256`. A cap raise is an infrastructure change and needs a delta review.

| Item | Value |
| --- | --- |
| Protocol | `docs/plans/memory-m1-smoke-protocol.json` sha256 `1c76a58c1eb877742201138ea297c0ed508c14a769e1d5a4c138a413566aa2dc` |
| Code protocol | `SMOKE_PROTOCOL` in the driver, sha256 `b774df77c6af76b89cba3045da581ae99b45004905e09b55304a7e0a7ab3d18e`; base M1 `PROTOCOL` `f6cd8624…`, unchanged |
| Driver | `scripts/memory_feasibility_family.py` sha256 `0b59ea62288fa1128a0c88817d40acaa2a68d764d8a237ef12090086e8e9de10` (same driver and code path as M1) |
| Copied from (unchanged) | `scripts/memory_decision_pilot.py` sha256 `586d22eaf2e6271d91c62553f0022d6c0c701939e5415da5fba6d548de1c6d3c` |
| Runner | `scripts/run_research_stage.py` sha256 `a76de323489141165ede9a64797bfb20443b86f3b291f9fb8b24022a0df8ed5a` |
| Row screen | `docs/reports/memory-m1/row-screen.json` sha256 `d3ccc0089bf08fe3b02e7ea7f78c1aa972de6c970e72e294e6a97c7c67813d63` (row 12 passes) |
| Histories (memory-M0) | `local_cue` `055b32ef3e3554234b3eb70df15b9d2b424cebc8e5a4901e7edfc3ab42267621`; `paired_cue` `c7d85452157d7beceacf3be8b3e667008f0d555fa77bcaf26b6a2468912e2729` |
| Case | `make_family_case('development', 0, 12, 'change')`: local_cue, +1/+2, row-4 geometry (but route_first_side and subject_first_side 0, against row 4's 1; walls are indicative only); case sha256 `5d6aa75568a722de171d35a126cb057a810eacdf0c33929ca0835299297fab1c` |
| Other pins | `uv.lock` `8a7a880d020c1907e221575fda65642241f809fc628a55381f1b6137bff1b732`; `upstream/fly-gym` at `8d96459` |
| Lane / stage | memory / `memory-M1-smoke`, k = 1, RuntimeMaxSec 475, worst case 480 CPU-s |
| Ledger before | memory 64.958 of 43,200 |
| Work | 2 sequential CPU FLYNN owners: change acquisition (≤ 190 s), then a no-U condition (≤ 160 s); internal deadline 420 s with outer cap + 30 s admission (a 150 s acquisition still admits the condition) |
| Expected | about 200–260 s of stage wall (estimate, not CPU) |
| GO | not granted; `go-M1-smoke.json` with `protocol_sha256` = `1c76a58c…` (the smoke protocol file) |

## Command

```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility/scripts/run_research_stage.py \
  --lane memory --stage memory-M1-smoke --cpu-quota-k 1 --runtime-max-sec 475 --worst-case-cpu 480 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m1-smoke/go-M1-smoke.json \
  --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m1-smoke/receipt \
  -- \
  /usr/bin/env PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= MUJOCO_GL=egl OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  PYTHONPATH=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility/src:/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility/scripts \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility/scripts/memory_feasibility_family.py \
  --stage smoke --row 12 \
  --repo /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility --assets /home/utkarsh/Work/shraddha/palimpsest/data/assets/flynn \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m1-smoke/family \
  --phase-root /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m1-smoke
```

## Pre-launch

1. `CUR` is clean at the GO's HEAD. Every sha above matches. `upstream/fly-gym` is at `8d96459`.
2. `E/memory-m1-smoke` holds only `go-M1-smoke.json`. There is no `memory-M1-smoke` ledger row.
3. Run `PYTHONPATH=src:scripts .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_memory_feasibility_family.py tests/test_memory_decision_pilot.py tests/test_memory_family_runtime.py tests/test_memory_decision_engine.py`. It must be green.
4. The host is quiet. `E` has ≥ 10 GiB free.

## Post-run

1. **Receipt.** It must be complete, with rc 0. There must be a `charged` row. Each owner's drain proof is its `cpu.removed: true` in `report.json`; the receipt's pid fields see only `work`.
2. **`family/report.json`.** Record both owner rows verbatim: status, audit, cgroup CPU, owner wall, continuation-loop wall, and step_latency median/p95/sum. Record `timing_rule` as well: `raise_m1_caps`, `exceeded`, per-tick wall, the projected 900-tick condition wall, and the acquisition wall and ticks.
3. **Timing rule.** If `raise_m1_caps` is true, raise the M1 caps first. That is an infrastructure-only amendment of the driver and M1 protocol, with a delta review, before the M1 GO. If it is null (unmeasured), the result goes to review.
4. **After a smoke infrastructure stop.** Record it and send it to review before any M1 GO. The
   post-infrastructure-stop rule in the smoke protocol covers M1 attempts.
