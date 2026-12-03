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

**The NO-GO.** The state file (PR #206) recorded a NO-GO for the remaining rows on three grounds:
1. **Lane headroom.** 20,330 CPU-s are left, but the slow regime would cost about 26k.
2. **Host.** The machine was on the `power-saver` profile after M4's battery episode, and per-tick CPU had not been
   confirmed back near normal.
3. **Value.** 22 complete rows already answer M4's questions, and more rows would narrow the interval but would not
   change a reading.

Its revisit condition was: "after the owner restores a normal power profile, and if the owner wants it".

**How each ground is met:**
- **Owner condition.** Claude's status messages offered to run the remaining 24 block-1 rows if the owner switched the
  power profile back from `power-saver` and said so. The owner replied "switched to performance". That reply to an
  explicit offer meets "if the owner wants it". The GO remains Claude's, under the delegation.
- **Host.** The profile is now `performance`, the CPU runs at full clock, and `ACAD/online` read 1 at drafting. This
  is a snapshot, not a confirmation: during the review, `ACAD/online` read 0 once and then 1 again.
  - Per-tick CPU cannot be confirmed without running a row, so the pre-stage confirmation that M4's RESULT asked for
    is **replaced** by a per-row check after each row.
  - The first row (row 4) is therefore in effect the host probe. If the slow regime is still present, row 4 runs
    exposed to the per-condition deadline fragility that M4's audit recorded, and the batch then halts.
- **Lane.** In the fast regime, 24 rows are expected to cost about 14k CPU-s, inside the 20,330 left. If the slow
  regime returns, the per-tick rule halts the batch before the lane runs out.
- **Value.** Completing block 1 changes what the result is.
  - It turns a 24-row sample into the whole block: a census, with up to 46 independent closure trajectories instead
    of 22.
  - It tests the probe and the reacquire rule on 24 geometries not yet run. Five of them neighbour the at-risk exit
    geometry (below).
  - No other memory stage competes for the lane in this run.

This protocol supersedes that NO-GO.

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
  already ran all three.
- **Near-geometry rows:** five M4b rows have a leg close to it, named here before any run.
  - rows 8 and 29: detour (0.6, 1.2), exit (1.1, 1.0);
  - row 9: detour (0.6, 1.2), exit (1.3, 1.0);
  - row 11: detour (0.6, 1.25), exit (1.2, 1.0);
  - row 14: detour (0.7, 1.2), exit (1.2, 1.0).
- A `waypoint_timeout` exit orbit in any other M4b row would be a new geometry, and would be reported as such.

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
  - In M4 this was 39.6–45.3 ms for the 12 rows run in the fast regime (before 14:03) and 71.7–84.5 ms for the 12
    rows in the slow regime. A test pins this.
  - The slow regime was not only on battery. 20 of M4's 24 rows ran on AC, and 8 of the slow rows ran on AC after the
    recharge. The AC check alone would not have caught them, so the per-tick rule is the real guard.
  - Units. The M4 audit's ~100 ms and ~200 ms per tick are CPU per *simulated* tick, about 4.7k–6.8k per row. This
    rule divides by *all owner ticks*, `total_ticks`, which come to 13k–15k per row. The two are the same regimes on
    different denominators.
  - The halt follows a completed row. That row keeps its reading, and on resume it is skipped because its receipt is
    good.

**Resume after a host HALT (fixed now):**
- **"host not on AC power"** is raised before a row, so no CPU has been spent. Resume is allowed once `ACAD/online`
  reads 1 again, and the decision's note records it.
- **"slow host regime"** is raised after a completed row, and that row keeps its reading.
  - One resume is allowed, and only if the cause is identified from the journal or upower history and removed (for
    example battery, suspend or power profile), with the evidence recorded in the decision's note.
  - A second "slow host regime" halt ends the stage. The unlaunched rows then read "not run".
- Any other HALT follows the M4 rules: review, and resume only past rows listed in `reviewed_halted_rows`.

**Everything else is as in M4:**
- a clean tree at the decision head, and every pin of the **M4b** manifest (`docs/reports/memory-m4b/MANIFEST.md`);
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

**The census interval.** For the secondary 48-row reading, the Clopper–Pearson interval is reported as registered.
The RESULT notes that a census of the whole block describes a finite population, not a sample from one.

**The row is the independent unit**, as in M4:
- within an avoid row, no-U and swapped are expected to be trace-identical;
- within a same row, own and no-U are.

The audit also reports physically distinct search counts, by trace deduplication, next to the registered count.

## Budget and time

- Memory lane before M4b: 22,870.013 of 43,200.
- Expected cost: about 580 CPU-s per row in the fast regime, about 14k CPU-s in total, or about 6 h of wall time.
- Worst case: 1,800 CPU-s reserved per row. The runner admits a row only if the lane's charged total plus 1,800 is
  at most 43,200.
  - At the fast-regime cost, all 24 rows are admitted.
  - At the slow-regime cost, the lane would refuse at about row 18. The per-tick stop rule halts the batch long before
    that.
  - A refused row has had its directory created, so it reads "launched, no report", and the batch halts with "row
    stage not complete". The rows never launched read "not run".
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
