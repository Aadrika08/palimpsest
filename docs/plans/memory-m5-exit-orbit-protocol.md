# memory-M5: an exit-orbit escape for the reacquire rule, tested natively on the four block-1 rows it changes

Status: pre-registration, drafted on 2026-12-03, before any M5 run. Before it runs, it needs:
- an independent AI review;
- CI green on the exact head;
- one recorded GO by Claude under the owner's delegation of 2026-12-01, with per-row GO records generated from
  computed hashes.

The owner approved this stage in principle on 2026-12-03, replying "i go with your recommendation" to Claude's
recommendation of "one more small research stage … the north-exit orbit". The recommendation and the reply are
recorded in `docs/plans/research-run-2026-12.md`. The GO decision itself is still Claude's to make.

## The problem (from memory-M4 and memory-M4b)

- **The failures.** Two of the 48 block-1 rows (M4 rows 12 and 22) read incomplete. Each failing owner ended in a
  `waypoint_timeout` while circling its north exit at 0.35–0.39 m, never entering the 0.35 m arrival disk. M4 row 20
  orbited twice and then escaped. M4b row 40 orbited twice and arrived after 278 of its 300 allowed ticks.
- **Diagnosis.** This is exploratory, from the M4/M4b raw records; the script is not pinned.
  - A sustained hard reacquire turn traces a circle of radius about 0.37 m (median, right turns). That is just
    outside the 0.35 m arrival disk.
  - The packet's field of view is ±90°. A target passed at about 0.37 m leaves view abeam (−84° to −90° in the
    recorded losses).
  - The memory-M2 rule then turns hard toward the lost side, which puts the fly on that circle around the exit.
  - Pursuit and reacquire then alternate in a limit cycle until the deadline.
- **North only.** Every recorded orbit is on a north exit, with the target lost on the right. The rule below is
  symmetric and never reads pose, geometry or side of the arena.

## The rule: `v2-reacquire-escape-v1` (`src/palimpsest/memory_decision_escape.py`)

- **What it is.** A declared-edit copy of the reacquire core: one hunk, with the memory-M2 runtime file untouched and
  its sha pinned.
- **What the rule may read.** Only three things:
  - the controller's own previous decisions (`state['last_decisions']`);
  - its own leg clock (`supervisor.waypoint_started_tick`);
  - the current packet.
- **Trigger, tested at a tick t when the current target is not visible.** All three of these must hold:
  - the previous tick's decision was `memory_bridge` to the same target;
  - that bridge's bearing satisfied |bearing| ≥ 70°, meaning the target was lost abeam;
  - t − `waypoint_started_tick` ≥ 125, meaning the leg is already long.
- **Action.** Command straight ahead, bearing (1, 0), for 15 ticks, recording each tick as a `memory_escape` audit
  entry. Then turn hard on the side the target was lost, recorded as `memory_reacquire`. From then on the memory-M2
  side rule continues. A visible target always resumes the bridge.
- **Why straight for 15 ticks.**
  - 15 ticks at the recorded 0.0252 m per tick is about 0.38 m, roughly one turn radius.
  - That moves the next turn circle's centre onto the target, so the circle passes through the arrival disk.
  - The circle comes within |r − d| of the target, so any d between about 0.02 and 0.72 m would in principle clear
    the disk. This is a model, not a guarantee: heading lag and the pursuit dynamics are not modelled.
- **How the constants were chosen (disclosed).** All three were chosen after seeing the M4/M4b data.
  - 70° separates the abeam losses (all at |84°–90°|) from ordinary ones.
  - 125 is the midpoint of the gap in leg age at lost-abeam onsets, between at most 114 ticks for every onset that
    did not continue an orbit and at least 136 for every one that did.
  - 15 is the turn radius divided by speed.
  - This is a **within-sample fix test**: it asks whether the escape repairs the observed failures without changing
    anything else. It does not ask whether the rule generalises.

## The exact screen, and why only four rows run

- **The screen.** `scripts/screen_memory_m5.py` replays every recorded M4 and M4b owner of block 1: 48 rows, 720
  owners. It uses the runtime's own constants, does no native work, and writes
  `docs/reports/memory-m5/escape-screen.json`.
  - **Validity.** The recorded commands are exactly the memory-M2 rule applied to the recorded packets: 249,829 bridge
    ticks and 5,770 reacquire ticks, with no mismatch. If they were not, the screen would be unavailable.
  - **Divergence.** The trigger is met in **18 owners, all in rows 12, 20, 22 and 40**. It names each owner and the
    tick at which it should first diverge.
- **Why the other rows don't need to run.** The escape runtime emits exactly the memory-M2 command until its trigger
  first fires. Given deterministic native replay, the other 44 rows, and the 42 non-diverging owners within the four
  rows, are therefore unchanged.
  - That premise is not assumed: I tests it on those 42 owners. No row has yet been run natively twice under the same
    runtime.
