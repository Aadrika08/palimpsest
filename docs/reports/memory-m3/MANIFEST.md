# Memory stage memory-M3: execution manifest (replication on rows 9, 42, 17)

**Status:** reviewed. The pre-GO review was APPROVE WITH CHANGES, and the delta review APPROVE; all fixes and both
wording notes are applied. Each row has its own GO record, which pins this file and names its `row`. Labelled
feasibility; **not** the registered v3 development phase.

| Item | Value |
| --- | --- |
| Pre-registration | `docs/plans/memory-m3-replication-protocol.md` and `.json` |
| Code protocol | `PROTOCOL` in `scripts/memory_m3_family.py`, sha256 `3e9832cf1413aba03c2ca909a158bd3fc72b5e10fef8d600f58b1d301682e217`, rows [9, 42, 17]. Baseline: memory-M2 code protocol `da20791d…` |
| Runtime | `v2-reacquire-v1`, unchanged from memory-M2 |
| Analysis | `scripts/analyze_memory_m3.py` (pure, pinned probe, written before the run) |
| Lane / stages | memory / `memory-M3-r9`, `memory-M3-r42`, `memory-M3-r17`. Each has k = 1, RuntimeMaxSec 1,795 and a 1,800 CPU-s worst case. They run in that order. |
| Ledger before | memory 1287.594 of 43,200 |
| Expected | about 570 CPU-s per row (memory-M1 558.8, memory-M2 566.1) |
| Other pins | `upstream/fly-gym` at `8d96459` |

## Cases

| Row | Regime | Case sha256 |
| --- | --- | --- |
| 9 | paired_cue | change `1a7542f0…`, null `b9fd82c4…`, no-event `b8faa0b1…` |
| 42 | local_cue | change `31041829…`, null `68e77b26…`, no-event `665d9e94…` |
| 17 | paired_cue | change `b7fe7200…`, null `392fe98a…`, no-event `f4abbb44…` |

## File pins (sha256)

| Path | sha256 |
| --- | --- |
| `docs/plans/memory-m3-replication-protocol.json` | `d2e40a4807d4dfb3e06ec03ba02184766bc8f9d225c6f83eee42a9b62610400d` |
| `docs/plans/memory-m3-replication-protocol.md` | `a1d29f036688984826cbb1d2817330ec6ce8481781abeada8c3cc62ead143cb4` |
| `docs/reports/memory-m3/commitment-probe.json` | `01dd4ff4659d9e3e4be67d1fc14cc1a5664fae344e3f509761a643b57ca94e8d` |
| `scripts/probe_memory_commitments.py` | `a7edcd7348f71a3c79ddec7ac39cf8af7bf4cbb1e91c9d76a3a9a2d271368f09` |
| `scripts/analyze_memory_m3.py` | `09c39fd79da84502f7f6ca77f5ea85ba44af2643e1672494c8ad1146869627b1` |
| `scripts/memory_m3_family.py` | `6261a6d6711f8392d9bf0cb438f04c94075e9698df2c4e5cf98d7c9e6da0c8bc` |
| `scripts/memory_m2_reacquire_family.py` | `88befb4f9e1df5767d299ec7d5f87c4f7465be92141071931a081b88db325b15` |
| `scripts/memory_feasibility_family.py` | `0b59ea62288fa1128a0c88817d40acaa2a68d764d8a237ef12090086e8e9de10` |
| `scripts/memory_decision_pilot.py` | `586d22eaf2e6271d91c62553f0022d6c0c701939e5415da5fba6d548de1c6d3c` |
| `scripts/run_research_stage.py` | `a76de323489141165ede9a64797bfb20443b86f3b291f9fb8b24022a0df8ed5a` |
| `src/palimpsest/memory_decision_reacquire.py` | `55d4cdf5e4e1e2860e910d35188ceee9e31ac23bbc20f235852dd1efb50eaa0a` |
| `src/palimpsest/memory_decision.py` | `064c589f33711b4afd5de995f0132562cd5808ca1b420444a24c68ddeadb8526` |
| `src/palimpsest/engine.py` | `33d3dc4e22b0377440101b8a4c337f2eaab14ed503f59b1346ef71b0c0a854f8` |
| `src/palimpsest/replay.py` | `c1eb446745ce90ad6063de342ab58e19fd9807a0fdd3669628c6f5935c5826c8` |
| `docs/reports/memory-m0/local_cue-history.json` | `055b32ef3e3554234b3eb70df15b9d2b424cebc8e5a4901e7edfc3ab42267621` |
| `docs/reports/memory-m0/paired_cue-history.json` | `c7d85452157d7beceacf3be8b3e667008f0d555fa77bcaf26b6a2468912e2729` |
| `docs/reports/memory-m1/row-screen.json` | `d3ccc0089bf08fe3b02e7ea7f78c1aa972de6c970e72e294e6a97c7c67813d63` |
| `uv.lock` | `8a7a880d020c1907e221575fda65642241f809fc628a55381f1b6137bff1b732` |

