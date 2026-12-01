# Navigation v5 stage v5-A0: execution manifest

| Item | Value |
| --- | --- |
| Protocol | `docs/plans/m7-navigation-v5-mode-consistent-advice-protocol.json` sha256 `1e88d5c0eb43cd9a33cbbfb453bf3aa089cb885244ad528d2a503f8f6bd2cd12` |
| Script | `scripts/analyze_male_navigation_v5_a0.py` sha256 `6fd65c40d615f7136285809c57f1d8712d10c612b57f69f34825a4fb33d6c4b2` |
| G1 (frozen, imported) | `scripts/train_male_navigation_v5.py` sha256 `27d5b3db670dbc350db5b95d8ae9dd4069c761e1d9db617da02319b4c80f6362` (`gate_g1`, `predict`) |
| Runner | `scripts/run_research_stage.py` sha256 `a76de323489141165ede9a64797bfb20443b86f3b291f9fb8b24022a0df8ed5a` |
| Lane / stage | navigation / `v5-A0`, k = 1, RuntimeMaxSec 300, worst case 305 CPU-s |
| Ledger | `/home/utkarsh/.local/state/palimpsest/research-ledger.jsonl` (navigation charged before: 1,250.835227) |
| Scientific attempt | yes (one attempt; no retry) |
| Simulator / training | none (eval-mode forward passes of six retained v4 checkpoints on 1,228 recorded-dev rows) |

## Roots

| Symbol | Path |
| --- | --- |
| `CUR` | `/home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v5` (clean, HEAD recorded in the GO) |
| `E` | `/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence` |
| `E5` | `E/male-v5-a0` (holds only `go-A0.json` before launch) |

## Inputs (read only, each verified by the script before use)

- `E/male-v4-data/S0f/data/data-manifest.json` (sha256 must be `4a1be092…`); the feature-protocol digest must equal the manifest's.
- `E/male-v4-data/S0f/data/historical-arrays.npz`: each old train source must hash to its manifest `feature_target_sha256`.
- the 12 advice recordings named by the manifest's `new_sources[].path`: the features are recomputed with
  `male_model.features`, which is byte-identical to the T-f port, and every source must hash to its manifest
  `feature_target_sha256`.
- the v4 S2 `report.json` (sha256 pinned, `c96534b7…`) and its 12 augmented recordings. Each recording's run name and tick count, and the sha256 of every file the report lists, must equal the report's; only the `action` and `sensors` fields are read.

- the six v4 S1 checkpoints `E/male-v4-data/S1/train/seed-{10,11,12}-{old-corpus,augmented}.pt`, each checked against
  `male_navigation_research_v4.CHECKPOINT_SHA256`, and each must reproduce the recorded-dev loss and MAEs in the pinned v4 S1
  `report.json` (sha `6ca8af5f…`) within relative 1e-4 before its G1 result counts; recorded-dev sources 1008–1011 from `historical-arrays.npz`, each
  hashed against the manifest; model inputs via v4's pinned `admit_model_inputs` (graph, extraction manifest, cell `707cba79…`;
  `upstream/fly-gym` initialised at `8d96459` in `CUR`).

Any mismatch makes the script exit non-zero before it writes a report. That counts as an operational failure.

## Decision (frozen in the script: `units_gate`, `calibration_verdict`)

| Outcome | Meaning and next step |
| --- | --- |
| `proceed-to-S1-screen` | every label is planner- or recovery-valued with \|turn\| ≤ π, **and** G1 passes v4 old-corpus and fails v4 augmented on every seed; prepare v5-S1 |
| `b-target-space-mismatch` | stop; fixing the targets is a new owner decision |
| `g1-uncalibrated-stop` | stop; the open-loop collapse detector does not separate v4's arms, so the screen cannot be run as designed |

Everything else in the report is descriptive (`causal_claims: []`). The v4 S2 per-seed action means were
known before this script was frozen. The report also records `script_sha256` and `git_head`; the owner checks
these against the GO record by hand, because the runner only checks lane, stage and non-empty GO fields.

## GO record (`E5/go-A0.json`; placeholders replaced by the owner)

```json
{"decision": "GO", "lane": "navigation", "stage": "v5-A0",
 "protocol_sha256": "1e88d5c0eb43cd9a33cbbfb453bf3aa089cb885244ad528d2a503f8f6bd2cd12",
 "manifest_sha256": "<sha256 of this file>", "current_tree_head": "<CUR HEAD>",
 "scientific_attempt": true, "granted_by": "<owner>", "granted_at": "<date>"}
```

## Command

```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v5/scripts/run_research_stage.py \
  --lane navigation --stage v5-A0 --cpu-quota-k 1 --runtime-max-sec 300 --worst-case-cpu 305 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-a0/go-A0.json \
  --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-a0/receipt \
  -- \
  /usr/bin/env -i PATH=/usr/bin:/bin HOME=/home/utkarsh LANG=C.UTF-8 PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v5/scripts/analyze_male_navigation_v5_a0.py \
  --evidence-root /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-a0/report.json
```

## Post-run gate

- The receipt is `complete` and `drained`, with returncode 0 and no survivors, and the ledger has a `charged` `v5-A0` row.
- `report.json` exists and its decision outcome is recorded verbatim; it also carries `r1_fragments` (planner-labelled runs per advice source), which pin the v5-S1 filtered corpus.
- An independent read-only AI audit re-derives the metrics from the raw files before any claim is made. This is AI review, not human acceptance.