- **Native set.** The native set is fixed as every row with a diverging owner: rows **12, 20, 22 and 40**, launched
  in that order.

## Pre-registered measures (`scripts/analyze_memory_m5.py`, written and tested before any run)

- **S, screen agreement.** In each row, the owners that record any `memory_escape` are exactly the screen's
  diverging owners. Each one's first `memory_escape` tick equals the predicted tick.
- **I, identity.** Every non-diverging owner has the same `trace_digest`, continuation ticks, capped ticks, goal and
  acquisition ticks as its M4/M4b run.
- **C, completion.** Rows 12 and 22 read complete, and rows 20 and 40 still read complete.
- **P, predictions.** All six signed (< 0) predictions in the four rows are checked and met. These are the
  memory-M4 per-row change-kind predictions, unchanged:
  - row 12: own − no-U < 0 and own − swapped < 0;
  - row 20: own − swapped < 0;
  - row 22: own − no-U < 0 and own − swapped < 0;
  - row 40: own − swapped < 0.
  - The "= 0" determinism checks (own − no-U in rows 20 and 40) are reported separately, and I covers them.
- **Verdict.** S and I are the premise: the screen, and deterministic replay.
  - **Inconclusive** if either fails, or if any row has no report, an infrastructure stop, a status other than
    complete, or unattempted owners. A row never launched reads
    "not run", and a launched row without a report reads "launched, no report".
  - **Supported** if the premise holds and C and P both hold.
  - **Not supported** if the premise holds but C or P fails. The RESULT says which part failed.
- **Effective sample (disclosed).**
  - The 18 diverging owners are about 7 distinct trajectories. The failing owners that C depends on are 3:
    - row 12 null/own and null/sham;
    - row 22's null and no-event owners, which share one exit approach.
  - The only signed prediction the escape can change is row 12's change kind: own changes, so own − no-U and
    own − swapped must stay < 0.
  - In rows 20 and 22, I decides P. Row 40's prediction cannot realistically flip: own does not diverge, so swapped would have
    to lose more than 480 ticks, and the orbit accounts for about 204 of them.
- **Descriptive.** For each diverging owner, the RESULT reports its goal, continuation ticks and escape starts next to
  its M4/M4b run, plus the four rows' contrasts next to M4/M4b.
- **Test.** The analysis was run with the M4/M4b runs standing in for M5, where no escape occurs. It reads S false,
  I true, C false, P false and the verdict inconclusive, as it should.

## Launcher, host and budget

- **Launcher.** `scripts/run_memory_m5_batch.py`, a declared-edit copy of the M4b launcher with the diff pinned by a
  test.
  - Rows (12, 20, 22, 40); stages `memory-M5-rNN`; evidence `memory-m5-rNN`; batch directory `memory-m5-batch`.
  - The memory-M4b host stop rules are kept: HALT before a row unless on AC, and after a row if the charged CPU per
    recorded tick exceeds 60 ms. The M4b resume rules apply unchanged.
- **Driver.** `scripts/memory_m5_family.py`, a declared-edit copy of the M4 driver with the diff pinned by a test.
  - Its runtime is `v2-reacquire-escape-v1`, with the M4 code protocol as its baseline.
  - Its packet replay audit uses the escape runtime.
  - Its owner reports carry `escape` summaries.
- **Shared code.** `src/palimpsest/engine.py` gains `v2-reacquire-escape-v1` in its runtime allow-list, with a
  two-line dispatch. M2's engine-hunk test is updated to pin exactly these lines. As for memory-M2, the change is
  covered by the AI review and the delegated GO.
- **Budget.** The memory lane stands at 37,207.001 of 43,200.
  - In the fast regime a row costs about 540–720 CPU-s, so about 2.4–2.9k for the four.
  - The runner reserves 1,800 per row and admits a row only if the charged total plus 1,800 is at most 43,200. All
    four rows are admitted at fast-regime costs.
  - Admission: rows 12, 20 and 22 together must charge at most 4,193 CPU-s for row 40 to be admitted. Both the fast
    and the slow regimes fit that.
  - Aggregate: the ledger stands at 11.24 CPU-h. With about 1.29 CPU-h of report-based audit and final charges, the
    total is about 12.5 of 24 CPU-h, rising to about 13.3.
- **Time box.** Run by 2026-12-07. The paper is not touched.

## Audit

One scripted, independent, read-only audit, covering:
- identity, receipts and ledger;
- reproduction of the analysis;
- re-derivation from raw records of S, I, C and P;
- the escape episodes of each diverging owner: where the fly went and how close it came to the exit;
- host speed per row.

## Not claimed

- **No generalisation.** The constants were chosen on these data, so this is not evidence that the rule generalises
  beyond block 1.
- **Not the registered v3 phase.** It is not the registered v3 development phase, and makes no population, biological,
  physical, capability or qualification claim.
- **Not a paper result.** It does not enter the workshop paper (owner decision of 2026-12-03).
