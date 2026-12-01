# Navigation v5 stage v5-S1: result (screen verdict `no-candidate-passed-G1`; v5 stops)

v5-S1 ran once on 2026-12-01 under the owner's GO (`go-S1.json`; protocol `1e88d5c0…`, manifest `26fbc34b…`,
A0 report `56af6aaa…`, derivation `db1b5788…`, tree `b2dca83`).

- **Receipt:** `complete` and `drained`, returncode 0, no survivors.
- **Charge:** **513.588 CPU-s** against a reservation of 4,005 (wall time 518 s). The navigation lane now stands at
  **1,776.036** of 14,400.
- **Report:** `train/report.json`, sha256 `ba3bd9ed…`, with a matching `publication.json` (sha `e7a3803f…`) and no
  `failure.json`. All 15 models completed.

**Verdict, under the frozen rule `select`: `no-candidate-passed-G1`.**

- The positive control (`old-corpus`) passed G1 on every seed.
- The negative control (`augmented-v4`) failed on every seed. Its G1 values equal the A0 calibration values for the
  v4 augmented checkpoints exactly.
- None of the three candidate fixes passed on every seed.

Under the protocol, v5 therefore **stops after S1**. No scene is minted, so v5-S2 and v5-S3 are not run. The owner
delegated stage decisions on 2026-12-01, and this no-go applies the pre-registered rule; it is not a judgement call.

## G1 per model (recorded-dev 1008–1011; heading circular-std ratio / heading correlation)

| Arm | Updates | seed 10 | seed 11 | seed 12 | Passed every seed |
| --- | ---: | --- | --- | --- | --- |
| old-corpus (positive control) | 1,440 | 0.707 / 0.846 ✓ | 0.638 / 0.858 ✓ | 0.704 / 0.861 ✓ | yes |
| augmented-v4 (negative control) | 1,440 | 0.387 / 0.082 ✗ | 0.007 / 0.572 ✗ | 0.0007 / −0.250 ✗ | no (as required) |
| augmented-r1 | 1,440 | 0.029 / −0.387 ✗ | 0.000 / undefined ✗ | 0.025 / 0.690 ✗ | no |
| augmented-4x | 5,760 | 0.927 / 0.136 ✓ | 0.007 / 0.473 ✗ | 0.000 / undefined ✗ | no |
| augmented-r1-4x | 5,760 | 0.610 / −0.454 ✗ | 0.000 / undefined ✗ | 0.000 / undefined ✗ | no |

"Undefined" means the heading output was exactly constant on all 1,228 rows.

## Descriptive observations (reported only; no causal claim)

- **Velocity versus heading.**
  - The R1 arms had lower recorded-dev velocity MAE than the matching unfiltered arms:
    - 1×: 0.074 / 0.005 / 0.102 for `augmented-r1`, against 0.215 / 0.160 / 0.172 for `augmented-v4`;
    - 4×: 0.013 / 0.007 / 0.010 for `augmented-r1-4x`, against 0.190 / 0.174 / 0.159 for `augmented-4x`.
  - Heading stayed collapsed on seeds 11 and 12 in every augmented arm.
  - So removing recovery-mode labels went with a forward output near the planner value. It did not go with
    restored heading variation.
- **Seed dependence.**
  - On seed 10, `augmented-4x` passed G1 (ratio 0.93), but its heading correlation is weak (0.14).
    `augmented-r1-4x` on seed 10 failed (ratio 0.610, correlation −0.454).
  - Seeds 11 and 12 stayed collapsed at 4×, and their advice-row eval loss did not fall (about 0.31–0.36 at both 1×
    and 4×).
  - For seed 10 `augmented-4x` it fell to 0.10. For seed 10 `augmented-r1-4x` it was 0.13 to 0.14.
- **Constant outputs.** Exactly constant heading outputs (std 0) appear in three augmented arms on seeds 11 and 12.

| Arm | v4 advice rows | R1 advice rows | teacher rows | recovery rows |
| --- | ---: | ---: | ---: | ---: |
| old-corpus | 0.29–0.30 | 0.33–0.35 | 0.010–0.012 | 0.015–0.016 |
| augmented-v4 | 0.27–0.32 | 0.31–0.36 | 0.038–0.048 | 0.036–0.055 |
| augmented-4x, seed 10 | 0.10 | 0.10 | 0.038 | 0.18 |

The table gives eval-mode loss by row type, from a reset, over each training-row group.

These patterns fit an optimisation failure that depends on the seed. Examples would be saturated or dead units in the
trained encoder or readout under the wide advice steering targets: planner-turn std is 1.45 rad for advice rows and
0.34 for old rows. Nothing here establishes that cause, and no diagnostic of it was pre-specified.

## What this shows and does not show

It shows that, with this frozen model and corpus (and the declared 1× and 4× budgets), **none of three cheap pre-specified fixes** restores an
input-dependent heading on every seed. The fixes were dropping recovery-mode advice labels, 4× updates, and both. The
open-loop detector G1, calibrated beforehand on v4's checkpoints, decided that.

It does not test closed-loop navigation, because no scene was run. It says nothing about other fixes, such as target
clipping, learning rate or unfreezing recurrent weights. It does not establish why heading collapses.

`qualification_claims` is empty.

An independent read-only audit confirmed the integrity, budgets and controls:

- the receipt, ledger and publication shas;
- every checkpoint sha;
- the declared update counts;
- the six control checkpoints are tensor-equal to the v4 S1 checkpoints;
- G1 recomputed from scratch for all 15 models, with the frozen `select` giving `no-candidate-passed-G1`;
- the R1 corpus: 37 sources, N = 6,495, no recovery rows.

It found two rounding errors and three wording problems, all corrected above. It is AI review, not human
acceptance.
