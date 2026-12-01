# M7 navigation v9: does the width of the advice heading targets drive the collapse?

> **Status:** protocol (2 December 2026). Claude takes the stage decisions under the owner's delegation of
> 2026-12-01. The JSON [protocol](m7-navigation-v9-heading-clip-protocol.json) is authoritative.

**Why.** In v8, every advice dose of 3 sources or more collapsed heading under both ReLU and LeakyReLU readouts. That
is as little as 1,581 rows from a single scene. The original corpus with a leaky readout still passed. A descriptive
census of the hash-verified training arrays shows how different the heading targets are:

| Planner-labelled rows | Median \|heading target\| | Share with \|target\| > π/2 |
| --- | ---: | ---: |
| Original corpus | 0.019 rad | 1.5% |
| Advice | 1.203 rad | 35.2% |

The advice asks for turns that the original corpus almost never contains.

**Design (v9-S1, offline).** Every arm uses a ReLU readout, the v4 clock and seeds 10, 11 and 12. The rows,
features, velocity targets and schedules are identical to v4's augmented arm.

| Arm | Role | What changes |
| --- | --- | --- |
| `old-corpus` | positive control | nothing |
| `augmented-v4` | negative control | nothing |
| `clip-pi2` | candidate 1 | advice heading targets clipped to ±π/2. Adapted from the v6 `r1-turnclip` mapping, which clipped only the R1 rows; here all 5,080 advice rows are clipped. |
| `clip-pi4` | candidate 2 | advice heading targets clipped to ±π/4. New, and disclosed as such. It replaces ±π/8, whose dev G1 ceiling of about 0.31 made a fail near-certain. |

**Primary.** Selection follows v5's `select`. The first candidate that passes G1 on every seed is chosen, but only if
both controls behave.

**Reading.** A pass would show that bounding the advice heading targets is *sufficient* to avoid the collapse at G1.
It would not identify the mechanism.

**Fail reading.**

- A `clip-pi2` fail does not refute target width as a driver. The clip keeps the sign of the target and pins about 30%
  of advice planner rows at the bound.
- If predictions tracked the clipped labels exactly, the dev G1 ratio would be about 0.82 at ±π/2 and only about 0.51
  at ±π/4. So a `clip-pi4` fail is only weakly informative.
- A pass by `clip-pi4` alone would mostly reduce the advice heading to a sign label. It would say nothing about
  whether the advice is useful.

**Disclosures.**

- The controls' outcomes are known in advance, because they replay v8 and v4 deterministically. They now serve as a
  determinism check.
- Recorded-dev rows have been looked at by at least 13 non-control arms: v5 3, v7 2, v8 6 and v9 2.

- v9 was designed after seeing v8 and the census.
- G1 is open-loop. Only fresh-scene S2 tests capability.
- Even v4's original-corpus models reached only 1, 2 and 1 of 4 goals.

**Then.** v9-S2 runs only if a candidate is selected. It uses fresh scenes and 24 owners, with a gate of ≥ 3/4 goals
per gated seed.

**Budget.** The navigation lane stands at 2,364.2 of 14,400 CPU-s. The worst case for this stage is 2,165, and about
200 is expected.

**Time box.** S1 must start by 2026-12-04 23:59 IST.
