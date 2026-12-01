# Navigation v7 stage v7-S1: result (screen verdict `no-candidate-passed-G1`; navigation line stops)

v7-S1 ran once on 2026-12-02. Claude granted the GO under the owner's delegation of 2026-12-01 (`go-S1.json`:
protocol `e3e0cd95…`, manifest `27f09295…`, derivation `0406da09…`, tree `0cd6231`).

- **Receipt.** `complete` and `drained`, returncode 0, no survivors.
- **Cost.** It charged **208.605 CPU-s** (wall 211 s) against a 2,165 reservation. The navigation lane now stands at
  **1,987.335** of 14,400.
- **Report.** `train/report.json` (sha `6edd873b…`), with a matching `publication.json` (sha `0d676ee2…`) and no
  `failure.json`. All 12 models completed.
- **Training settings.** Per `protocol.json`, `r1-lr1e-4` trained with learning rate 1e-4 and cap 1.0.
  `r1-clip0.1` trained with learning rate 1e-3 and cap 0.1. Every arm ran 1,440 updates.

**Verdict, under the frozen v5 rule `select`: `no-candidate-passed-G1`.**

- The positive control (`old-corpus`) passed G1 on every seed.
- The negative control (`augmented-v4`) failed G1 on every seed.
- Neither candidate passed on any seed.

Claude's decision under the delegation: **no-go for v7-S2.** No scene is minted, and the navigation line stops here.

## G1 per model (recorded-dev 1008–1011; heading circular-std ratio / heading correlation)

| Arm | seed 10 | seed 11 | seed 12 |
| --- | --- | --- | --- |
| old-corpus (positive control) | 0.707 / 0.846 ✓ | 0.638 / 0.858 ✓ | 0.704 / 0.861 ✓ |
| augmented-v4 (negative control) | 0.387 / 0.082 ✗ | 0.007 / 0.572 ✗ | 0.0007 / −0.250 ✗ |
| r1-lr1e-4 | 0.095 / −0.260 ✗ | 0.127 / −0.266 ✗ | 0.113 / −0.359 ✗ |
| r1-clip0.1 | 0.012 / −0.644 ✗ | 0.008 / −0.379 ✗ | 0.009 / −0.616 ✗ |

## Descriptive observations (reported only)

- **`r1-lr1e-4`.** Its heading spread is the highest of any R1 arm in v5 or v7 (0.09–0.13), but still far below 0.5.
  Its heading is anti-correlated with the teacher target on every seed. Its teacher-row eval loss is the lowest among
  the augmented arms (0.023–0.037).
- **`r1-clip0.1`.** It stays collapsed, with a negative correlation, as the review anticipated: Adam is largely
  invariant to a global gradient rescale.
- **Readout metrics from the independent audit.** Eval mode on recorded-dev rows. "Layer-2 dead" is the fraction
  of 64 ReLUs that are zero on all 1,228 rows. "Moved" is the distance of the trainable parameters from the
  same-seed initialisation.

| Arm | Layer-2 dead (seeds 10 / 11 / 12) | Readout-input std | Moved |
| --- | --- | --- | --- |
| old-corpus | 0.750 / 0.734 / 0.625 | 0.093–0.130 | 10.8–11.6 |
| augmented-v4 | 0.9375 / 0.984 / 0.984 | 0.048–0.088 | 5.6–11.6 |
| r1-lr1e-4 | 0.594 / 0.672 / 0.5625 | 0.028–0.037 | 2.0–2.5 |
| r1-clip0.1 | 0.969 / 0.969 / 0.9375 | 0.021–0.053 | 6.6–8.6 |

- **How each candidate failed** (report-only classification):
  - `r1-lr1e-4` is *layer 2 alive but undertrained* on all three seeds: its dead fraction sits in the healthy band and
    its weights barely moved.
  - `r1-clip0.1` is *layer 2 dead anyway* (0.94–0.97).
- **Both candidates anti-correlate with the target heading on every seed.** A shared cause in the R1 corpus is
  plausible but untested.
- **Loss does not track G1.** `r1-lr1e-4` has the lowest recorded-dev loss of the non-old arms (0.044–0.060) yet
  fails G1 widely. Loss and MAE reward a collapsed output.

## What this shows

Across v5 and v7, two pre-specified screens (v5-S1 and v7-S1) tested five candidate fixes, at matched or 4× budgets:

- dropping recovery-mode advice labels;
- 4× updates;
- both together;
- a 10× lower learning rate;
- a 10× tighter gradient cap.

None restored an input-dependent heading on every seed, judged by the open-loop G1 check that was calibrated on v4.
Controls behaved in every screen. No fresh scene was used, and no closed-loop capability was tested.
`qualification_claims` is empty.

An independent read-only audit **confirmed** all of the above:

- the receipt, ledger and every sha;
- the knobs, both in `protocol.json` and in the code path;
- the six control checkpoints, tensor-equal to v4's;
- G1, recomputed for all 12 models;
- the verdict.

It also supplied the readout table. It is AI review, not human acceptance.
