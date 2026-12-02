# Memory stage memory-M2: execution manifest (reacquire rerun of the memory-M1 family)

**Status:** reviewed (pre-GO review APPROVE WITH CHANGES and delta review APPROVE WITH CHANGES; all applied). This file
is pinned by the GO record. Labelled feasibility; **not** the registered v3 development phase.

| Item | Value |
| --- | --- |
| Pre-registration | `docs/plans/memory-m2-reacquire-protocol.md` (readings, C1, G-sham, R-a/R-b) and `.json` |
| Code protocol | `PROTOCOL` in `scripts/memory_m2_reacquire_family.py`, sha256 `da20791d6440cc8175881d58c1e75faa8f78c1a1907935e29efec77d6d970fda` (memory-M1 `f6cd8624…` plus id, `memory_runtime`, baseline) |
| Runtime | `v2-reacquire-v1`; frozen `memory_decision.py` byte-identical (pinned below) |
| Cases | `make_family_case('development', 0, 4, kind)`: change `77ba5aff…`, null `6f4ca9fd…`, no-event `8364797b…`; profile `4273a621…` |
| Analysis | `scripts/analyze_memory_m2.py` (pure, written before the run), applied to memory-M1 and memory-M2 `report.json` |
| Lane / stage | memory / `memory-M2`, k = 1, RuntimeMaxSec 1,795, worst case 1,800 CPU-s |
| Ledger before | memory 721.522 of 43,200 |
| Work | 15 sequential CPU FLYNN owners, as memory-M1 (3 acquisitions ≤ 190 s, 12 conditions ≤ 160 s; internal deadline 1,740 s) |
| Expected | about 560–700 CPU-s (memory-M1 charged 558.759) |
| Other pins | `upstream/fly-gym` at `8d96459` (submodule initialised in this worktree) |

## File pins (sha256)

| Path | sha256 |
| --- | --- |
| `docs/plans/memory-m2-reacquire-protocol.json` | `2f18083324b88d13dfa5415e9c5c7a3272426aae61291f2ca785ab4744068ce9` |
| `docs/plans/memory-m2-reacquire-protocol.md` | `c14d712961e8167b480aa2a6f392512cb38dd1fa951e8fc612885f14d5d78799` |
| `scripts/memory_m2_reacquire_family.py` | `88befb4f9e1df5767d299ec7d5f87c4f7465be92141071931a081b88db325b15` |
| `scripts/memory_feasibility_family.py` | `0b59ea62288fa1128a0c88817d40acaa2a68d764d8a237ef12090086e8e9de10` |
| `scripts/memory_decision_pilot.py` | `586d22eaf2e6271d91c62553f0022d6c0c701939e5415da5fba6d548de1c6d3c` |
| `scripts/analyze_memory_m2.py` | `e472febcfde8a2926d0763115f4a9b0edff528bbfde37fa772febe1b3f8ed324` |
| `scripts/run_research_stage.py` | `a76de323489141165ede9a64797bfb20443b86f3b291f9fb8b24022a0df8ed5a` |
| `src/palimpsest/memory_decision_reacquire.py` | `55d4cdf5e4e1e2860e910d35188ceee9e31ac23bbc20f235852dd1efb50eaa0a` |
| `src/palimpsest/memory_decision.py` | `064c589f33711b4afd5de995f0132562cd5808ca1b420444a24c68ddeadb8526` |
| `src/palimpsest/engine.py` | `33d3dc4e22b0377440101b8a4c337f2eaab14ed503f59b1346ef71b0c0a854f8` |
| `src/palimpsest/replay.py` | `c1eb446745ce90ad6063de342ab58e19fd9807a0fdd3669628c6f5935c5826c8` |
| `docs/reports/memory-m0/local_cue-history.json` | `055b32ef3e3554234b3eb70df15b9d2b424cebc8e5a4901e7edfc3ab42267621` |
| `docs/reports/memory-m0/paired_cue-history.json` | `c7d85452157d7beceacf3be8b3e667008f0d555fa77bcaf26b6a2468912e2729` |
| `docs/reports/memory-m1/row-screen.json` | `d3ccc0089bf08fe3b02e7ea7f78c1aa972de6c970e72e294e6a97c7c67813d63` |
| `docs/reports/memory-m1/report.json` | `6711daec30d536e05d45ebed926924de4bdb21462d9fcd04664caaa758115ba2` |
| `uv.lock` | `8a7a880d020c1907e221575fda65642241f809fc628a55381f1b6137bff1b732` |

## Command

```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/scripts/run_research_stage.py \
  --lane memory --stage memory-M2 --cpu-quota-k 1 --runtime-max-sec 1795 --worst-case-cpu 1800 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m2/go-M2.json \
  --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m2/receipt \
  -- \
  /usr/bin/env PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= MUJOCO_GL=egl OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  PYTHONPATH=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/src:/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/scripts \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire/scripts/memory_m2_reacquire_family.py \
  --stage family \
  --repo /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-reacquire --assets /home/utkarsh/Work/shraddha/palimpsest/data/assets/flynn \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m2/family \
  --phase-root /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m2
```

## Pre-launch

1. The worktree is clean at the GO's HEAD, and every sha above matches. `upstream/fly-gym` is at `8d96459`.
2. `E/memory-m2` holds only `go-M2.json`. There is no `family/`, no `receipt/` and no `memory-M2` ledger row.
3. `pytest -q tests/test_memory_decision_reacquire.py tests/test_memory_m2_reacquire_family.py tests/test_analyze_memory_m2.py
   tests/test_memory_feasibility_family.py tests/test_memory_decision_pilot.py tests/test_memory_family_runtime.py
   tests/test_memory_decision_engine.py tests/test_memory_decision.py tests/test_replay.py` must be green.
4. The host is quiet: no test suite or other stage is running. `E` has ≥ 10 GiB free.

## Post-run

1. **Receipt:** complete and drained, rc 0, no survivors, one `charged` ledger row.
2. Run `scripts/analyze_memory_m2.py docs/reports/memory-m1/report.json E/memory-m2/family/report.json --output
   E/memory-m2/analysis.json`. The reading comes only from this output.
3. **Independent read-only audit**, which must:
   - check that every owner manifest has `memory_runtime = 'v2-reacquire-v1'` and every environment event the pinned
     variant sha;
   - re-derive C1 and the reading from the raw records;
   - inspect every search (side, duration, outcome).
4. Write the RESULT, copy the evidence into `docs/reports/memory-m2/` with `SHA256SUMS`, and update the findings report.

One attempt. A kill, timeout or receipt that is not complete is an operational failure and ends M2. The memory-M1
post-infrastructure-stop rule does **not** carry over: a search-caused stop is reading R-a by pre-registration.
