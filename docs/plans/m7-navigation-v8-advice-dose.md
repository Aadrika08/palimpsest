# M7 navigation v8: advice dose × readout activation

> **Status:** protocol (2 December 2026). Stage decisions are made by Claude under the owner's delegation of
> 2026-12-01. The authoritative version is the JSON [protocol](m7-navigation-v8-advice-dose-protocol.json).

## Question

v6-D0 found something about the FLYNN student's readout head (`Linear(2→128)`, ReLU, `Linear(128→64)`, ReLU,
`Linear(64→2)`). In every advice-augmented model, at least 93.75% of the second layer is dead. Where it is 100%
dead, the output is constant by construction.

v8 asks two interventional questions:

1. **Advice dose.** Does adding more advice rows kill the readout?
2. **Leaky readout.** Does replacing the readout's two ReLUs with LeakyReLU(0.01) prevent the collapse of heading
   into an input-independent output?

v8 was designed after seeing D0, and this is disclosed.

## Design (v8-S1: offline training only, no simulator)

- **Advice dose.** The first k of the 12 v4 advice sources, in manifest order, with k = 0, 3, 6 or 12.
- **Readout activation.** ReLU as built, or LeakyReLU(0.01).
- **Seeds.** 10, 11 and 12, giving 8 arms × 3 seeds = 24 models.
- **Clock.** The v4 clock, unchanged.
- **Controls.** Dose 0 with ReLU is v4's original-corpus arm, the positive control. Dose 12 with ReLU is v4's
  augmented arm, the negative control.
- **Primary.** Does `d12-leaky` pass G1 on every seed? Validity requires both controls to behave, under v5's `select`
  rule.
- **Secondary, pre-registered but not a gate.** Under ReLU, is the per-dose median over seeds of the fraction of
  readout layer-2 units whose pre-activation is never positive on dev non-decreasing from dose 0 to 3 to 6 to 12?
- **Confounds, disclosed.**
  - Dose takes sources in manifest order, so dose is confounded with scene coverage: d3 is scene 3100 only and d6 is
    scenes 3100–3101.
  - The advice rows added are unequal: 0, 1,581, 2,977 and 5,080.
  - Because the clock is fixed at 46,080 presentations, more advice also means fewer presentations of teacher rows.
- **Known in advance, disclosed.**
  - The ReLU dose-0 and dose-12 arms reproduce v4/v7's controls exactly: same schedules, same initialisation,
    deterministic training.
  - So the primary's validity, positive control passes and negative control fails, is near-certain.
  - The secondary's endpoint medians are already known: 0.734 at dose 0 and 0.984 at dose 12. The secondary
    therefore only tests whether d3 and d6 fall in order between them.
- **Activation is part of model identity.** Leaky checkpoints use a distinct format, which the existing policy loader
  refuses. Any v8-S2 would first need a separately reviewed loader that is aware of the activation.

## Interpreting the outcome

| Outcome | Reading |
| --- | --- |
| Leaky passes, ReLU fails, death rises with dose | A leaky readout is *sufficient* to avoid the collapse at G1 under this corpus. Readout death also rises with advice dose, which is confounded with scene coverage and teacher dilution. This does **not** show that ReLU death is the mechanism: a leak also changes optimisation in general, and v7's `r1-lr1e-4` failed with layer 2 alive. |
| Leaky fails | The activation is not sufficient. |
| No dose trend | The dose story is not supported. |

Every outcome is informative.

## Multiplicity and reuse

- Recorded-dev rows (sources 1008–1011) have been reused to judge all six candidates across v5, v7 and v8.
- The v8 hypothesis came from D0 measurements on those same rows.
- Only v8-S2's fresh scenes guard against this.
- In leaky arms, "never positive" is a sign statistic, not death. It is measured on dev rows only.

## Then

v8-S2 runs only if the primary passes. It uses fresh scenes and 24 owners, with the gate at ≥ 3/4 goals per gated
seed. A closed-loop failure is still the expected outcome, because v4's original-corpus models reached only 1, 2 and
1 of 4 goals.

## Budget and time box

- **Budget.** Navigation stands at 1,987.3 of 14,400 CPU-s. v8-S1 has a worst case of 2,165 and an expected cost of
  about 400.
- **Time box (IST).** v8-S1 must start by 2026-12-04 23:59. v8-S2, if it is earned, must start by 2026-12-07 23:59.
