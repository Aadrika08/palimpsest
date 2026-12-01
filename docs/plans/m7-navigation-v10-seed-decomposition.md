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

The independent audit computes all of these from the report and the checkpoints.

**A0 (primary): a binary 3×3 table.** Each cell of the factorial is marked *collapsed* (G1 ratio below 0.1, or
undefined) or *escaped*. The pattern is then classified as one of:

| Label | Pattern |
| --- | --- |
| init-determined | status is constant within every init row, but not across the whole table |
| order-determined | status is constant within every data-order column, but not across the whole table |
| uninformative | all nine cells share one status |
| interaction | anything else, including a single escaping cell |

**A1 (secondary): log-scale decomposition.**

- Take y = log10(max(ratio, 0) + 1e-4), with an undefined ratio counted as 0.
- Compare the range of the init-row means of y with the range of the data-order-column means.
- A factor is dominant only if its range is *strictly* more than twice the other's. Anything else is *mixed*,
  including the case where both ranges are 0.
- A1 is secondary because differences among collapsed models alone can decide it.

**A2: collapse rates.** Report the collapse rate and the G1 pass rate for the augmented diagonal against the old
diagonal.

- Rates are computed over seeds 10–22, and, as a secondary free of the seeds that generated the hypothesis, over
  seeds 13–22 only.
- Each rate gets an exact Clopper–Pearson 95% interval.
- Comparisons are descriptive (whether intervals overlap); no named test is used.

**A3: determinism.** The six diagonal replays must be tensor-equal to the matching v4 S1 checkpoints. The JSON
protocol lists the exact file pairs. If they are not, A0 to A2 are not interpreted.

The trainer prints v5's `screen` verdict, but in v10 that verdict is not a decision.

## Disclosures

- The seed hypothesis came from the same recorded-dev rows used here.
- Seed 10 was also the seed whose unmodified control collapsed least.
- All results are descriptive of this corpus, clock and model.

## Budget and time box

- **Budget:** about 520 CPU-s expected, with a worst case of 2,165. The navigation lane stands at 2,566.0.
- **Time box:** start by 2026-12-03 23:59 IST.
