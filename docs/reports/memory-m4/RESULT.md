# Memory stage memory-M4: result (24-row sample of development block 1: 22/24 complete, every checked prediction met, probe matched every native commitment)

memory-M4 ran 24 per-row stages once each on 2026-12-02 (11:26–18:49 IST), all from tree `837c785c`, through the
detached launcher `scripts/run_memory_m4_batch.py`.

- **Rows:** the first 24 of the pre-registered seeded order of unregistered development block 1
  (`census_order()`, seed 20261203), fixed before any run.
- **Decision:** one batch GO, granted by Claude under the owner's delegation of 2026-12-01, with per-row GO records
  generated from computed hashes. The pre-GO delta review was NO-GO on launcher resume, then APPROVE after fixes. These
  are AI reviews, not human acceptance.
- **Runtime:** the memory-M2 runtime (`v2-reacquire-v1`), unchanged.
- **Predictions:** fixed before any run by the zero-CPU commitment probe (`commitment-probe-block1.json`, sha
  `1f9e3007…`).
- **Label:** feasibility. Not the registered v3 development phase.
- **Batch:** 24 launches, each once and in order, then `batch-complete`. No HALT and no reviewed-halted rows. All 24
  receipts are complete and drained, rc 0, with no survivors and exactly one charged ledger row each.

**Reading.** `analysis.json` comes from the pre-registered `scripts/analyze_memory_m4.py`. An independent read-only
AI audit (`AUDIT.md`) did three things:
- it reproduced the file byte for byte (sha `d74a82cb…`);
- it re-derived every primary measure and control from the raw records, without calling the analysis code;
- it found no discrepancy in identity, receipts, ledger, commitments, controls, scores, contrasts or search totals.

Verdict: **PASS WITH NOTES**. The notes are disclosures, below; none changes a reading.

## Primary measures (pre-registered; the row is the unit)

| Measure | Result |
| --- | --- |
| Readings | **22 complete**, 2 "incomplete: descriptive only" (rows 22 and 12) |
| Completion | **22 / 24**, exact Clopper–Pearson 95% interval 0.730–0.990 |
| Probe/native first-commitment agreement | **288 / 288** kind × condition cells |
| Rows with every checked signed prediction met | **22 / 22** rows checked |
| Signed change-kind predictions (registered count) | 37 specified, 33 checked, **33 met** |
| Determinism checks (`own − no-U = 0` in "same" rows) | **11 / 11** met |

**The independent unit is the row.** The 33 met predictions come from 22 independent trajectories, not 33:
- in every "avoid" row, no-U and swapped are trace-identical;
- in every "same" row, own and no-U are trace-identical.

**Controls hold in every reported row** (from the raw arrays, per the audit):
- G-sham, 72/72: own and sham are byte-identical in every array, cameras included, apart from latency fields.
- No-event identity, 24/24, across the four conditions.
- Scores, 288/288 cells: continuation ticks, capped ticks, goal and the route-commit lists all match the report.

## Per-row readings (change kind, capped ticks; predicted sign in parentheses)

Generated from `analysis.json`, the probe and the ledger rows. "Searches" are the pre-registered distinct reacquire
episodes, which exclude sham; the number in parentheses went the long way. Launch is the position in the
pre-registered order.

