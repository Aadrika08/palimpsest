# memory-M4b: the remaining 24 rows of development block 1, completing its census, under the unchanged memory-M2 runtime

Status: pre-registration drafted 2026-12-02, before any M4b run. It needs:
- an independent AI review (a delta against memory-M4);
- CI green on the exact head;
- then one recorded GO decision, by Claude under the owner's delegation of 2026-12-01, with per-row GO records
  generated from computed hashes.

## Why, and what this replaces

**memory-M4** ran the first 24 rows of the seeded block-1 order, and its result is merged. It stopped at 24 rows
because of an estimate of about 1.2 GiB per row. That figure is the right apparent size, but btrfs zstd compression
cut the real disk use to about 0.3 GiB per row.

**The NO-GO.** The state file (PR #206) recorded a NO-GO for the remaining rows on two grounds:
- the host was on the `power-saver` profile, after a battery episode during M4;
- lane headroom did not cover the slow regime.

**What changed.** On 2026-12-02 the owner replied to Claude's offer to run these rows with "switched to performance".
- The host is on AC (`ACAD/online` = 1), and the profile is `performance`.
- In the fast regime, 24 rows are expected to cost about 14k CPU-s, against 20,330 left in the memory lane.

This protocol replaces that NO-GO. The GO remains Claude's, under the delegation, and the owner's message is not a
request for this stage.

**Disclosure: chosen after seeing M4.** Continuing was decided after M4's favourable results were known. Two things
were fixed before M4 ran:
- the rows: `census_order()[24:48]`, from the seed 20261203;
- every per-row prediction: the pinned block-1 probe (`1f9e3007…`) and the predictions block of the M4 protocol JSON
  for all 48 rows.

Nothing about the rows or the predictions is chosen now. M4's 24-row reading stays exactly as registered. Block 1 has
48 rows, so M4 plus M4b is the whole block, and no further extension of it exists.

## Rows and predictions (fixed before memory-M4 ran)

- **Order:** 4, 16, 14, 29, 38, 43, 37, 42, 35, 9, 28, 27, 40, 41, 47, 23, 34, 5, 44, 17, 19, 11, 2, 8.
- **Composition:** 11 "avoid" rows and 13 "same" rows.
  - local_cue: 8 same, 3 avoid.
  - paired_cue: 5 same, 8 avoid.
- **Predictions:** 35 signed change-kind predictions and 13 determinism checks, listed per row in the plan JSON
  (copied from the M4 protocol JSON).
- **At-risk geometry:** none of these rows has the exit-orbit geometry behind M4's two incomplete rows. That geometry
  is a subject leg with detour (0.6, 1.2) and exit (1.2, 1.0); in block 1 only rows 12, 20 and 22 have it, and M4
  already ran all three. So a `waypoint_timeout` exit orbit in M4b would be a new geometry. It would be reported as
  such and not attributed to the known one.

## What is unchanged

- **Runtime:** `v2-reacquire-v1`.
- **Histories, caps, scoring and owners:** 15 owners per row.
- **Probe and row screen:** unchanged.
- **Driver:** `scripts/memory_m4_family.py`, unchanged, with code protocol `e0e73aa5…`.
  - It already admits all 48 block-1 rows.
  - Its `report.json` therefore says stage `memory-M4`, while the runner stages, GO records and ledger rows say
    `memory-M4b-rNN`. Both are disclosed, as M4 disclosed its two protocol hashes.

## Launcher (`scripts/run_memory_m4b_batch.py`, a declared-edit copy of the M4 launcher; the diff is pinned by a test)

**Row identity.**
- `ROWS = census_order()[24:48]`. A row from the first 24 is refused.
- Stage `memory-M4b-rNN`, evidence directory `memory-m4b-rNN`, batch directory `memory-m4b-batch`. This leaves M4's
  raw batch log untouched.
- The decision must name stage `memory-M4b`.

**Host stop rules (new):**
- **Before each row:** `HALT` unless `/sys/class/power_supply/ACAD/online` reads 1.
- **After each row:** `HALT` if the charged CPU per recorded tick exceeds **60 ms**. The figure is charged CPU-s
  divided by the sum of `total_ticks` over all of the row's owners, × 1000.
  - In M4 this was 39.6–45.3 ms for the 12 rows run on AC and 71.7–84.5 ms for the 12 rows in the slow regime. A test
    pins this.
  - The halt follows a completed row. That row keeps its reading, and on resume it is skipped because its receipt is
    good.

**Everything else is as in M4:**
- a clean tree at the decision head, and every manifest pin;
- receipt and ledger checks, including exactly one charged row;
- `load_go` validation before any directory is made;
- a disk floor of 11.5 GiB;
- a file lock, `HALT` on any refusal or exception, and resume only past reviewed halted rows.

**A natural row outcome never stops the batch.**

## Readings and measures (`scripts/analyze_memory_m4b.py`, written and tested before the run)

**Primary.** The memory-M4 measures (`analyze_memory_m4.analyze`, unchanged) on the 24 M4b rows:
- reading counts;
- completion out of 24, with an exact Clopper–Pearson 95% interval;
- probe/native first-commitment agreement over all cells;
- signed predictions specified, checked and met;
- rows with all checked signed predictions met;
- determinism checks;
- search episodes and long-way counts.

**Secondary, reported whatever it shows.** The same measures on the full 48-row census of block 1, combining the M4
and M4b rows.

**The row is the independent unit**, as in M4:
- within an avoid row, no-U and swapped are expected to be trace-identical;
- within a same row, own and no-U are.

The audit also reports physically distinct search counts, by trace deduplication, next to the registered count.

## Budget and time

- Memory lane before M4b: 22,870.013 of 43,200.
- Expected cost: about 580 CPU-s per row in the fast regime, about 14k CPU-s in total, or about 6 h of wall time.
- Worst case: 1,800 CPU-s reserved per row. The runner's lane check is the backstop, and a row it refuses reads
  "not run". The per-tick stop rule halts the batch first if the slow regime returns.
- Aggregate: about 8.55 of 24 CPU-h now, rising to about 12.5.
- Disk: 36 GiB free; about 0.3 GiB real per row, against the 11.5 GiB floor.
- Time box: all runs by 2026-12-08.

## Audit

One scripted, independent, read-only audit over the 24 rows, with the M4 audit's items:
- identity, receipts and ledger;
- reproduction of the analysis;
- re-derivation from raw records of commitments, controls and contrasts;
- searches, with physically distinct counts;
- host speed, per row;
- the mechanism of any incomplete row.

## Not claimed

- Not the registered v3 development phase. Block 1 is unregistered, and the condition set has 4 conditions, not 9.
- No population effect beyond block 1.
- No biological, physical, capability or qualification claim.
