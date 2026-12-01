# Navigation v7 stage v7-S1: execution manifest (two-candidate readout-fix screen)

| Item | Value |
| --- | --- |
| Protocol | `docs/plans/m7-navigation-v7-readout-fix-protocol.json` sha256 `e3e0cd955936606dbf9b337399304655bdcadf68a53af6aa2b48a53558bb9c61` |
| Trainer | `scripts/train_male_navigation_v7.py` sha256 `c7421eced3e0f8fb4ec25c5e44464c1c6e8d383b14f3f32983cdbd6c9ccaa6f2`, over `train_male_navigation_v4.py`; behaviour-source shas recorded in `protocol.json` |
| A0 report (R1 fragments) | `E/male-v5-a0/report.json` sha256 `56af6aaa56f6e5a51de03c3647f3a805ce0bdb4cfc0c4e3778b9f4c8e4441438` |
| Corpus pin | `E/male-v4-data/S0z/corpus-pin.json` sha256 `f6115c1e03d5aec37ac2463cc833bbd8fbea06403a8ae1c98e6a3f049b6b29b7` |
| Schedule derivation | sha256 `0406da090d865608c600bccc229f28516afabb031ee5fb1da3dfa24c2377029c` (from the plan command: the trainer command without `--go`/`--output`) |
| Runner | `scripts/run_research_stage.py` sha256 `a76de323489141165ede9a64797bfb20443b86f3b291f9fb8b24022a0df8ed5a` |
| Data child | T-f `88c1a0f6…`, T-h `0789b2ed…` (clean), unchanged |
| Lane / stage | navigation / `v7-S1`, k = 1, RuntimeMaxSec 2,160, worst case 2,165 CPU-s |
| Ledger before | navigation 1,778.729682; + 2,165 = 3,943.73 ≤ 14,400 |
| Expected | ≈ 190 CPU-s (v5-S1 measured 514 for 33 model-equivalents ≈ 15.6 per model; 12 models) |
| GO | granted by Claude under the owner's delegation of 2026-12-01, after an independent AI review (APPROVE WITH CHANGES at 4cbcab3; changes applied) |

Arms (× seeds 10, 11, 12): `old-corpus` (positive control), `augmented-v4` (negative control), `r1-lr1e-4`, `r1-clip0.1`.
Verdict by v5's frozen `gate_g1` and `select`: void if a control misbehaves; else the first candidate passing G1 on every seed goes to v7-S2; else stop.

## Command

```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v7/scripts/run_research_stage.py \
  --lane navigation --stage v7-S1 --cpu-quota-k 1 --runtime-max-sec 2160 --worst-case-cpu 2165 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v7-s1/go-S1.json \
  --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v7-s1/receipt \
  -- \
  /usr/bin/env CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  PYTHONPATH=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v7/src:/home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v7/scripts \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v7/scripts/train_male_navigation_v7.py \
  --go /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v7-s1/go-S1.json \
  --corpus-pin /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v4-data/S0z/corpus-pin.json \
  --a0-report /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-a0/report.json \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v7-s1/train
```

## Pre-launch

1. `CUR` (`.worktrees/navigation-v7`) clean (`git status --porcelain --untracked-files=all` empty) at the GO's HEAD; T-f/T-h at pins and clean.
2. `E/male-v7-s1` holds only `go-S1.json`; no `v7-S1` ledger row.
3. Plan command prints the derivation sha above.
4. GO dry check: the exact trainer command outside the runner must refuse only with "runs only inside a run_research_stage.py census unit".
5. Quiet host; ≥ 1.25 GiB free on `E`.

## Post-run

Receipt complete/drained/rc 0/no survivors; `charged` row; `train/report.json` + matching `publication.json`, no `failure.json`,
12 completed models, `screen` recorded verbatim. Independent audit recomputes G1 and the verdict from the checkpoints, checks the
control checkpoints equal v4's, and reports v6-D0's readout metrics (layer-2 dead fraction) for every v7 checkpoint.
