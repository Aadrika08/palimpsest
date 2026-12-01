# Navigation v10 stage v10-S1: execution manifest (init vs data-order seed characterisation)

| Item | Value |
| --- | --- |
| Protocol | `docs/plans/m7-navigation-v10-seed-decomposition-protocol.json` sha256 `1e73ac5f72a81e9bf8a4d17828ebd23381e1f6fe8d470cdb4e31dcc598d9481b` |
| Trainer | `scripts/train_male_navigation_v10.py` sha256 `fb4051c613fdf8c1e7cd8d73a0289ec007fae249b7dfb327beffb645407ff7a6` (declared-edit copy of v9, over `train_male_navigation_v4.py`); behaviour-source shas recorded in `protocol.json` |
| A0 report (pinned for provenance; R1 not used) | `E/male-v5-a0/report.json` sha256 `56af6aaa56f6e5a51de03c3647f3a805ce0bdb4cfc0c4e3778b9f4c8e4441438` |
| Corpus pin | `E/male-v4-data/S0z/corpus-pin.json` sha256 `f6115c1e03d5aec37ac2463cc833bbd8fbea06403a8ae1c98e6a3f049b6b29b7` |
| Schedule derivation | sha256 `0d1f6da7e3aa171a5b45c6f6e43a0e8710a0f8db779fb09420dc0a163b21c4bc` (from the plan command: the trainer command without `--go`/`--output`) |
| Runner | `scripts/run_research_stage.py` sha256 `a76de323489141165ede9a64797bfb20443b86f3b291f9fb8b24022a0df8ed5a` |
| Data child | T-f `88c1a0f6…`, T-h `0789b2ed…` (clean), unchanged |
| Lane / stage | navigation / `v10-S1`, k = 1, RuntimeMaxSec 2,160, worst case 2,165 CPU-s |
| Ledger before | navigation 2,565.992904; + 2,165 = 4,730.99 ≤ 14,400 |
| Expected | ≈ 520 CPU-s (32 models) |
| GO | granted by Claude under the owner's delegation of 2026-12-01, after an independent AI review (APPROVE WITH CHANGES at 2fb69dd; analysis changes applied) |

Arms: 3×3 factorial init × data-order seed over {10,11,12} on the augmented corpus; augmented diagonal 13..22; old diagonal 10..22
(32 models, one report slot `seed 0`). Characterisation only: no gate, no S2; `screen` in the report is not a decision. Analyses A0 (primary binary table), A1–A3 (protocol) by the audit.

## Command

```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v10/scripts/run_research_stage.py \
  --lane navigation --stage v10-S1 --cpu-quota-k 1 --runtime-max-sec 2160 --worst-case-cpu 2165 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v10-s1/go-S1.json \
  --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v10-s1/receipt \
  -- \
  /usr/bin/env CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  PYTHONPATH=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v10/src:/home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v10/scripts \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v10/scripts/train_male_navigation_v10.py \
  --go /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v10-s1/go-S1.json \
  --corpus-pin /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v4-data/S0z/corpus-pin.json \
  --a0-report /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-a0/report.json \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v10-s1/train
```

## Pre-launch

1. `CUR` (`.worktrees/navigation-v10`) clean (`git status --porcelain --untracked-files=all` empty) at the GO's HEAD; T-f/T-h at pins and clean.
2. `E/male-v10-s1` holds only `go-S1.json`; no `v10-S1` ledger row.
3. Plan command prints the derivation sha above.
4. GO dry check: the exact trainer command outside the runner must refuse only with "runs only inside a run_research_stage.py census unit".
5. Quiet host; ≥ 1.25 GiB free on `E`.

## Post-run

Receipt complete/drained/rc 0/no survivors; `charged` row; `train/report.json` + matching `publication.json`, no `failure.json`,
32 completed models. Independent audit: A3 determinism (six diagonal replays at seeds 10–12 tensor-equal to v4), then A0, A1 and A2 exactly
as pre-registered, G1 recomputed for at least 10 models including all off-diagonal factorial arms.
