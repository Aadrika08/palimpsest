# memory-M3: does the memory-M2 contrast replicate on fresh rows, under the unchanged M2 runtime?

Status: pre-registration drafted 2026-12-02, before any M3 run. It needs an independent AI review, then one GO per
row (Claude under the owner's delegation of 2026-12-01).

## Why

memory-M2 (row 4) measured own − no-U = own − swapped = −315 ticks in the change kind, +16 in null and 0 in no-event,
once the field-of-view hand-off was fixed. That is one family.

The reacquire side rule ("continue the last emitted side") was chosen knowing row 4's failure pose. On rows the rule
has never seen, it is pre-specified. M3 therefore tests the rule and the contrast together.

## What is unchanged

- **Runtime:** `v2-reacquire-v1`, `src/palimpsest/memory_decision_reacquire.py` sha `55d4cdf5…`. Both the frozen
  runtime and the rule are untouched.
- **Driver:** `scripts/memory_m3_family.py`, a declared-edit copy of the memory-M2 driver.
  `tests/test_memory_m3_family.py` pins the exact diff. The only edits are the admitted-row tuple, the stage and
  schema names, the plan path, the input files and the `--row` CLI.
- **Per-row design:** histories (memory-M0), caps, scoring, 15 owners and owner order all as in M1 and M2.

## Rows (selected before any M3 native work)

The zero-CPU probe (`scripts/probe_memory_commitments.py`, published in
`docs/reports/memory-m3/commitment-probe.json`) runs the M1/M2 evaluator-only symbolic first-commitment probe on all
48 development rows × 3 kinds × 4 conditions. It classifies each row's change kind:

| Pattern | Meaning | local_cue rows | paired_cue rows |
| --- | --- | ---: | ---: |
| avoid | no-U commits to the closure subject; own does not | 12 | 12 |
| same | own and no-U commit to the same route | 12 | 12 |

The probe also found:
- in every row, swapped commits differently from own in the change kind;
- own = sham in every row;
- no-event commitments are identical across conditions in every row.

**Draw.** `rng = random.Random(20261202)` (today's date), then `rng.choice(sorted(stratum))` for each stratum in
this order, one row each:
1. paired_cue/avoid;
2. local_cue/avoid;
3. same, either regime.

Row 4 is excluded from every stratum. The draw is committed as `draw_rows` in `scripts/probe_memory_commitments.py`
and reproduced by a test. It was run once, before this protocol was written. Its result is **rows 9, 42 and 17**. All three pass the
committed row screen (`docs/reports/memory-m1/row-screen.json`, all 48 rows pass).

| Row | Regime | Pattern | Probe change-kind commitments | Predicted own − no-U | Predicted own − swapped |
| --- | --- | --- | --- | --- | --- |
| 9 | paired_cue | avoid | own = sham route-a; no-U, swapped route-z (closure) | < 0 | < 0 |
| 42 | local_cue (mirrored) | avoid | own = sham route-z; no-U, swapped route-a (closure) | < 0 | < 0 |
| 17 | paired_cue | same | own = sham = no-U route-z; swapped route-a (closure) | **= 0** | < 0 |

Row 17 is a **specificity** row: no memory and own memory should behave identically there, while the wrong memory
(swapped) walks into the closure.

**Prediction rule.** It is fixed in `scripts/analyze_memory_m3.py`, applied to the change kind only. For X in
{no-U, swapped}:
- own − X = 0 if X commits to own's route;
- own − X < 0 if X commits to the closure subject and own does not;
- own − X > 0 in the reverse case;
- otherwise unspecified.

null and no-event are reported descriptively.

## Controls (replacing M2's C1, since fresh rows have no frozen baseline)

- **G-sham:** own and sham are identical in every kind.
- **No-event identity:** own, no-U, swapped and sham are identical in no-event, compared on status, goal,
  continuation ticks, path length, route commits and trace digest.
  - Code basis: in `_advance_memory_core` the selector (and hence U) is consulted only on a cue-state change. With
    the event disabled, the cue never changes, and `_choose` reads only facts that identical passages revise
    identically.
  - The probe agrees on all 48 rows.
- **Reacquire summary:** reported for every owner. Searches may now fire in any condition.

If a control fails for a row, that row is "not interpreted".

## Readings (per row, by `scripts/analyze_memory_m3.py`, written before the run and revised by the pre-GO review)

The analysis first checks binding, and refuses on any mismatch:
- the report's family row, code protocol (`3e9832cf…`) and stage (`memory-M3`) must match;
- the probe file must match its pinned sha (`01dd4ff4…`);
- the rows must be exactly {9, 42, 17}, and a row without a report reads "not run".

The first matching line wins:

| Reading | Condition |
| --- | --- |
| incomplete: stopped/unattempted | stage stop, unattempted owners, or a stage status other than complete. This includes a search-caused separator bypass. |
| probe/native mismatch: not interpreted | a change-kind condition's first native route commitment differs from the probe's |
| controls-failed: not interpreted | G-sham or no-event identity fails |
| incomplete: descriptive only | any of the 12 conditions failed to reach the goal (including "reacquire insufficient on this row") |
| complete | all 12 reached the goal. Each specified change-kind prediction is checked by sign. |

**Tally across rows.**
- **Substantive:** the signed predictions ("< 0") are 5 in all: rows 9 and 42 (both contrasts) and row 17
  own − swapped. Report how many of the 5 were checked and met. There is no pooled test, and each row is one family
  with n = 1 per cell.
- **Determinism check:** row 17 own − no-U is predicted to be exactly 0 by code. `_choose` reads only fact category
  and cost, and a replan needs an observed blocked sample. It is reported separately and is not counted as a
  replication.

## Stages, budget, stop rules

- **One runner stage per row:** `memory-M3-r9`, `memory-M3-r42` and `memory-M3-r17`.
  - Each has its own GO record, single attempt and receipt.
  - Each GO record names its `row`.
  - The pre-launch check and the analysis both require `report.family.row` to equal that row.
  - Order: 9, 42, 17.
  - A row's outcome does not change whether the next row runs, unless that row's receipt shows an operational
    failure caused by infrastructure. Then stop and review.
- **A separator bypass during a search** is an infrastructure stop inside that row's stage. Pre-registered: that row
  reads "incomplete (search left the admitted route)", and the remaining rows still run.
- **Per row:** worst case 1,800 CPU-s, expected about 570. Memory lane: 1,287.594 of 43,200.
- **No changes after the GO:**
  - no retries;
  - no change to rows, rule, caps or predictions;
  - the analysis output is the only source of numbers.
- **Time box:** review by 2026-12-05, runs by 2026-12-08, report by 2026-12-11.

## Not claimed

- Not the registered v3 development phase.
- No population effect.
- No biological or physical claim.
