# M7 navigation v7: a narrow, disclosed fix screen for the dead readout layer

> **Status:** protocol (2 December 2026). Claude takes the stage decisions under the owner's delegation of
> 2026-12-01. Every stage still gets a manifest, an independent AI review and a single attempt. The authoritative
> version is the JSON [protocol](m7-navigation-v7-readout-fix-protocol.json).

**Why v7 exists, and what is post hoc.** v6-D0 returned `none-flagged`, and v6 stopped under its own rule. However:

- Its `readout_dead` rule could not fire on readout layer 2. The healthy median there is 0.734, and 0.734 + 0.3 > 1.
- The measurements tie the four exactly-constant v5 models to a 100%-dead readout layer 2. In those models the
  final `Linear(64→2)` emits only its bias, so the output is constant by construction
  (`docs/reports/male-v6-d0/RESULT.md`).

The decision to continue was made **after** seeing D0. The two candidates were fixed **before** D0 ran: they are
exactly the ones the v6 protocol mapped to `readout_dead`. Nothing else was added. Across v5 and v7, five candidates
have been screened, all on training and recorded-dev rows. No scene has been used.

**Screen (v7-S1).** Every arm runs the 1× clock (1,440 updates × 32 rows) on seeds 10, 11 and 12.

| Arm | Role | Corpus | Change |
| --- | --- | --- | --- |
| `old-corpus` | positive control | v4 old | none |
| `augmented-v4` | negative control | v4 augmented | none |
| `r1-lr1e-4` | candidate | R1 | Adam learning rate 1e-4 only |
| `r1-clip0.1` | candidate | R1 | gradient-norm cap 0.1 only |

- G1 and `select` are v5's, unchanged.
- The cap is set through a copy of v4's `run_update_units`. That copy differs only in the cap literal, and an AST
  test checks this.
- The audit reports D0's readout metrics for every v7 checkpoint. This separates two kinds of G1 failure: layer 2
  alive but undertrained (a likely risk at lr 1e-4), or layer 2 dead even with the fix.

**Then.** S2 runs only on the first candidate that passes G1 on every seed. It uses 24 owners on fresh scene IDs
chosen by a roster screen, and the gate is ≥ 3/4 goals per gated seed. S3 uses 48 owners, ≥ 6/8, a separate GO, and
requires the lane total to stay ≤ 5,645.

**Budget.** Navigation is at 1,778.73 of 14,400 CPU-s. The worst case through S2 is 2,165 + 125 + 4,435 = 6,725.

**Time box (IST).** S1 must start by 2026-12-06 23:59 and S2 by 2026-12-08 23:59. S3 runs only if it can finish
before 2026-12-10 12:00.

**Odds, including the odds of a G1 pass.**

- **D0 is not specific.** Every augmented model has ≥ 93.75% of layer 2 dead, including the one that passed G1. The
  exact baseline, v5 `augmented-r1`, failed G1 on all three seeds.
- **`r1-clip0.1` may be nearly null.** Adam is invariant to a global rescaling of the gradient. Wherever both caps
  bind (gradient norm > 1), its trajectory matches the baseline. This is reasoned, not measured, and it is disclosed
  without changing the candidates.
- **`r1-lr1e-4` may be undertrained** at 1,440 updates.
- **Capability is unlikely even with a G1 pass.** v4's original-corpus models reached only 1, 2 and 1 of 4 goals, and a
  G1 pass does not predict ≥ 3/4.

A G1 pass is uncertain, and a capability pass is not expected.

**Not claimed.** No causal claim beyond the measurements. No capability claim without an audited held-out pass.
