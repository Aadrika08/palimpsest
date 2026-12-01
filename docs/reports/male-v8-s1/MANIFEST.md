# Navigation v8 stage v8-S1: execution manifest (advice dose x readout activation)

| Item | Value |
| --- | --- |
| Protocol | `docs/plans/m7-navigation-v8-advice-dose-protocol.json` sha256 `295901772563c099dd2128ef1d6441647bc617554e6cf39ab7cbfa2c23f5ff11` |
| Trainer | `scripts/train_male_navigation_v8.py` sha256 `aee4c4d1269d06eedc9d5490deeaca0502a6ff751d2ae7f40a4e80609da1e1f7` (declared-edit copy of v7, over `train_male_navigation_v4.py`); behaviour-source shas recorded in `protocol.json` |
| A0 report (pinned for provenance; R1 not used) | `E/male-v5-a0/report.json` sha256 `56af6aaa56f6e5a51de03c3647f3a805ce0bdb4cfc0c4e3778b9f4c8e4441438` |
| Corpus pin | `E/male-v4-data/S0z/corpus-pin.json` sha256 `f6115c1e03d5aec37ac2463cc833bbd8fbea06403a8ae1c98e6a3f049b6b29b7` |
| Schedule derivation | sha256 `e3f4763e7de7c4402e6764bc7edbc83cf7e0f20f0ddbbf4cf88c1b9b947197a3` (from the plan command: the trainer command without `--go`/`--output`) |
| Runner | `scripts/run_research_stage.py` sha256 `a76de323489141165ede9a64797bfb20443b86f3b291f9fb8b24022a0df8ed5a` |
| Data child | T-f `88c1a0f6…`, T-h `0789b2ed…` (clean), unchanged |
| Lane / stage | navigation / `v8-S1`, k = 1, RuntimeMaxSec 2,160, worst case 2,165 CPU-s |
| Ledger before | navigation 1,987.334948; + 2,165 = 4,152.33 ≤ 14,400 |
| Expected | ≈ 400 CPU-s (24 models; v7-S1 measured 208.6 for 12) |
| GO | granted by Claude under the owner's delegation of 2026-12-01, after an independent AI review |

Arms (× seeds 10, 11, 12): `old-corpus` (dose 0 ReLU, positive control), `augmented-v4` (dose 12 ReLU, negative control),
`d0-leaky`, `d3-relu`, `d3-leaky`, `d6-relu`, `d6-leaky`, `d12-leaky` (primary candidate). Verdict by v5's frozen `gate_g1` and
`select` with candidates (`d12-leaky`,). Secondary (pre-registered, report-only): ReLU layer-2 never-positive median non-decreasing in dose.

## Command

```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v8/scripts/run_research_stage.py \
  --lane navigation --stage v8-S1 --cpu-quota-k 1 --runtime-max-sec 2160 --worst-case-cpu 2165 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v8-s1/go-S1.json \
  --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v8-s1/receipt \
  -- \
  /usr/bin/env CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  PYTHONPATH=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v8/src:/home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v8/scripts \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v8/scripts/train_male_navigation_v8.py \
  --go /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v8-s1/go-S1.json \
  --corpus-pin /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v4-data/S0z/corpus-pin.json \
  --a0-report /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-a0/report.json \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v8-s1/train
```

## Pre-launch

1. `CUR` (`.worktrees/navigation-v8`) clean (`git status --porcelain --untracked-files=all` empty) at the GO's HEAD; T-f/T-h at pins and clean.
2. `E/male-v8-s1` holds only `go-S1.json`; no `v8-S1` ledger row.
3. Plan command prints the derivation sha above.
4. GO dry check: the exact trainer command outside the runner must refuse only with "runs only inside a run_research_stage.py census unit".
5. Quiet host; ≥ 1.25 GiB free on `E`.

## Post-run

Receipt complete/drained/rc 0/no survivors; `charged` row; `train/report.json` + matching `publication.json`, no `failure.json`,
24 completed models, `screen` recorded verbatim. Independent audit recomputes G1 and the verdict from the checkpoints, checks the
control checkpoints equal v4's, and checks, per seed, that the `d12-leaky` state_dict differs from `augmented-v4`'s, checks leaky checkpoints carry format `palimpsest-male-reduced-leaky0.01-v1` and recomputes readout never-positive fractions and the secondary (d3/d6 ordering) verdict.
