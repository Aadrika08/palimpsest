# Navigation v5 stage v5-S1: execution manifest (five-arm fix screen)

| Item | Value |
| --- | --- |
| Protocol | `docs/plans/m7-navigation-v5-mode-consistent-advice-protocol.json` sha256 `1e88d5c0eb43cd9a33cbbfb453bf3aa089cb885244ad528d2a503f8f6bd2cd12` |
| Trainer | `scripts/train_male_navigation_v5.py`, imported over `scripts/train_male_navigation_v4.py`; every behaviour-source sha is recorded by the trainer in `protocol.json` (`source_code`) |
| A0 report | `E/male-v5-a0/report.json` sha256 `56af6aaa56f6e5a51de03c3647f3a805ce0bdb4cfc0c4e3778b9f4c8e4441438` (outcome `proceed-to-S1-screen`, `g1_calibrated: true`) |
| Corpus pin | `E/male-v4-data/S0z/corpus-pin.json` sha256 `f6115c1e03d5aec37ac2463cc833bbd8fbea06403a8ae1c98e6a3f049b6b29b7` (data manifest `4a1be092…`) |
| Schedule derivation | sha256 `db1b578859e097dd84bcccd7ff669b1527436e8dc2fc31a4167c95d97b6a8706` (from the plan command below; pure function of the manifest and A0 report) |
| Data child | v4's T-f port reader `E/male-v4-trees/port-t-f` at `88c1a0f6…` and T-h at `0789b2ed…` (clean), unchanged from v4 S1 |
| Model inputs | v4's pinned graph `5aba0fef…`, extraction manifest and cell `707cba79…` (`upstream/fly-gym` at `8d96459` in `CUR`) |
| Lane / stage | navigation / `v5-S1`, k = 1, RuntimeMaxSec 4,000, worst case 4,005 CPU-s |
| Ledger before | navigation 1,262.448568 (v4 1,250.835227 + v5-A0 11.613341); 1,262.448568 + 4,005 = 5,267.45 ≤ 14,400 |
| Scientific attempt | yes; one attempt; no retry |

## Arms (each × seeds 10, 11, 12, in this order per seed)

| Arm | Corpus (rows) | Updates × 32 rows | Role |
| --- | --- | ---: | --- |
| `old-corpus` | v4 old, 2,117 | 1,440 | positive control; must pass G1 on every seed |
| `augmented-v4` | v4 augmented, 7,197 | 1,440 | negative control; must fail G1 on every seed |
| `augmented-r1` | old + 27 R1 fragments, 6,495 | 1,440 | candidate 1 |
| `augmented-4x` | v4 augmented, 7,197 | 5,760 | candidate 2 |
| `augmented-r1-4x` | old + R1, 6,495 | 5,760 | candidate 3 |

`old-corpus` and `augmented-v4` use v4's exact schedule shas, so they should reproduce the v4 checkpoints.
**Expected CPU** is about 1,000 s: 33 model-equivalents at ≤ 29 s each. Wall time is about the same at k = 1.

## Decision (frozen: `gate_g1`, `select`)

- **G1, per model, on recorded-dev 1008–1011.** The heading circular-std ratio must be ≥ 0.5, and the heading
  correlation must be > 0 and finite. Velocity is reported only.
- **Screen verdict.**
  - `void-old-corpus-failed-G1` or `void-control-passed-G1`: stop.
  - `no-candidate-passed-G1`: stop, and publish the screen as the finding.
  - `selected`: the first of `augmented-r1`, `augmented-4x`, `augmented-r1-4x` that passes on every seed goes to
    v5-S2. No scene is minted before this verdict.
- G1 is an open-loop proxy. Only v5-S2's closed-loop goals test capability.

## GO record (`E/male-v5-s1/go-S1.json`)

```json
{"decision": "GO", "lane": "navigation", "stage": "v5-S1",
 "protocol_sha256": "1e88d5c0eb43cd9a33cbbfb453bf3aa089cb885244ad528d2a503f8f6bd2cd12",
 "a0_report_sha256": "56af6aaa56f6e5a51de03c3647f3a805ce0bdb4cfc0c4e3778b9f4c8e4441438",
 "corpus_pin_sha256": "f6115c1e03d5aec37ac2463cc833bbd8fbea06403a8ae1c98e6a3f049b6b29b7",
 "schedule_derivation_sha256": "db1b578859e097dd84bcccd7ff669b1527436e8dc2fc31a4167c95d97b6a8706",
 "manifest_sha256": "<sha256 of this file>", "current_tree_head": "<CUR HEAD>",
 "cpu_quota_k": 1, "scientific_attempt": true, "granted_by": "<owner>", "granted_at": "<date>"}
```

The trainer checks decision, lane, stage, protocol, A0 report, corpus pin, derivation, `granted_by` and `granted_at`.

## Command

```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v5/scripts/run_research_stage.py \
  --lane navigation --stage v5-S1 --cpu-quota-k 1 --runtime-max-sec 4000 --worst-case-cpu 4005 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-s1/go-S1.json \
  --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-s1/receipt \
  -- \
  /usr/bin/env CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  PYTHONPATH=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v5/src:/home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v5/scripts \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v5/scripts/train_male_navigation_v5.py \
  --go /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-s1/go-S1.json \
  --corpus-pin /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v4-data/S0z/corpus-pin.json \
  --a0-report /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-a0/report.json \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-s1/train
```

## Pre-launch checks

1. In `CUR`, `git status --porcelain --untracked-files=all` prints nothing, and `git rev-parse HEAD` equals the
   GO's `current_tree_head`. T-f and T-h are at their pinned heads, and both trees are clean.
2. `E/male-v5-s1` holds only `go-S1.json`, and the ledger has no `v5-S1` row.
3. **Plan.** The trainer command without `--go` and `--output`, run outside the runner, prints derivation sha
   `db1b5788…`.
4. **GO dry check.** The exact trainer command (with `--go` and `--output`) is run **outside** the runner. It
   writes nothing, because `main` checks the GO, then that the output is fresh, then that it is inside a unit. The
   only acceptable result is the refusal "runs only inside a run_research_stage.py census unit". Any other refusal
   (for example a GO sha typo) is fixed before launch, so the single attempt is not spent on it.
5. At least 1 GiB + 256 MiB is free on the `E` volume, and the host is quiet. RuntimeMaxSec is wall time; a
   timeout leaves no `failure.json` and charges 4,005.

## Post-run gate

- **Unit.** The receipt is `complete` and `drained`, with returncode 0 and no survivors, and the ledger has a
  `charged` `v5-S1` row.
- **Report.** `train/report.json` has a matching `publication.json`, no `failure.json`, 15 completed models, and
  `screen.verdict` and `screen.selected_arm` recorded verbatim.
- **Audit.** Before any claim, an independent read-only audit:
  - re-derives G1 and the screen verdict from the checkpoints;
  - checks that the `old-corpus` and `augmented-v4` state_dicts equal the v4 S1 checkpoints;
  - checks that those two arms' G1 values equal A0's calibration values.

  This is AI review, not human acceptance.
