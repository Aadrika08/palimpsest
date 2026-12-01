# Navigation v9 stage v9-S1: result (no candidate passed; cross-study seed pattern)

v9-S1 ran once on 2026-12-02. Claude granted the GO under the owner's delegation of 2026-12-01 (`go-S1.json`:
protocol `cb37d7ca…`, manifest `6d855f0b…`, derivation `59cd864c…`, tree `6f59753`).

- **Receipt.** `complete` and `drained`, returncode 0, no survivors.
- **Cost.** Charged **201.810 CPU-s** against a 2,165 reservation. The navigation lane now stands at **2,565.993**.
- **Report.** `train/report.json` (sha `b33a9210…`) with a matching `publication.json` (sha `8f31c28e…`).

**Verdict, under v5's `select`: `no-candidate-passed-G1`.** Claude's decision: **no-go for v9-S2**.

- The controls behaved exactly as in v8, which confirms the replay is deterministic.
- `clip-pi2` passed G1 on seed 10 only. The margin was small: ratio 0.540, correlation 0.184.
- `clip-pi4` failed on every seed.

| Arm | seed 10 | seed 11 | seed 12 |
| --- | --- | --- | --- |
| old-corpus | .707/.846 ✓ | .638/.858 ✓ | .704/.861 ✓ |
| augmented-v4 | .387/.082 ✗ | .007/.572 ✗ | .0007/−.250 ✗ |
| clip-pi2 (±π/2; 1,541 advice rows changed) | .540/.184 ✓ | .001/−.197 ✗ | .000/undefined ✗ |
| clip-pi4 (±π/4; 2,954 advice rows changed) | .259/.256 ✗ | .000/undefined ✗ | .355/.277 ✗ |

Each cell is heading circular-std ratio / heading correlation on recorded-dev.

## Cross-study pattern (descriptive; from v5-S1, v7-S1, v8-S1 and v9-S1)

Across the 12 non-control arms trained with advice in those four screens, G1 passed on:

- seed 10: 2 of 12 (`augmented-4x` in v5, `clip-pi2` here);
- seed 11: 0 of 12;
- seed 12: 0 of 12.

The interventions covered were:

- dropping recovery labels;
- 4× updates;
- learning rate 1e-4;
- gradient cap 0.1;
- a leaky readout;
- advice doses of 3, 6 and 12 sources;
- clipping heading targets to ±π/2 and ±π/4.

Seed 10 is also the seed where the unmodified augmented control collapses least (ratio 0.387, against 0.007 and
0.0007). So the heading collapse is robust to every single-knob intervention tried here. Whether a model escapes it
depends mainly on the training seed, which fixes both the initialisation and the remainder-start schedule. The design
does not separate those two.

## Reading

- Bounding the advice heading targets was not sufficient.
- This does not refute target width as one contributor. The clip keeps the sign, and it pins 30% (±π/2) or 58% (±π/4)
  of advice rows at the bound.
- No closed-loop capability was tested, and `qualification_claims` is empty.

An independent read-only audit **confirmed** everything above:

- integrity, with shas and the ledger checked;
- the controls, tensor-equal to v4;
- that the clip touched only the advice-row heading targets (old-corpus headings reach 2.35 rad and were left
  untouched);
- G1 recomputed for all 12 models, and the verdict;
- the cross-study counts.

It is AI review, not human acceptance.
