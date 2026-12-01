# Navigation v8 stage v8-S1: result (primary not met; secondary not supported)

v8-S1 ran once on 2026-12-02. Claude granted the GO under the owner's delegation of 2026-12-01 (`go-S1.json`:
protocol `29590177…`, manifest `8f9feb90…`, derivation `e3f4763e…`, tree `fd18131`).

- **Receipt.** `complete` and `drained`, returncode 0, no survivors.
- **Cost.** It charged **376.848 CPU-s** against a reservation of 2,165. The navigation lane now stands at **2,364.183**
  of 14,400.
- **Report.** `train/report.json` (sha `65952417…`) with a matching `publication.json` (sha `44e02172…`). All 24
  models completed.

**Primary, pre-registered: not met.** Under v5's `select`:

- the positive control `old-corpus` passed G1 on every seed;
- the negative control `augmented-v4` failed G1 on every seed;
- `d12-leaky` failed G1 on every seed.

Claude's decision: **no-go for v8-S2**.

**Secondary, pre-registered: not supported.** Under ReLU, the per-dose medians of the readout layer-2 never-positive
fraction are 0.734, 0.984, 0.9375 and 0.984 for doses 0, 3, 6 and 12. Dose 6 is below dose 3, so the sequence is not
non-decreasing.

## G1 per model (heading circular-std ratio / correlation; recorded-dev 1008–1011)

| Arm | Dose | seed 10 | seed 11 | seed 12 | Passes |
| --- | ---: | --- | --- | --- | --- |
| old-corpus (ReLU) | 0 | .707/.846 | .638/.858 | .704/.861 | 3/3 |
| d0-leaky | 0 | .705/.848 | .688/.861 | .718/.836 | 3/3 |
| d3-relu | 3 | .049/.384 | .014/.236 | .004/.376 | 0/3 |
| d3-leaky | 3 | .324/−.365 | .0002/.392 | .027/−.189 | 0/3 |
| d6-relu | 6 | .336/−.108 | .000/undefined | .047/.246 | 0/3 |
| d6-leaky | 6 | .058/.494 | .005/.634 | .122/−.464 | 0/3 |
| augmented-v4 (ReLU) | 12 | .387/.082 | .007/.572 | .0007/−.250 | 0/3 |
| d12-leaky | 12 | .017/.588 | .0005/−.508 | .024/.588 | 0/3 |

## Findings (interventional where the design allows)

- **A small advice dose is enough to collapse heading.** At dose 3, three advice sources from scene 3100 (1,581
  rows), heading collapsed on every seed under both activations.
  - Dose is confounded with scene coverage, and with the shrinking share of teacher presentations at a fixed clock.
  - No ratio comes near the threshold: the lowest passing ratio is 0.638 and the highest failing one is 0.387.
- **A leaky readout neither rescues nor harms.**
  - At dose 12 it does not prevent the collapse: ratios ≤ 0.024, and the layer-2 never-positive median is 0.984,
    equal to ReLU's.
  - At dose 0 it is harmless (passes on every seed).
  - The swap is real. d12-leaky's weights differ from augmented-v4's on every seed (max |Δ| 0.24–0.75), and the
    paired arms share schedules and initialisation, so the activation is the only difference.
- **The readout-death account is weakened.** With a leaky readout, layer-2 pre-activations are still almost all
  negative, yet a leaky unit passes signal. For example, d3-leaky on seed 11 has layer 2 at 1.0 but its output still
  varies. Readout death therefore does not explain the collapse on its own; v7's `r1-lr1e-4` already pointed the same
  way.
- **Caveat on the metric.** Under the leaky activation, "never positive" is a sign statistic, not death.

An independent read-only audit **confirmed** every number above:

- the receipt, ledger and shas;
- controls tensor-equal to v4;
- the leaky swap is non-inert and its checkpoint formats are correct;
- G1 recomputed for all 24 models;
- the readout fractions and the secondary verdict.

It is AI review, not human acceptance. `qualification_claims` is empty.
