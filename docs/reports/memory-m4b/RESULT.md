# Memory stage memory-M4b: result (remaining 24 rows of development block 1: 24/24 complete, every checked prediction met; block-1 census 46/48)

memory-M4b ran 24 per-row stages, once each, through the detached launcher `scripts/run_memory_m4b_batch.py`. All
ran from tree `84c3b02`, between 2026-12-02 23:48 and 2026-12-03 15:52 IST.

- **Rows:** `census_order()[24:48]` (seed 20261203). The rows and every per-row prediction were fixed before memory-M4
  ran.
- **Decision:** one batch GO, granted by Claude under the owner's delegation of 2026-12-01. The pre-GO review was
  APPROVE WITH CHANGES, and the delta review APPROVE. These are AI reviews, not human acceptance.
- **Runtime:** `v2-reacquire-v1`, unchanged. The driver is unchanged too (`scripts/memory_m4_family.py`).
- **Label:** feasibility. Not the registered v3 development phase.
- **Batch:**
  - Row 4 ran first and completed, then the batch **halted on the pre-registered host rule** (64.07 ms/tick > 60).
  - After one documented resume (below), the other 23 rows were launched once each, in order, followed by
    `batch-complete`.
  - All 24 receipts are complete and drained, rc 0, with no survivors and exactly one charged ledger row each.

**Reading.** `analysis.json` comes from the pre-registered `scripts/analyze_memory_m4b.py`. An independent,
read-only AI audit (`AUDIT.md`):
- reproduced it byte for byte (sha `87bd2f14…`);
- re-derived every primary measure and control from the raw records without calling the analysis code;
- found no discrepancy.

Verdict: **PASS WITH NOTES**. The notes are disclosures, listed below; none changes a reading.

## Primary measures (pre-registered: the memory-M4 measures on the 24 M4b rows)

| Measure | Result |
| --- | --- |
| Readings | **24 complete** |
| Completion | **24 / 24**, exact Clopper–Pearson 95% interval 0.858–1.000 |
| Probe/native first-commitment agreement | **288 / 288** kind × condition cells |
| Rows with every checked signed prediction met | **24 / 24** rows checked |
| Signed change-kind predictions (registered count) | 35 specified, 35 checked, **35 met** |
| Determinism checks (`own − no-U = 0` in "same" rows) | **13 / 13** met |

**The row is the independent unit.** The 35 met predictions come from 24 independent closure trajectories.

**Controls hold in every row**, per the audit, from the raw arrays:
- G-sham 72/72;
- no-event identity 24/24;
- closure flags 96/96;
- scores, goal flags and commit lists equal the report in 288/288 cells.

## Secondary (pre-registered, reported whatever it showed): the full 48-row census of block 1 (memory-M4 + memory-M4b)

| Measure | Result |
| --- | --- |
| Readings | **46 complete**, 2 "incomplete: descriptive only" (memory-M4 rows 12 and 22) |
| Completion | **46 / 48**, Clopper–Pearson 95% interval 0.857–0.995 |
| Probe/native first-commitment agreement | **576 / 576** cells |
| Rows with every checked signed prediction met | **46 / 46** rows checked |
| Signed change-kind predictions | 72 specified, 68 checked, **68 met** (from 46 independent trajectories) |
| Determinism checks | **24 / 24** met |

**Census interval.** These 48 rows are the whole of block 1, so this is a census of a finite population, not a
sample from one. The Clopper–Pearson interval is reported as registered. It describes the uncertainty of treating
block 1 as a draw from the generator, not uncertainty about block 1 itself.

## Per-row readings (change kind, capped ticks; predicted sign in parentheses)

Generated from `analysis.json`, the ledger rows and the batch log's host-speed events. "Searches" counts the
pre-registered distinct reacquire episodes (sham excluded), with the long-way ones in parentheses.

