# Memory stage memory-M3: result (replication on rows 9, 42, 17: all specified change-kind predictions met)

memory-M3 ran three per-row stages once each on 2026-12-02, all from tree `cc3682c`.

- **Stages:** `memory-M3-r9`, `memory-M3-r42` and `memory-M3-r17`. Claude granted each GO under the owner's delegation
  of 2026-12-01. Each GO record names its row.
- **Reviews:** the pre-GO review was APPROVE WITH CHANGES and the delta review APPROVE, with all fixes applied. These
  are AI reviews, not human acceptance.
- **Runtime:** the memory-M2 runtime (`v2-reacquire-v1`), unchanged.
- **Rows:** drawn by a committed seeded stratified rule from a zero-CPU symbolic commitment probe of all 48 rows.
  Predictions were fixed before any run.
- **Label:** feasibility. Not the registered v3 development phase.

**Charges** (`r*/ledger-rows.jsonl`):

| Row | CPU-s |
| --- | ---: |
| 9 | 571.059 |
| 42 | 551.334 |
| 17 | 546.639 |

The memory lane now stands at **2,956.627** of 43,200. All three receipts are complete and drained, rc 0, with no
survivors, no stage stop and no unattempted owner.

**Reading.** `analysis.json` comes from the pre-registered `scripts/analyze_memory_m3.py`, with the probe pinned
(`01dd4ff4…`). An independent read-only audit reproduced it byte for byte (sha `12902819…`), re-derived every item
from the raw records, and found PASS on all items, with no discrepancies.

## Per-row readings (change kind; capped ticks; every condition in every kind reached the goal)

| Row | Regime | Probe pattern | own − no-U (predicted) | own − swapped (predicted) | Reading |
| --- | --- | --- | ---: | ---: | --- |
| 9 | paired_cue | avoid | **−170** (< 0) ✓ | **−170** (< 0) ✓ | complete |
| 42 | local_cue (mirrored) | avoid | **−301** (< 0) ✓ | **−301** (< 0) ✓ | complete |
| 17 | paired_cue | same | **0** (= 0, determinism check) ✓ | **−317** (< 0) ✓ | complete |

**Tally.** Substantive signed predictions: **5 specified, 5 checked, 5 met.** The determinism check (row 17
own − no-U = 0) was met. Own and no-U are trace-identical in row 17 in both change and null.

**Checks that hold in every row** (from the raw arrays, per the audit):
- each of the 12 kind × condition first route commitments matches the probe;
- G-sham holds: own and sham are bit-identical except for wall-clock latency fields;
- no-event identity holds across all four conditions;
- no-event contrasts are 0.

**Descriptive kinds (no prediction registered):**

| Row | null: own − no-U / own − swapped | no-event |
| --- | --- | --- |
| 9 | +115 / +115 | 0 |
| 42 | −4 / −4 | 0 |
| 17 | 0 / −3 | 0 |

## Mechanism (from the audit)

Contrasts are split into the detour, the route leg and the exit-to-goal leg.

- **Row 42: the clean replication.**
  - no-U and swapped commit to the closure route, find it blocked, retreat and replan (306 ticks).
  - Own avoids the closure. −301 = −306 + 6 + (−1).
  - No searches in any owner.
- **Row 17: specificity.**
  - Own and no-U take the same open route and are trace-identical.
  - Only swapped's misattributed history commits to the closure (324-tick detour). −317 = −324 + 5 + 2.
  - No searches in any owner.
  - Having *the right* history matters here: the wrong history is worse than none.
- **Row 9: a replication with a hand-off cost.**
  - Own avoids the 280-tick blocked detour, but gives about 110 ticks back on the same open route:
    −170 = −280 + 57 + 53.
  - That cost has two parts. One is a goal search at the route exit that turned the long way: the goal was
    behind-left at +128° and the rule continued right through −145°, 42 ticks. The other is an overshoot loop.
  - The same hand-off produces the null +115: 73 search ticks plus about 42 ticks of entry-pose loop. Route-a
    executed by no-U is about as long as route-z (208 vs 204 ticks).
  - Row 9's null sign is therefore set by the hand-off, not by memory.

## What this does and does not show

**It shows.** Across four v3 development families (row 4 in memory-M2, plus rows 9, 42 and 17), the family design
measures what it was built to measure once the field-of-view hand-off is fixed:
- **A closure benefit.** Own memory avoids a real closure that no memory or the wrong memory walks into: −315
  (row 4), −170 (row 9) and −301 (row 42).
- **Specificity.** In row 17 own memory equals no memory, while the wrong memory pays the detour: −317.
- **A probe that predicts.** The zero-CPU symbolic probe predicted every native first commitment in all four rows.

**Independence caveat.** The 5/5 tally is not five independent results. no-U and swapped are trace-identical in
rows 9 and 42. The independent closure-avoidance trajectories are three: row 9, row 42, and row 17's swapped run.
Each row is one family, n = 1 per cell. There is no pooled test and no population claim.

**The hand-off fix is imperfect.**
- The "continue the last side" rule went the long way in 2 of the 4 search episodes in row 9. Both were the
  exit-to-goal hand-off.
- It cost up to about 110 ticks per episode, and it sets row 9's null sign.
- This matches the memory-M2 disclosure that the rule picks the shorter side about 53% of the time.
- A better non-privileged rule, or a geometry fix, is v-next work before any registered v3 phase.

**Not claimed:** the registered v3 phases, a capability or qualification, or anything biological or physical.

## Disclosures

- `protocol_sha256` means the protocol JSON (`d2e40a48…`) in the GO records and ledger, but the code protocol
  (`3e9832cf…`) in `report.json`. The audit checked both.
- `memory_decision_world.py` (`d518e0cd…`) is recorded in every owner's environment event and matches `cc3682c`. It
  is not among the MANIFEST pins.
- Route letters and subjects cross. In row 9, route-a passes subject-z. "Closure" always means
  `closure_subject_id`, never a route letter.
- `reacquire.sides = -1` means a right turn. `analysis.json` does not flag long-way searches; the audit found them.
- `report.json` family means net opposing kinds (row 9 −18.33, row 42 −101.67, row 17 0 / −106.67). The
  pre-registered readings use the change kind only.

## Evidence

- In this directory:
  - `analysis.json`
  - `commitment-probe.json`
  - `MANIFEST.md`
  - per row in `r9/`, `r42/` and `r17/`: `go-M3-rNN.json`, `launcher-receipt.json`, `ledger-rows.jsonl`,
    `plan.json` and `report.json`
  - `SHA256SUMS`
- Full raw evidence: `palimpsest-authored-test-evidence/memory-m3-r{9,42,17}/`.
