# M7 navigation v10: initialisation seed vs data-order seed (a characterisation stage)

> **Status:** protocol (2 December 2026). The JSON [protocol](m7-navigation-v10-seed-decomposition-protocol.json)
> is authoritative. This stage has no gate, uses no fresh scenes and has no S2.

## Question

In the v5, v7, v8 and v9 screens, the augmented-training heading collapse was escaped only on training seed 10. That
happened in 2 of 12 non-control arms. Seeds 11 and 12 never escaped.

A training seed fixes two things at once: the model's initialisation and the data order (the matched-clock remainder
starts). v10 asks two questions:

- Which of the two sets the collapse?
- How often does the collapse occur across more seeds?

## Design

v10 trains 32 models offline. Every arm uses the v4 clock, a ReLU readout, lr 1e-3 and a gradient cap of 1.

| Arms | Corpus | Seeds |
| --- | --- | --- |
| 3 × 3 factorial: init {10, 11, 12} × data order {10, 11, 12} | augmented | the diagonal replays v4 |
| Diagonal | augmented | 13 to 22 |
| Diagonal | old | 10 to 22 (seed 10 replays v4) |

## Pre-registered analyses

The independent audit computes these from the report.

- **A1. Which seed matters.** On the factorial, take y = log10(ratio + 1e-4).
  - Compare the range of the three init-row means with the range of the three data-order-column means.
  - A factor is *dominant* when its range is at least twice the other's. Otherwise the result is *mixed*.
- **A2. How often it collapses.** "Collapsed" means a ratio below 0.1, or an undefined ratio. Report the collapse rate
  and the G1 pass rate for the augmented and the old diagonals (13 seeds each), with Clopper–Pearson 95% intervals.
- **A3. Determinism check.** The six diagonal replays at seeds 10 to 12 must be tensor-equal to v4. If they are not,
  A1 and A2 are not interpreted.

## Disclosures

- The seed hypothesis came from the same recorded-dev rows used here.
- Seed 10 was also the seed whose unmodified control collapsed least.
- All results are descriptive of this corpus, clock and model.

## Budget and time box

- **Budget:** about 520 CPU-s expected, with a worst case of 2,165. The navigation lane stands at 2,566.0.
- **Time box:** start by 2026-12-03 23:59 IST.