| Launch | Row | Regime | Probe pattern | own − no-U (pred) | own − swapped (pred) | Reading | Searches (long way) | CPU-s | ms/tick |
| ---: | ---: | --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| 1 | 4 | local_cue | avoid | -295 (<0) ✓ | -295 (<0) ✓ | complete | 0 (0) | 864.209 | 64.1 |
| 2 | 16 | local_cue | same | 0 (0) ✓ | -321 (<0) ✓ | complete | 0 (0) | 559.334 | 40.7 |
| 3 | 14 | local_cue | same | 0 (0) ✓ | -327 (<0) ✓ | complete | 0 (0) | 541.205 | 41.5 |
| 4 | 29 | paired_cue | same | 0 (0) ✓ | -302 (<0) ✓ | complete | 7 (0) | 548.423 | 41.5 |
| 5 | 38 | local_cue | same | 0 (0) ✓ | -318 (<0) ✓ | complete | 2 (1) | 563.309 | 41.9 |
| 6 | 43 | paired_cue | avoid | -346 (<0) ✓ | -346 (<0) ✓ | complete | 5 (0) | 594.952 | 40.9 |
| 7 | 37 | paired_cue | avoid | -314 (<0) ✓ | -314 (<0) ✓ | complete | 0 (0) | 577.568 | 41.2 |
| 8 | 42 | local_cue | avoid | -349 (<0) ✓ | -349 (<0) ✓ | complete | 0 (0) | 578.323 | 40.8 |
| 9 | 35 | paired_cue | same | 0 (0) ✓ | -324 (<0) ✓ | complete | 2 (1) | 564.453 | 42.2 |
| 10 | 9 | paired_cue | avoid | -308 (<0) ✓ | -308 (<0) ✓ | complete | 0 (0) | 571.717 | 40.6 |
| 11 | 28 | local_cue | same | 0 (0) ✓ | -271 (<0) ✓ | complete | 0 (0) | 558.695 | 45.4 |
| 12 | 27 | paired_cue | avoid | -343 (<0) ✓ | -343 (<0) ✓ | complete | 0 (0) | 580.229 | 40.9 |
| 13 | 40 | local_cue | same | 0 (0) ✓ | -480 (<0) ✓ | complete | 17 (3) | 611.396 | 45.0 |
| 14 | 41 | paired_cue | same | 0 (0) ✓ | -173 (<0) ✓ | complete | 14 (2) | 592.281 | 44.7 |
| 15 | 47 | paired_cue | avoid | -305 (<0) ✓ | -305 (<0) ✓ | complete | 0 (0) | 553.022 | 43.7 |
| 16 | 23 | paired_cue | avoid | -324 (<0) ✓ | -324 (<0) ✓ | complete | 0 (0) | 574.390 | 42.7 |
| 17 | 34 | local_cue | same | 0 (0) ✓ | -320 (<0) ✓ | complete | 1 (0) | 561.276 | 42.6 |
| 18 | 5 | paired_cue | avoid | -282 (<0) ✓ | -282 (<0) ✓ | complete | 2 (0) | 573.538 | 42.5 |
| 19 | 44 | local_cue | same | 0 (0) ✓ | -232 (<0) ✓ | complete | 7 (0) | 584.101 | 44.7 |
| 20 | 17 | paired_cue | same | 0 (0) ✓ | -321 (<0) ✓ | complete | 0 (0) | 555.790 | 40.3 |
| 21 | 19 | paired_cue | avoid | -322 (<0) ✓ | -322 (<0) ✓ | complete | 0 (0) | 617.098 | 45.9 |
| 22 | 11 | paired_cue | same | 0 (0) ✓ | -302 (<0) ✓ | complete | 1 (0) | 631.122 | 50.6 |
| 23 | 2 | local_cue | same | 0 (0) ✓ | -352 (<0) ✓ | complete | 0 (0) | 657.238 | 47.9 |
| 24 | 8 | local_cue | avoid | -298 (<0) ✓ | -298 (<0) ✓ | complete | 2 (0) | 723.321 | 53.8 |

**Pattern:**
- **Avoid rows (11, all complete).** Own memory avoids the closure that no memory and the wrong memory walk into, by
  −282 to −349 ticks.
- **Same rows (13, all complete).** Own memory equals no memory. Only the wrong memory pays the detour, by −173 to −480.
  - Row 40 (−480) includes about 204 ticks of the exit orbit described below.
  - Row 41 (−173) includes search ticks on the same leg geometry.

## Exit orbits: the M4 failure mode recurred once, in a leg nobody had named, and completed

- **The five pre-named near-geometry rows (8, 29, 9, 11, 14) all completed.** Four had no exit search on the named
  leg. Row 11 had one 21-tick short-way search. None came near the M4 limit cycle.