## Commands (one per row; each runs only after its own GO and pre-launch check)

### Row 9
```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/scripts/run_research_stage.py \
  --lane memory --stage memory-M3-r9 --cpu-quota-k 1 --runtime-max-sec 1795 --worst-case-cpu 1800 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m3-r9/go-M3-r9.json --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m3-r9/receipt \
  -- \
  /usr/bin/env PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= MUJOCO_GL=egl OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  PYTHONPATH=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/src:/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/scripts \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/scripts/memory_m3_family.py \
  --stage family --row 9 \
  --repo /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire --assets /home/utkarsh/Work/shraddha/palimpsest/data/assets/flynn \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m3-r9/family --phase-root /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m3-r9
```

### Row 42
```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/scripts/run_research_stage.py \
  --lane memory --stage memory-M3-r42 --cpu-quota-k 1 --runtime-max-sec 1795 --worst-case-cpu 1800 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m3-r42/go-M3-r42.json --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m3-r42/receipt \
  -- \
  /usr/bin/env PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= MUJOCO_GL=egl OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  PYTHONPATH=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/src:/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/scripts \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/scripts/memory_m3_family.py \
  --stage family --row 42 \
  --repo /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire --assets /home/utkarsh/Work/shraddha/palimpsest/data/assets/flynn \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m3-r42/family --phase-root /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m3-r42
```

### Row 17
```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/scripts/run_research_stage.py \
  --lane memory --stage memory-M3-r17 --cpu-quota-k 1 --runtime-max-sec 1795 --worst-case-cpu 1800 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m3-r17/go-M3-r17.json --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m3-r17/receipt \
  -- \
  /usr/bin/env PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= MUJOCO_GL=egl OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  PYTHONPATH=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/src:/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/scripts \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/scripts/memory_m3_family.py \
  --stage family --row 17 \
  --repo /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire --assets /home/utkarsh/Work/shraddha/palimpsest/data/assets/flynn \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m3-r17/family --phase-root /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m3-r17
```

## Pre-launch (per row)

1. The worktree is clean at the GO's HEAD, and every sha above matches. `upstream/fly-gym` is at `8d96459`.
2. `E/memory-m3-rNN` holds only `go-M3-rNN.json`, and that record's `row` equals NN. There is no `family/`, no
   `receipt/` and no `memory-M3-rNN` ledger row.
3. `pytest -q tests/test_memory_m3_family.py tests/test_analyze_memory_m3.py tests/test_probe_memory_commitments.py
   tests/test_memory_decision_reacquire.py tests/test_memory_m2_reacquire_family.py tests/test_memory_decision.py
   tests/test_replay.py` is green.
4. The host is quiet: no test suite and no other stage running. `E` has ≥ 10 GiB free.

## Post-run (per row, then once overall)

1. **Receipt:** complete and drained, rc 0, no survivors, one charged ledger row. `report.family.row` equals NN.
2. After all rows, run `scripts/analyze_memory_m3.py docs/reports/memory-m3/commitment-probe.json 9:… 42:… 17:…
   --output E/memory-m3-analysis.json`. Readings come only from that output.
3. **Independent read-only audit:**
   - identity: runtime, protocol, row;
   - controls re-derived from raw records;
   - every search inspected;
   - first commitments compared with the probe.
4. Write the RESULT, copy the evidence into `docs/reports/memory-m3/` with `SHA256SUMS`, and update the findings
   report.

One attempt per row. A row's natural outcome never changes whether the next row runs. An operational failure
caused by infrastructure (a kill, a timeout, or a receipt that is not complete) stops the remaining rows for review.
