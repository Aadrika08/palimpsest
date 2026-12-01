# Navigation v9 stage v9-S1: execution manifest (advice heading-target clip screen)

| Item | Value |
| --- | --- |
| Protocol | `docs/plans/m7-navigation-v9-heading-clip-protocol.json` sha256 `cb37d7cafe585346bf3205923f5421707f550f6c8adf1e59b2beaf3c1128d949` |
| Trainer | `scripts/train_male_navigation_v9.py` sha256 `b074028015ab1f909ffc97fae1c8ca36442fe861d01bee51ecef5f5b425ec3b4` (declared-edit copy of v8, over `train_male_navigation_v4.py`); behaviour-source shas recorded in `protocol.json` |
| A0 report (pinned for provenance; R1 not used) | `E/male-v5-a0/report.json` sha256 `56af6aaa56f6e5a51de03c3647f3a805ce0bdb4cfc0c4e3778b9f4c8e4441438` |
| Corpus pin | `E/male-v4-data/S0z/corpus-pin.json` sha256 `f6115c1e03d5aec37ac2463cc833bbd8fbea06403a8ae1c98e6a3f049b6b29b7` |
| Schedule derivation | sha256 `59cd864c089c4e9947414fec7599ef6dd5bb0ffd2a111694df33cb92d067035b` (from the plan command: the trainer command without `--go`/`--output`) |
| Runner | `scripts/run_research_stage.py` sha256 `a76de323489141165ede9a64797bfb20443b86f3b291f9fb8b24022a0df8ed5a` |
| Data child | T-f `88c1a0f6…`, T-h `0789b2ed…` (clean), unchanged |
| Lane / stage | navigation / `v9-S1`, k = 1, RuntimeMaxSec 2,160, worst case 2,165 CPU-s |
| Ledger before | navigation 2,364.182923; + 2,165 = 4,529.18 ≤ 14,400 |
| Expected | ≈ 200 CPU-s (12 models; v7-S1 measured 208.6 for 12) |
| GO | granted by Claude under the owner's delegation of 2026-12-01, after an independent AI review (APPROVE WITH CHANGES at 49759c1; changes applied) |

Arms (× seeds 10, 11, 12; all ReLU): `old-corpus` (positive control), `augmented-v4` (negative control), `clip-pi2`, `clip-pi4`
(advice heading targets clipped to ±π/2 / ±π/4; schedules identical to v4 augmented). Verdict by v5's frozen `gate_g1` and `select`, candidates in that order.

## Command

```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v9/scripts/run_research_stage.py \
  --lane navigation --stage v9-S1 --cpu-quota-k 1 --runtime-max-sec 2160 --worst-case-cpu 2165 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v9-s1/go-S1.json \
  --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v9-s1/receipt \
  -- \
  /usr/bin/env CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  PYTHONPATH=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v9/src:/home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v9/scripts \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v9/scripts/train_male_navigation_v9.py \
  --go /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v9-s1/go-S1.json \
  --corpus-pin /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v4-data/S0z/corpus-pin.json \
  --a0-report /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-a0/report.json \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v9-s1/train
```

## Pre-launch

1. `CUR` (`.worktrees/navigation-v9`) clean (`git status --porcelain --untracked-files=all` empty) at the GO's HEAD; T-f/T-h at pins and clean.
2. `E/male-v9-s1` holds only `go-S1.json`; no `v9-S1` ledger row.
3. Plan command prints the derivation sha above.
4. GO dry check: the exact trainer command outside the runner must refuse only with "runs only inside a run_research_stage.py census unit".
5. Quiet host; ≥ 1.25 GiB free on `E`.

## Post-run

Receipt complete/drained/rc 0/no survivors; `charged` row; `train/report.json` + matching `publication.json`, no `failure.json`,
12 completed models, `screen` recorded verbatim. Independent audit: controls tensor-equal to v4; per seed the clip arms' state_dicts
differ from `augmented-v4`; G1 recomputed; clipped advice targets verified from the trainer data path; readout metrics.