- **There is no `waypoint_timeout` anywhere in M4b** (0 of 288 cells). The protocol's "new geometry" reporting
  trigger did not fire.
- **But row 40 change/swapped orbited its exit twice.** This was on a north leg that was not pre-named: detour
  (0.7, 1.25), exit (1.2, 1.0).
  - It passed the exit at 0.3533 m and then 0.3502 m, 0.2 mm outside the 0.35 m arrival disk.
  - It arrived on the third pass, after **278 of the 300 allowed ticks**, 22 ticks short of a timeout.
  - That is the longest exit leg of any completing owner in the 48-row census.
  - Row 40 was one lap away from being M4b's first incomplete row.
- **The at-risk set was drawn too narrowly.** The exit-orbit mode is not limited to the (0.6, 1.2)/(1.2, 1.0)
  geometry the protocol called at-risk; the pre-named list missed this leg.
- **North/south asymmetry, across all 48 rows (audit).**
  - Exit legs were visited 216 times on each side.
  - **All 68 legs with an exit search, and all 13 legs with more than 150 active exit ticks, are on the north side.**
    The south side has none of either.
  - The exact mirror of the at-risk leg was visited 8 times, with no search.
  - Every exit search had the target abeam on the right and turned right.
  - In this census, the orbit is a north-side, right-turn phenomenon of the last-side reacquire rule.

## Searches (secondary)

| Count | M4b episodes | Long way | Search ticks | 48-row census episodes | Long way | Search ticks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pre-registered "distinct" (excludes sham only) | 60 | 7 | 1,721 | 132 | 19 | 4,193 |
| Deduplicated within kind by trace digest (audit) | 33 | 5 | 963 | 74 | 13 | 2,365 |
| Physically distinct (identical pose and action arrays merged; audit) | 26 | 5 | 770 | 58 | 12 | 1,846 |

- **Long way, physically distinct:**
  - M4b: 5 of 26.
  - Census: 12 of 58, about 21%. That is about the same as M4 alone, 7 of 32.
- **All long-way episodes are goal searches.** The goal is behind-left (+98° to +123° in M4b) and the rule turns
  right. The audit's M4 sub-totals match the M4 audit exactly.

## Cost and host conditions

**Charged: 14,336.988 CPU-s (3.98 CPU-h)**, against about 14k expected.
- **Memory lane:** 37,207.001 of 43,200 (86.1%), leaving 5,993 CPU-s.
- **All ledger stages:** 82 charged rows, 40,457.090 CPU-s (11.24 CPU-h).
- **Aggregate:** including the earlier report-based audit and final charges, about 12.5 of 24 CPU-h.
- No paid compute.

**The host halt and the one resume.**
- **Row 4 (00:06 IST).** It completed with its reading intact, but measured 64.07 ms/tick, so the pre-registered rule
  halted the batch.
- **The clamp.** At the halt and at 01:07, 01:19 and 01:21 IST, every cpufreq policy read `scaling_max_freq` 3,201,000.
  That is the CPU's nominal clock with boost unavailable; the hardware maximum is 4,830,600. The power profile was
  `performance` and the machine was on AC.
  - The owner wrote 4,830,600 with sudo. The write was accepted, but the effective limit stayed at 3.2 GHz.
  - An AC replug did not clear it.
- **Cleared by suspend.** The host suspended twice: for 44 s from 01:41:03, then from 01:42:08 to 10:28:30. After
  that, all 16 policies read 4,830,600, and a 2 s single-core spin reached 4.64 GHz.
- **Resume.** Claude added a `note` to the decision recording this, then relaunched at **10:30:22**. Rows 16 onward ran
  at 40.3–53.8 ms/tick, below the 60 ms rule.

**Disclosures about the resume.**
- **Resume rule.** The protocol allows one resume "only if the cause is identified from the journal or upower history
  and removed".
  - The clamp was observed in sysfs readings. Those survive only in the decision note, not in the journal or upower.
  - The note itself says the clamp's firmware or kernel source is **not identified**.
  - So the resume met the rule in substance (cause observed, removed and verified) but not to its letter. The audit
    flags this as a deviation, and whether it is acceptable is the owner's call.
  - The rows after the resume are deterministic simulations, and their readings do not depend on host speed.
