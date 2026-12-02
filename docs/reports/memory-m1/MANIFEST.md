# Memory stage memory-M1: execution manifest (one feasibility family) — DRAFT, not launched

**Status:** draft. The stage needs an independent review and a GO record before launch. It is labelled feasibility and is
**not** the registered v3 development phase.

**The smoke precedes M1.** `memory-M1-smoke` (`docs/reports/memory-m1-smoke/MANIFEST.md`,
`docs/plans/memory-m1-smoke-protocol.json`) runs the same driver and code path for 2 owners on row 12, before the M1 GO.
Its pre-declared timing rule raises the M1 caps before the M1 GO if any check fails: the no-U continuation wall per
tick exceeds 0.12 s; the projected 900-tick condition wall exceeds 135 s; the acquisition owner wall exceeds 135 s
(or 150 s); or the acquisition takes more than 1,080 ticks. This smoke-precedence rule and the post-infrastructure-stop
rule below are pinned in the protocol JSON (`governance`).

**Caps live in code.** The M1 caps are in the code `PROTOCOL`. Raising them changes M1's code hash (`f6cd8624…`) and the smoke's `base_protocol_sha256`. A cap raise is an infrastructure change and needs a delta review.

| Item | Value |
| --- | --- |
| Protocol | `docs/plans/memory-m1-feasibility-family-protocol.json` sha256 `c89510af7fb282187982c9e849694a83ddca297f13dfa193246c1916c3268f6f` (pre-GO corrections, see below; was `b7b8f68e…`, then `4d3e8527…`) |
| Code protocol | `PROTOCOL` in the driver, sha256 `f6cd8624028196596d04bf5f93953de681490f58aa7d5cdb9ba44be83c34bfe2` (scope `feasibility-family-not-v3-development`) |
| Driver | `scripts/memory_feasibility_family.py` sha256 `0b59ea62288fa1128a0c88817d40acaa2a68d764d8a237ef12090086e8e9de10` (declared-edit copy; also holds the smoke stage) |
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
| Expected | about 1,350–1,450 s of stage **wall** (design estimate, not CPU). Charged CPU is at most the wall at k = 1; memory-M0 measured CPU at about 29% of wall |
| Smoke protocol | `docs/plans/memory-m1-smoke-protocol.json` `1c76a58c…` (code `SMOKE_PROTOCOL` `b774df77…`); must have run and been reviewed first |
| GO | not granted. Requires the smoke result, an independent review, then `go-M1.json` with `protocol_sha256` = `c89510af…` (the protocol file) |

### Pre-GO correction (2026-12-02)

The protocol JSON's `budget.expected_cpu_seconds` was relabelled `expected_wall_seconds_estimate`, and its first note
was reworded: the 1,350–1,450 figure is a wall estimate, and CPU is at most wall at k = 1. Nothing else changed, and the
code protocol (`f6cd8624…`) and `row` binding are unchanged. The file was re-pinned from `b7b8f68e…` to `4d3e8527…`.
A second pre-GO correction added the `governance` block (smoke precedence, caps in code, post-infrastructure-stop rule),
moving those rules into the GO-pinned file. Re-pinned `4d3e8527…` → `c89510af…`.

### Post-infrastructure-stop rule

After an infrastructure stop in memory-M1, one amended and renamed M1 attempt is allowed **only if no condition owner was
scored** in the stopped attempt. The amendment is infrastructure-only, it is reviewed before its GO, and the stopped
attempt's evidence is retained. The precedent is puck S1-attempt-2. If any condition was scored, no re-attempt is allowed.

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
