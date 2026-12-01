# Navigation v5 stage v5-A0: result

v5-A0 ran once on 2026-12-01 under the owner's GO (`go-A0.json`; protocol `1e88d5c0…`, manifest
`e0012ec6…`, tree `20e6131`). The receipt is `complete` and `drained`, with returncode 0 and no survivors. It
charged **11.613 CPU-s** against a 305 reservation; the navigation lane now stands at **1,262.449** of 14,400. The
report is `report.json` (sha256 `56af6aaa…`).

**Outcome: `proceed-to-S1-screen`.** Both gates passed:

- **Units.** Every old and advice label is planner-valued (`[0.7, steer]`) or recovery-valued
  (`[-0.35, ±0.1]`), and |turn| ≤ π.
- **G1 calibration.** All six reloaded v4 checkpoints reproduce their recorded-dev metrics. G1 passes v4's
  old-corpus arm and fails v4's augmented arm on every seed.

| v4 checkpoint | heading circular-std ratio | heading correlation | G1 |
| --- | ---: | ---: | --- |
| seed 10 old-corpus | 0.707 | 0.846 | pass |
| seed 11 old-corpus | 0.638 | 0.859 | pass |
| seed 12 old-corpus | 0.704 | 0.861 | pass |
| seed 10 augmented | 0.387 | 0.082 | fail |
| seed 11 augmented | 0.007 | 0.572 | fail |
| seed 12 augmented | 0.0007 | −0.250 | fail |

## Descriptive census (reported only; no causal claim)

| Quantity | Old corpus | Advice rows |
| --- | ---: | ---: |
| Rows | 2,117 | 5,080 |
| Recovery-labelled fraction | 0.043 | 0.138 |
| Planner-turn std (rad) | 0.341 | 1.451 |
| Label forward mean | 0.655 | 0.555 |
| Label turn circular mean (rad) | 0.028 | −0.549 |

- **Augmented-arm label means.** Forward mean is 0.584, and the circular mean of turn is −0.263.
- **v4 S2 collapsed actions** (mean forward, circular-mean turn, turn std):
  - seed 10: 0.491, −0.103, 0.18;
  - seed 11: 0.540, −0.271, 0.003;
  - seed 12: 0.528, −0.200, 0.0003.
- **Correlation of turn with goal bearing.** In the S2 rollouts it is 0.11, 0.07 and −0.04. In the
  planner-labelled advice rows it is 0.89.
- **How the teacher counter matches the labels.** 97.7% of recovery-labelled advice rows have the private counter
  already running. Every row with the counter running is labelled recovery.
- **Recovery mode versus a recent contact.** "A contact rising edge in the last k rows" agrees with the recovery
  label on 96.3% of advice rows at k = 32 and 95.5% at k = 45. Always guessing planner already agrees on 86.2%.
  The independent audit reports recall 0.936 and precision 0.820 at k = 32, and recall 1.0 and precision 0.754
  at k = 45.
- **R1 corpus.** It keeps 4,378 of 5,080 advice rows, in 27 fragments.

The seed 11 collapsed turn (−0.271) is close to the augmented arm's label-optimal constant (−0.263); seed 12's
(−0.200) is less close. That fits a
collapse to the marginal optimum that ignores the observation, whatever its cause. The S2 means were known before
A0 was frozen, and this result does not tell the candidate explanations apart. The v5-S1 screen does that.

An independent read-only audit re-derived every number above from the raw files, including G1 from the
checkpoints with a different window, and confirmed them. It is AI review, not human acceptance.
