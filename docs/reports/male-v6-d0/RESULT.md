# Navigation v6 stage v6-D0: result (outcome `none-flagged`; v6 stops by its rule)

v6-D0 ran once on 2026-12-02. Claude granted the GO under the owner's delegation of 2026-12-01 (`go-D0.json`:
protocol `8ee76bcb…`, manifest `0d695779…`, tree `3eae5e6`).

- **Receipt.** `complete` and `drained`, returncode 0, no survivors.
- **Cost.** It charged **2.693 CPU-s**. The navigation lane now stands at **1,778.730** of 14,400.
- **Report.** `report.json`, sha256 `a91dea99…`. It covers 15 distinct v5-S1 checkpoints in eval mode on 1,228
  recorded-dev rows.

**Outcome: `none-flagged`.** The frozen rule raises a mechanism only when at least 3 distinct collapsed models carry
its flag. Per-mechanism counts were:

| Mechanism | Collapsed models flagged |
| --- | ---: |
| `output_saturation` | 0 |
| `encoder_constant` | 0 |
| `readout_dead` | 0 |
| `readout_input_constant` | 1 |

Under the v6 protocol, **v6 stops here**, and this result is not re-scored.

## A calibration defect in the `readout_dead` rule

The rule required a dead-ReLU fraction ≥ 0.9 **and** ≥ median(H, same layer) + 0.3. On readout layer 2 the healthy
median is 0.734, so the second condition demands ≥ 1.034. No fraction can reach that. On layer 2 the flag could not
fire for any data. This is a defect in the rule's calibration, of the same kind as v5's original velocity-based G1.
It is not evidence against the mechanism. It was found after the run and is recorded, not repaired.

## Measurements (descriptive)

| Group | Readout layer-1 dead | Readout layer-2 dead | Readout-input std |
| --- | --- | --- | --- |
| Healthy (old-corpus, seeds 10–12) | 0.375 / 0.375 / 0.344 | 0.750 / 0.734 / 0.625 | 0.093 / 0.118 / 0.130 |
| Collapsed (9 models: seed 10 `augmented-r1`; seeds 11 and 12 all augmented arms) | 0.43–0.53 | 0.95–1.00 | 0.009–0.067 |
| Other augmented (seed 10: `augmented-v4`, `augmented-4x`, `augmented-r1-4x`) | — | 0.9375 / 0.953 / 0.969 | — |

- **Output saturation and encoder.** In all 15 models, no pre-tanh heading was saturated (median \|raw\|
  0.0066–0.117). No collapsed model had more than 22.1% constant encoder units.
- **Layer 2 is fully dead in exactly four models:** v5 seed 11 `augmented-r1` and `augmented-r1-4x`, and seed 12
  `augmented-4x` and `augmented-r1-4x`. These are exactly the four models whose outputs are **exactly constant**.
  With every layer-2 ReLU at zero, the final `Linear(64→2)` emits only its bias, so the output is constant by
  construction. That much is mechanical; the audit confirmed max\|output − final bias\| = 0.0.
- **Two of those four are nearly one model.** v5 seed 11 `augmented-r1` and `augmented-r1-4x` are tensor-identical
  except the final output bias (max difference 0.006). Layer 2 therefore died during their shared schedule prefix.
  Once it is fully dead, no gradient reaches anything upstream, and only that bias keeps changing. For this pair the
  most-alive layer-2 unit is dead by a margin of only about 6e-4, so "dead" holds on these 1,228 dev rows only.
- **What D0 does not establish.**
  - What killed the units.
  - Why the other collapsed models, which are 95–98% dead, still carry almost no heading variation.
  - Every augmented model, including seed 10 `augmented-4x`, which passed G1, has ≥ 93.75% of layer 2 dead.
    Healthy models have 62.5–75%. So heavy layer-2 death goes with the augmented corpus generally, not only with
    collapse.

An independent read-only audit confirmed the outcome, the counts, the rule defect and the mechanical fact. It recomputed
the readout metrics without the script's hooks, and its descriptive corrections are applied above. It is AI review,
not human acceptance.