| Launch | Row | Regime | Probe pattern | own − no-U (pred) | own − swapped (pred) | Reading | Searches (long way) | CPU-s |
| ---: | ---: | --- | --- | ---: | ---: | --- | ---: | ---: |
| 1 | 32 | local_cue | avoid | -316 (<0) ✓ | -316 (<0) ✓ | complete | 8 (4) | 640.927 |
| 2 | 39 | paired_cue | same | 0 (0) ✓ | -350 (<0) ✓ | complete | 0 (0) | 541.912 |
| 3 | 15 | paired_cue | same | 0 (0) ✓ | -329 (<0) ✓ | complete | 1 (0) | 544.292 |
| 4 | 3 | paired_cue | same | 0 (0) ✓ | -301 (<0) ✓ | complete | 0 (0) | 539.330 |
| 5 | 30 | local_cue | avoid | -347 (<0) ✓ | -347 (<0) ✓ | complete | 0 (0) | 574.355 |
| 6 | 45 | paired_cue | same | 0 (0) ✓ | -269 (<0) ✓ | complete | 7 (0) | 582.265 |
| 7 | 6 | local_cue | same | 0 (0) ✓ | -353 (<0) ✓ | complete | 2 (0) | 550.793 |
| 8 | 36 | local_cue | avoid | -301 (<0) ✓ | -301 (<0) ✓ | complete | 0 (0) | 557.787 |
| 9 | 13 | paired_cue | avoid | -172 (<0) ✓ | -172 (<0) ✓ | complete | 4 (2) | 593.272 |
| 10 | 10 | local_cue | same | 0 (0) ✓ | -351 (<0) ✓ | complete | 1 (0) | 561.050 |
| 11 | 24 | local_cue | same | 0 (0) ✓ | -318 (<0) ✓ | complete | 0 (0) | 572.004 |
| 12 | 46 | local_cue | avoid | -342 (<0) ✓ | -342 (<0) ✓ | complete | 10 (5) | 662.195 |
| 13 | 7 | paired_cue | same | 0 (0) ✓ | -324 (<0) ✓ | complete | 2 (1) | 1099.978 |
| 14 | 33 | paired_cue | avoid | -317 (<0) ✓ | -317 (<0) ✓ | complete | 0 (0) | 1129.848 |
| 15 | 31 | paired_cue | avoid | -326 (<0) ✓ | -326 (<0) ✓ | complete | 0 (0) | 1149.536 |
| 16 | 0 | local_cue | avoid | -314 (<0) ✓ | -314 (<0) ✓ | complete | 0 (0) | 1126.546 |
| 17 | 18 | local_cue | avoid | -316 (<0) ✓ | -316 (<0) ✓ | complete | 0 (0) | 1038.794 |
| 18 | 21 | paired_cue | same | 0 (0) ✓ | -304 (<0) ✓ | complete | 0 (0) | 956.206 |
| 19 | 26 | local_cue | avoid | -328 (<0) ✓ | -328 (<0) ✓ | complete | 0 (0) | 1011.116 |
| 20 | 25 | paired_cue | same | 0 (0) ✓ | -323 (<0) ✓ | complete | 7 (0) | 992.873 |
| 21 | 22 | local_cue | avoid | -323 (<0) unchecked | -323 (<0) unchecked | incomplete: descriptive only | 15 (0) | 1181.053 |
| 22 | 1 | paired_cue | avoid | -301 (<0) ✓ | -301 (<0) ✓ | complete | 1 (0) | 1034.635 |
| 23 | 12 | local_cue | avoid | -72 (<0) unchecked | -72 (<0) unchecked | incomplete: descriptive only | 4 (0) | 1103.017 |
| 24 | 20 | local_cue | same | 0 (0) ✓ | -318 (<0) ✓ | complete | 10 (0) | 1169.601 |

**Pattern:**
- **Avoid rows (11 complete):** own memory avoids the closure that no memory and the wrong memory walk into, by −172
  to −347 ticks.
- **Same rows (11, all complete):** own memory equals no memory, and only the wrong memory pays the detour, by −269
  to −353.
- **Incomplete rows 12 and 22:** their change contrasts (−72, −323) have the predicted sign. They are **not counted
  as met** because the rows read incomplete.

## The two incomplete rows are one geometry, not two independent failures

- **Which owners missed the goal.**
  - Row 22: null no-U and swapped, and all four no-event owners.
  - Row 12: null own and sham.
  - These 8 owners are only 2 distinct trajectories.
- **None hit the 900-tick cap or a stage stop.** All ended with `Memory-v2 supervisor failure: waypoint_timeout` at
  tick 1118 (continuation 435).
- **Timeline, identical in both rows.** The subject-z exit at (1.2, 1.0) becomes the active waypoint at the detour
  (tick 818), with deadline 818 + 300.
- **What happened.**
  - The fly circles the exit at 0.35–0.39 m, a lap about every 100 ticks.
  - The arrival radius is 0.35 m; the closest approaches were 0.353 m (row 22) and 0.357 m (row 12).
  - Short-way right-turn searches fire each lap.
- **Row 20 shares this geometry** (north subject-z leg, detour (0.6, 1.2), exit (1.2, 1.0)). It orbits twice, then
  escapes and completes.

The 22/24 interval stands as registered. Its two failures are not two independent draws: they are one
geometry-specific near-miss orbit, which the waypoint deadline cuts off.

## Searches (secondary)

| Count | Episodes | Long way | Search ticks |
| --- | ---: | ---: | ---: |
| Pre-registered "distinct" (excludes sham only) | 72 | 12 | 2,472 |
| Physically distinct (byte-identical trajectories within a row merged; audit) | 32 | 7 | 1,076 |

- **The pre-registered count repeats replicated trajectories.**
  - Row 46 alone reads 10 episodes, 5 long-way, but is really 2 and 1.
  - The audit checked that the merge is sound: no pair has an equal trace digest but different poses.
- **Long way, physically distinct:** 7 of 32 (about 22%). By the registered count it is 12 of 72 (17%).
- **Every long-way episode has the same shape.** It is a goal search at the route exit, with the goal behind-left
  (+94° to +164°). There the last-side rule kept turning right after a right-turn exit search.
- **All 52 exit-waypoint searches went the short way.** This is a specific, known weakness of the last-side rule, and
  it is where a better non-privileged rule would help.

## Mechanism (change kind: detour + route leg + exit-to-goal leg; from the audit)

- **Row 30 (avoid, no searches):** −347 = −353 + 6 + 0.
- **Row 39 (same):** own − swapped −350 = −353 + 4 − 1.
- **Row 32 (avoid, with searches):** −316 = −327 + 5 + 6. The searches cancel between conditions, and the null +95
  comes from the hand-off searches.
