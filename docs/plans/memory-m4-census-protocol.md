# memory-M4: seeded sample of 24 rows of unregistered development block 1, under the unchanged memory-M2 runtime

Status: pre-registration drafted 2026-12-02, before any M4 run. It needs an independent AI review (a delta against
memory-M3), then one recorded GO decision (Claude under the owner's delegation of 2026-12-01), with per-row GO
records generated from computed hashes.

## Why a census, and why block 1

memory-M2 and memory-M3 showed on four families (rows 4, 9, 42 and 17 of development block 0) that, with the
field-of-view hand-off fixed, own memory avoids a real closure and the right history matters. Within a completed
row, the change-kind sign is close to mechanical: the first commitment is fixed by the acquisition facts plus the
selector. What remains uncertain is:

- whether the unchanged reacquire rule completes;
- what the hand-off costs, and how often a search goes the long way;
- whether the zero-CPU probe predicts the native commitments across geometries.

A census measures all three without a sampling argument.

**Block 0 is reserved.** The registered v3 design fixes development block 0 for its single development phase
(`docs/plans/memory-family-analysis-v3.md`: "Development block zero is fixed"). Held-out uses a separate seed
partition and a block drawn once at random.

**Block 1 is unclaimed.** A grep of `scripts/`, `src/`, `tests/` and `docs/plans/` finds no reference to development
block 1; the only hit near it is a test fixture that uses block 7. M4 therefore runs block 1 and leaves block 0 alone.

**Disclosure.** M1–M3 already ran 4 of the 48 registered block-0 families natively (rows 4, 9, 17 and 42), under a
non-registered runtime and a 4-condition set. The frozen v3 analysis is unaffected. Whether a registered phase
excludes those rows is the owner's call.

## Sample size (disk-limited; fixed before any run)

- The full census does not fit on disk:
  - each row's raw evidence is about 1.2 GiB (measured on memory-M3 row 9);
  - the evidence disk has about 44 GiB free;
  - the driver refuses to start a stage below 10 GiB free.
- Existing evidence is never deleted or compressed to make room.
- **M4 therefore runs the first 24 rows of the pre-registered shuffled order** (about 29 GiB):
  0, 1, 3, 6, 7, 10, 12, 13, 15, 18, 20, 21, 22, 24, 25, 26, 30, 31, 32, 33, 36, 39, 45 and 46. That is 13 "avoid"
  and 11 "same" rows; 11 paired_cue and 13 local_cue.
- The order was fixed by seed before any run, so the sample is outcome-blind.
- The other 24 rows are not run. They stay available for a later stage if disk is freed.
- Every measure below uses the 24 sampled rows as its denominator.

## What is unchanged

- **Runtime:** `v2-reacquire-v1`, unchanged since memory-M2.
- **Histories, caps, scoring, owners:** memory-M0 histories, the M1 caps and scoring, and 15 owners per row.
- **Driver:** `scripts/memory_m4_family.py`, a declared-edit copy of the memory-M3 driver.
  `tests/test_memory_m4.py` pins the exact diff. The only edits are:
  - `BLOCK = 1` and `ROWS = 0..47`;
  - the stage and schema names;
  - the plan path;
  - the block-1 row screen, with a check of its block field;
  - the input files.

## Zero-CPU passes (committed and pinned before any run)

- **Row screen** (`docs/reports/memory-m4/row-screen-block1.json`): geometry and arrival analysis. All 48 block-1
  rows pass.
- **Commitment probe** (`docs/reports/memory-m4/commitment-probe-block1.json`, sha `1f9e3007…`):
  - 24 "avoid" rows and 24 "same" rows, 12 of each per regime, with no "other" rows;
  - own equals sham in every row;
  - no-event commitments are identical across conditions in every row.
- **Predictions:** each row's change-kind prediction comes from the probe, by the rule in
  `scripts/analyze_memory_m3.py`. That gives 72 signed predictions and 24 determinism checks over the whole block. Over the 24-row sample there are **37 signed predictions and 11 determinism checks** ("= 0"), listed per row
  in the plan JSON.
  - If the probe had classed a row "other" or the screen had failed it, the row would have run with unspecified
    predictions and descriptive readings. Neither happened.

## Readings and measures (`scripts/analyze_memory_m4.py`, written and tested before the run)

**Per row:** the memory-M3 per-row logic applies, with the M4 binding:
- row, code protocol (`e0e73aa5…`), stage `memory-M4` and block 1;
- the pinned block-1 probe.

The readings are:

| Reading | Meaning |
| --- | --- |
| not run | no report for the row; it stays in every denominator |
| incomplete: stopped/unattempted | the stage stopped, or an owner was never run |
| probe/native mismatch | the run's first route choice differs from the probe's |
| controls-failed | a within-row control failed |
| incomplete: descriptive only | a run ended without reaching the goal |
| complete | all controls pass and every condition reached the goal |

**Primary measures** (the row is the unit: one closure trajectory per row):

1. Count of rows at each reading.
2. Completion: rows reading complete out of 24, with an exact Clopper–Pearson 95% interval.
3. Probe/native first-commitment agreement over all kind × condition cells of the rows that report.
4. Signed change-kind predictions: specified, checked and met. Also the number of rows with all their signed
   predictions met, out of the rows checked. The 24 determinism checks are reported separately.

**Secondary measures:**

- Reacquire episodes and search ticks.
- The long-way rate, from `scripts/memory_search_sides.py`. This is pure and evaluator-only: it uses the recorded
  pose plus case geometry. On M3 row 9 it reproduces the audit: 4 distinct episodes, 2 of them the long way.
- null and no-event contrasts, descriptive only, because the hand-off confounds the null kind.

## Launch order, stop rules, budget

- **Order:** `random.Random(20261203).shuffle(list(range(48)))`, fixed before any run (`census_order()`):
  32, 39, 15, 3, 30, 45, 6, 36, …
- **Stages:** one runner stage per row, `memory-M4-rNN`. Each has its own GO record naming the row, a single attempt
  and its own receipt.
- **Launcher:** `scripts/run_memory_m4_batch.py`, run detached. A file lock means only one launcher runs at a time.
  Before each row it:
  - verifies that the tree is clean at the GO head, and every manifest pin;
  - verifies that the previous row's receipt is complete and drained, with rc 0, no survivors and one charged ledger
    row;
  - checks the row's GO with the runner's own `load_go`, and confirms it names memory, k = 1, the code protocol and
    the row, all before making any row directory;
  - checks that free disk is at least 11.5 GiB (the driver's 10 GiB floor plus one row);
  - writes the row's GO from computed hashes;
  - runs the row once.
- **Stop rules:**
  - A row's natural outcome (any reading) never stops the batch.
  - Each of these halts the batch for review and writes `HALT`:
    - a kill or a timeout;
    - a receipt that is not complete;
    - a driver infrastructure stop, which returns rc 1;
    - a launcher refusal or an unexpected launcher exception;
    - low disk.
  - After the review, the remaining unlaunched rows may resume. The halted row is listed in the decision's
    `reviewed_halted_rows`, is never retried, and reads "incomplete" or "launched, no report".
  - No local test suites run on this machine during the batch (the storage writer lock is per user).
- **Budget:**
  - Expected: about 570 CPU-s per row, about 13.7k CPU-s for 24 rows.
  - Worst case: 1,800 CPU-s per row. The runner's lane reservation check is the backstop. A row it refuses reads
    "not run".
  - Memory lane before M4: 2,956.627 of 43,200. Aggregate: ledger-charged stages total 6,206.7 CPU-s (about 1.7 CPU-h), rising to about 5.5. Including the earlier report-based audit and final charges, the total is about 3.0, rising to about 6.8 of 24.
- **Time box:** all runs by 2026-12-08, report by 2026-12-11.

## Audit

One scripted independent read-only audit over all rows covers the raw-record checks of the M2 and M3 audits:
- identity, receipts and ledger;
- probe/native agreement and controls, from raw arrays;
- every search.

## Disclosures fixed before the run

- `row-screen-block1.json` carries the driver's hardcoded `preference` and `chosen_row_disclosure` text. Both describe
  block-0 row 4. They are inherited text, are not about block 1, and play no part in admission, which checks only
  `block`, `split` and `passing_rows`.
- The driver admits all 48 block-1 rows. Only the launcher and the analysis limit the run to the 24-row sample.
- User lingering is off (`loginctl`). If the owner logs out during the batch, the running row's unit dies. Its
  receipt is then not complete, and the batch halts (resumable). The batch assumes the owner stays logged in.

## Not claimed

- Not the registered v3 development phase. Block 1 is unregistered and the condition set has 4 conditions, not 9.
- No population effect beyond this block.
- No biological, physical, capability or qualification claim.
