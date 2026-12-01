# Navigation v10 stage v10-S1: result (the collapse is set by the initialisation seed)

v10-S1 is a characterisation stage: it has no gate and uses no fresh scenes. It ran once on 2026-12-02. Claude
granted the GO under the owner's delegation of 2026-12-01 (`go-S1.json`: protocol `1e73ac5f…`, manifest
`7cd624d9…`, derivation `0d1f6da7…`, tree `7daabde`).

- **Receipt.** `complete` and `drained`, returncode 0, no survivors.
- **Cost.** Charged **510.899 CPU-s**. The navigation lane now stands at **3,076.891** of 14,400.
- **Report.** `train/report.json` (sha `7d0c74d0…`) with a matching `publication.json` (sha `9ef03a7b…`). All 32
  models completed.

The pre-registered analyses below were computed by the independent audit.

**A3, determinism: reproducible.** All six diagonal replays are tensor-equal to the v4 S1 checkpoints.

**A0, primary: init-determined.** Each cell gives the G1 heading ratio. C marks a collapsed model (ratio < 0.1),
E one that escaped.

| init \ data order | 10 | 11 | 12 |
| --- | --- | --- | --- |
| 10 | E 0.387 | E 0.182 | E 0.147 |
| 11 | C 0.0029 | C 0.0067 | C 0.0017 |
| 12 | C 0.0007 | C 0.0009 | C 0.0007 |

Collapse status is the same across every row and differs between rows, so the initialisation seed sets it.

**A1, secondary: init-dominant.** The range of init-row means is R_init = 2.413. The range of data-order column means
is R_sched = 0.260, about 9.3× smaller. This mostly restates A0, because the init-10 row drives it.

**A2, rates** (exact Clopper–Pearson 95% intervals):

| Diagonal | Seeds | Collapsed | G1 pass |
| --- | --- | --- | --- |
| augmented (advice) | 10–22 (n = 13) | 12/13 = 0.92 [0.64, 1.00] | 0/13 [0, 0.25] |
| old corpus | 10–22 (n = 13) | 0/13 [0, 0.25] | 10/13 = 0.77 [0.46, 0.95] |
| augmented, hypothesis-free | 13–22 (n = 10) | 10/10 [0.69, 1] | 0/10 [0, 0.31] |
| old corpus, hypothesis-free | 13–22 (n = 10) | 0/10 [0, 0.31] | 7/10 = 0.70 [0.35, 0.93] |

None of the four interval pairs overlap. The margin for the 13–22 G1-pass pair is thin, about 0.04.

## Findings

- **Advice augmentation collapses heading in nearly every initialisation.** Training the connectome-constrained FLYNN
  student on the v4 DAgger-style advice-augmented corpus collapsed its heading output in 12 of 13 random
  initialisations. That includes all 10 seeds that played no part in generating the hypothesis. The original corpus,
  under the same clock, collapsed in none of 13.
- **The initialisation seed decides.** Escaping the collapse depends on initialisation, not on data order.
  - Data order changes how large the escape is, not whether it happens.
  - The single escaping initialisation (seed 10) never passes G1: its best ratio is 0.387.
  - The "seed-10 escapes" seen in v5–v9 therefore all ran on the most favourable combination of all 22 augmented
    models.
- **The initialisation also fixes other quantities** (descriptive):
  - the sign of the heading correlation: about −0.25 in every init-12 cell;
  - the readout layer-1 never-positive fraction: 0.4375 in every init-11 cell and 0.484 in every init-12 cell.

  This is a hint at the mechanism, not proof of it.
- **G1's positive control is not guaranteed.** The old corpus fails G1 on 3 of 13 seeds (13, 16 and 22: ratios 0.46,
  0.49 and 0.22, correlations above 0.82). Those models are under-dispersed, not collapsed. Earlier stages used seeds
  10–12, which pass.

## Disclosures and scope

- The seed hypothesis came from the same recorded-dev rows (1008–1011). The 13–22 rates are the hypothesis-free check.
- G1 is open-loop, and no closed-loop navigation was tested.
- Results describe this corpus, this clock (1,440 × 32, Adam lr 1e-3, gradient cap 1) and this model: an
  original-topology MaleCNS-reduced FLYNN cell with a trained encoder and readout and frozen recurrent weights.
- `qualification_claims` is empty.

An independent read-only audit confirmed all of the above. It checked:

- integrity, shas and ledger;
- A3, with every pair tensor-equal;
- G1, recomputed from scratch for all 32 models;
- A0, A1 and A2, computed exactly as pre-registered.

It is AI review, not human acceptance.
