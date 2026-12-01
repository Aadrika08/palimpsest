# Navigation v6 stage v6-D0: execution manifest

| Item | Value |
| --- | --- |
| Protocol | `docs/plans/m7-navigation-v6-collapse-diagnosis-protocol.json` sha256 `b492660669bfe25279688719043d6b9d328dbd4a2973c2e8a101e88d53da9a0c` |
| Script | `scripts/diagnose_male_navigation_v6_d0.py` sha256 `49783b854680649f816f27efa5d000d6671b4b924cc9afb62c255a172699e4a3` |
| Runner | `scripts/run_research_stage.py` sha256 `a76de323489141165ede9a64797bfb20443b86f3b291f9fb8b24022a0df8ed5a` |
| Lane / stage | navigation / `v6-D0`, k = 1, RuntimeMaxSec 300, worst case 305 CPU-s |
| Ledger before | navigation 1,776.03648; 1,776.04 + 305 ≤ 14,400 |
| Work | eval-mode forward passes of 21 retained checkpoints (6 v4 S1, 15 v5-S1) on 1,228 recorded-dev rows; no training, no simulator |
| Inputs (each hash-checked by the script) | S0f data manifest `4a1be092…`; dev sources 1008–1011 (manifest `feature_target_sha256`); v5-S1 report `ba3bd9ed…` and its checkpoint shas; v5-A0 report `56af6aaa…`; v4 checkpoints against `male_navigation_research_v4.CHECKPOINT_SHA256`; graph and cell via v4 `admit_model_inputs` |
| Decision | `flags` in the script (rule in the protocol); `flagged` → v6-S1 with the mapped candidates; `none-flagged` → v6 stops |
| GO | granted by Claude under the owner's delegation of 2026-12-01, after an independent AI review |

## Command

```sh
/home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v6/scripts/run_research_stage.py \
  --lane navigation --stage v6-D0 --cpu-quota-k 1 --runtime-max-sec 300 --worst-case-cpu 305 \
  --ledger /home/utkarsh/.local/state/palimpsest/research-ledger.jsonl \
  --go-record /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v6-d0/go-D0.json \
  --receipt-dir /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v6-d0/receipt \
  -- \
  /usr/bin/env -i PATH=/usr/bin:/bin HOME=/home/utkarsh LANG=C.UTF-8 PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  /home/utkarsh/Work/shraddha/palimpsest/.venv/bin/python -B /home/utkarsh/Work/shraddha/palimpsest/.worktrees/navigation-v6/scripts/diagnose_male_navigation_v6_d0.py \
  --evidence-root /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence \
  --output /home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v6-d0/report.json
```

## Pre-launch and post-run

- Pre-launch: `CUR` (`.worktrees/navigation-v6`) clean at the GO's HEAD; `E/male-v6-d0` holds only the GO; no `v6-D0` ledger row.
- Post-run: receipt `complete`/`drained`/rc 0/no survivors; `charged` row; `report.json` outcome and flags recorded verbatim; an
  independent read-only audit recomputes at least the collapsed-set medians before v6-S1 is drafted against them.