- **Row 12 (incomplete, −72):** −72 = −306 (detour avoided) + 238 + (−4).
  - The +238 is own circling the subject-z exit twice (98 search ticks).
  - no-U enters that exit in a nearly identical state ((0.51, 0.85), heading 25°, against own's (0.60, 0.84), 31°)
    and arrives without searching.
  - The memory benefit is real, and the exit orbit gives most of it back.

## Cost and host conditions

**Charged:** 19,913.386 CPU-s against the expected ~13.7k (+45%). That is within the batch's worst case of 24 ×
1,800 = 43,200 CPU-s.
- Memory lane: 22,870.013 of 43,200.
- Ledger total, all stages: 26,120.1 CPU-s (7.26 CPU-h). Including the earlier report-based audit and final charges,
  the total is about 8.55 of 24 CPU-h. The protocol had expected about 5.5 and about 6.8.

**Why the overrun: the host, not the rows.**
- Rows launched before 14:03 charged 539–662 CPU-s; every row launched after charged 956–1,182.
- CPU per tick went from about 100 ms to about 200 ms, at similar tick counts.
- **Cause (audit, from the upower history and the journal):**
  - the laptop ran on battery from 14:02;
  - "LOW Battery" was logged at 15:20, followed by a low-battery suspend from 15:30 to 15:45;
  - charging resumed at 15:45, and the battery was full at 17:24.
- **Unexplained residual:** after the battery was full, policy latency stayed at about 1.85× the morning's.
- **Effect on results:** none. The cost only reflects the host. The simulation is deterministic; for example, row 0's
  no-event/own owner ran across the suspend, and its arrays are byte-identical to its siblings that ran after the
  resume.

**Fragility, as a precondition for any further native stage.**
- In the slow regime, one owner (row 33) took 128.6 s against the 150 s per-condition deadline.
- An owner running to the 900-tick cap at that speed (about 215–240 s) would have hit the deadline. That did not
  happen in M4.
- **Before any new native stage:** the host must be on AC power, and per-tick CPU must be confirmed back near the
  morning's ~100 ms.

**Disk.**
- The protocol limited the sample to 24 rows on a ~1.2 GiB per-row estimate. The apparent size is right: the 24 rows
  total 27.8 GiB, about 1.16 GiB each.
- But `/home` is btrfs with zstd compression, so free space fell only about 7 GiB (44 → 37 GiB).
- The stated reason for stopping at 24 therefore overstated the real disk cost. The other 24 rows would likely fit.
- The sample was fixed by seed before any run, so it stays outcome-blind. Running the other 24 rows would be a separate
  stage with its own manifest, review and GO, after the host precondition above.

## What this does and does not show

**It shows.** On 24 seeded rows of an unregistered development block, with the field-of-view hand-off fixed:
- **The zero-CPU probe predicts every native first commitment:** 288 of 288 cells.
- **Own memory avoids a real closure:** in 11 complete avoid rows, by 172 to 347 ticks.
- **Specificity:** in 11 same rows, own memory equals no memory while the wrong memory pays the detour.
- **Every checked signed prediction was met:** 22 of 22 rows.
- **The family design completes in 22 of 24 rows.** The two failures are one exit-orbit geometry.

Together with M2 and M3 (block-0 rows 4, 9, 42 and 17), 28 families from two development blocks have run, and 26 of them are complete.

**The hand-off fix is still imperfect.** The last-side rule goes the long way on goal searches with the goal
behind-left, in 7 of 32 physically distinct searches. It also cannot break the near-miss exit orbit of one geometry.

**Not claimed** (from the protocol):
- Not the registered v3 development phase. Block 1 is unregistered and the condition set has 4 conditions, not 9.
- No population effect beyond this block.
- No biological, physical, capability or qualification claim.

## Disclosures

- **Protocol hashes.** `protocol_sha256` means the protocol JSON (`89b3a9cc…`) in the GO records and ledger, but the
  code protocol (`e0e73aa5…`) in `report.json`. The audit checked both.
- **Inherited text.** `row-screen-block1.json` carries the driver's hardcoded `preference` and `chosen_row_disclosure`
  text, which describe block-0 row 4. It is inherited text and plays no part in admission.
- **Block 0.** M1–M3 ran 4 of the 48 registered block-0 families natively (rows 4, 9, 17 and 42), under a
  non-registered runtime and a 4-condition set. Whether a registered phase excludes them is the owner's call.
- **Copy timing.** The compact copies in this directory were made after `batch-complete`. They are not part of the
  runs.

## Evidence

In this directory:
- `analysis.json` (sha `d74a82cb…`), `commitment-probe-block1.json`, `row-screen-block1.json` and `MANIFEST.md`;
- `go-decision.json` and `batch.jsonl`;
- `AUDIT.md`, the independent AI audit;
- per row in `rNN/`: `go-M4-rNN.json`, `launcher-receipt.json`, `ledger-rows.jsonl`, `plan.json` and `report.json`;
- `SHA256SUMS`.

Full raw evidence: `palimpsest-authored-test-evidence/memory-m4-r*/` and `memory-m4-batch/`.