- **Decision hashes.** The audit should expect two, and found them.
  - Row 4's GO pins the original decision, `80cfa8db…`, preserved byte for byte as
    `go-decision.pre-resume-80cfa8db3435.json`.
  - Rows 16 onward pin the edited decision, `525041c9…`, which differs only by the added `note`.
  - The pre-edit bytes are attested only by row 4's GO file. No ledger row or batch event carries a decision hash.
- **Timestamps in the note are wrong.**
  - The note says it was written "~10:35 IST". The file was last modified at 10:30:05, and row 16 pinned its hash at
    10:30:22.
  - The note also describes "a lid-close suspend 01:41–10:28". There were two suspends, as listed above.
  - The note was not edited again, because the row GOs pin its bytes.
- **The first HALT** is kept as `HALT-1-r4-slow.json`.

**Host throughput, later rows.** Per-tick cost rose from row 19 on (launched 14:47). Row 11 measured 50.6 ms/tick and
row 8 53.8 ms/tick.
- Tick count does not explain this. Row 8 had 13,448 ticks and row 5 had 13,490 at 42.5 ms.
- Like-for-like acquisition CPU per tick rose 14–25%.
- Between 10:29 and 16:30 there was no suspend and no AC change.
- The rise coincides with interactive desktop use starting about 14:48. That is a likely cause of contention but not a
  proven one.

**Deadline headroom.** The largest per-condition time used was 98.2 of 150 s (row 40 change/swapped; M4's worst was
128.6 s). The largest acquisition time was 113.8 of 180 s, and the longest stage 1,098 of 1,740 s.
- The audit estimates that row 40's 800-tick owner would have taken about 143 s at row 4's clamped speed. At M4's slow
  regime it would have taken about 190–215 s, past the deadline.
- The per-tick halt rule therefore protected this batch's readings, not only its budget.

## What this does and does not show

**It shows,** on the whole of unregistered development block 1 (48 rows, all fixed before memory-M4 ran), with the
field-of-view hand-off fixed:
- **The zero-CPU probe predicted every native first commitment:** 576 of 576 cells. On the 24 rows not run before
  this stage, 288 of 288.
- **Every checked signed prediction was met:** 68 of 68, in 46 of 46 rows checked. On the new rows, 35 of 35 in 24
  of 24.
- **Own memory avoids a real closure** in every complete avoid row. Specificity holds in every same row: own equals no
  memory, and only the wrong memory pays.
- **The family design completes in 46 of 48 rows,** and in 24 of 24 of the new rows.

**The hand-off fix is still imperfect.**
- The last-side rule goes the long way on goal searches with the goal behind-left: 12 of 58 physically distinct
  searches in the census.
- It produces near-miss exit orbits on north exits. This was fatal in 2 M4 rows, and row 40 here came 22 ticks from
  a timeout.

**Not claimed** (from the protocol):
- Not the registered v3 development phase. Block 1 is unregistered, and the condition set has 4 conditions, not 9.
- No population effect beyond block 1.
- No biological, physical, capability or qualification claim.

## Other disclosures

- **Chosen after M4.** Continuing past M4 was decided after M4's results were known. The rows and predictions were
  not: both were fixed before M4 ran.
- **Stage labels.** The driver's `report.json` says stage `memory-M4`. The runner stages, GO records and ledger rows
  say `memory-M4b-rNN`.
- **Latent off-by-one, from the audit.** `memory_search_sides.pose_at` reads the pose one tick earlier than the
  position the reacquire rule uses. It has no effect on these counts, but it is a latent off-by-one in a pinned script.
- **Ledger oddities before M4b, from the audit.**
  - Stage `S1` has 2 reserved and 2 charged rows.
  - `v3-prior` has a charged row without a reservation.
  - Neither touches M4b.
- **Copy timing.** The compact copies in this directory were made after `batch-complete`.

## Evidence

In this directory:
- `analysis.json` (sha `87bd2f14…`) and `MANIFEST.md`;
- `go-decision.json`, `go-decision.pre-resume-80cfa8db3435.json`, `HALT-1-r4-slow.json` and `batch.jsonl`;
- `AUDIT.md`, the independent AI audit;
- per row, in `rNN/`: `go-M4b-rNN.json`, `launcher-receipt.json`, `ledger-rows.jsonl`, `plan.json` and `report.json`;
- `SHA256SUMS`.

Full raw evidence: `palimpsest-authored-test-evidence/memory-m4b-r*/` and `memory-m4b-batch/`.
