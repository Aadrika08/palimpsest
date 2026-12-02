# Memory stage memory-M0: execution manifest (regenerate E/U history bundles)

| Item | Value |
| --- | --- |
| Protocol | `docs/plans/memory-m0-history-regeneration-protocol.json` sha256 `040f55435a8e787cde3f774b1ea9978cfcbcf257f4317d2b384276b949b28bb0` |
| Producer | `scripts/acquire_memory_history.py` sha256 `c20aa70d33f2b2249fc1c19f837c43c7ede0f9cbc23d394c7b4cef2133680b4f` (unchanged; batch protocol `97015fef…`) |
| Runner | `scripts/run_research_stage.py` sha256 `a76de323489141165ede9a64797bfb20443b86f3b291f9fb8b24022a0df8ed5a` |
| Lane / stage | memory / `memory-M0`, k = 1, RuntimeMaxSec 1,600, worst case 1,605 CPU-s |
| Ledger before | memory 0 of 43,200 |
| Work | 8 sequential manual-controller acquisitions (≤ 160 s each) + 2 collector fits |
| GO | granted by Claude under the owner's delegation of 2026-12-01, after an independent AI review (APPROVE WITH CHANGES at f7a3bc3; changes applied); `go-M0.json` `protocol_sha256` = `040f55435a8e787c…` (this protocol file) |

## Command

```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility/scripts/run_research_stage.py \
  --lane memory --stage memory-M0 --cpu-quota-k 1 --runtime-max-sec 1600 --worst-case-cpu 1605 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m0/go-M0.json \
  --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m0/receipt \
  -- \
  /usr/bin/env PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= MUJOCO_GL=egl OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  PYTHONPATH=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility/src:/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility/scripts \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility/scripts/acquire_memory_history.py \
  --repo /home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-feasibility --assets /home/utkarsh/Work/shraddha/palimpsest/data/assets/flynn \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/memory-m0/batch
```

## Pre-launch

1. `CUR` (`.worktrees/memory-feasibility`) clean at the GO's HEAD; `upstream/fly-gym` at `8d96459`.
2. `E/memory-m0` holds only `go-M0.json`; no `memory-M0` ledger row; the plan command (`--plan-only`) prints batch protocol `97015fef…`.
3. Quiet host; ≥ 2 GiB free on `E` (worst-case recordings 1.5 GiB).

## Post-run

Receipt complete/drained/rc 0/no survivors; `charged` row; `batch/` result `status`, both history sha256s, observed support and U
recorded verbatim; independent audit re-derives the histories' hashes and U from the retained runs (collector re-run read-only if cheap).
