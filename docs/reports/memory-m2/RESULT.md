# Memory stage memory-M2: result (reading R-b: with the hand-off fixed, the family measures a memory contrast)

memory-M2 ran once on 2026-12-02. Claude granted the GO under the owner's delegation of 2026-12-01 (`go-M2.json`:
protocol json `2f180833…`, manifest `e78e0e19…`, code protocol `da20791d…`, tree `522eb5b`). The pre-GO review and the
delta review were independent AI reviews, recorded as AI review, not human acceptance.

- **Scope.** The memory-M1 family (development row 4, kinds change/null/no-event, 15 owners), rerun under runtime
  `v2-reacquire-v1`.
  - When the current target landmark is not visible, the runtime emits a hard turn on the side of the last emitted
    bearing, instead of raising `CueUnavailable`.
  - Labelled **feasibility**: not the registered v3 development phase. One family, n = 1 per cell, with no
    inferential test.
- **Receipt.** `complete` and drained, rc 0, no survivors.
- **Charge.** **566.072 CPU-s** (`ledger-rows.jsonl`). The memory lane now stands at **1,287.594** of 43,200.
- **Reading.** The pre-registered analysis (`scripts/analyze_memory_m2.py`, written before the run) produced
  `analysis.json`. An independent read-only audit reproduced it byte for byte, re-derived everything from the raw
  records, and found PASS on every item.

## Control and gate

- **C1 passed.** All 11 owners that never reached the edited branch have zero `memory_reacquire` decisions:
  - the 3 acquisitions;
  - no-U and swapped in every kind;
  - own and sham in no-event.

  Their report fields equal memory-M1's. The audit also found every recorded array bit-identical to M1: pose,
  action, controller output, sensors, encoded input, camera hashes. The only differences it found carry no
  behaviour: 76–80 run-to-run non-state bytes in the acquisition snapshot's native data, the same kind of
  difference seen between M1's own acquisitions, plus the hashes and event prefix that include them or the new
  module.
- **G-sham passed.** Own and sham are identical in all three kinds.

## Contrasts (capped ticks; all twelve conditions reached the goal)

| Kind | own | no-U | swapped | own − no-U | own − swapped |
| --- | ---: | ---: | ---: | ---: | ---: |
| change | 219 | 534 | 534 | **−315** | **−315** |
| null | 220 | 204 | 204 | **+16** | **+16** |
| no-event | 204 | 204 | 204 | 0 | 0 |
| family mean (equal weight) | | | | −99.67 | −99.67 |

The goal-rate contrasts are 0 in every kind. The pre-registered prediction (change < 0, null > 0, no-event = 0)
held. It was a prediction, not a gate.

## Searches (from the raw events, per the audit)

| Kind | Ticks of search | Side | Pose at start | Goal visible | Goal reached |
| --- | --- | --- | --- | --- | --- |
| change (own = sham) | 874–881, 8 ticks | right | yaw 62.2°, goal at −93.0° | tick 882 | 947 |
| null (own = sham) | 872–882, 11 ticks | right | yaw 61.2°, goal at −90.9° | tick 883 | 948 |

- The previous bridge bearing pointed right, so "continue the last side" turned right.
- Own matches memory-M1 bit for bit up to M1's failure tick. It diverges exactly there.
- No separator bypass, no collision ticks and no second search.

## What the contrasts measure (from the audit)

**change: −315 is memory avoiding a closure.**
- Own's U marked the closure subject uncertain, so own committed to the observed-open route-a and found it open.
- no-U and swapped committed to route-z, found it blocked, retreated, replanned onto route-a and only then
  reached the goal.
- The audit splits the −315 into about −327 saved on the route-z detour and +12 on the shared route-a leg. Own's
  final leg (73 ticks, including the 8-tick search) is slower than no-U's (64 ticks), because no-U arrived at that
  exit with the goal already in view.

**null: the +16 comes from route-a's exit geometry and the hand-off, not from a longer route.**
- Own reached its route exit sooner than no-U and swapped reached theirs (144 vs 151 ticks).
- The whole penalty is in the exit-to-goal leg: 76 ticks, 11 of them search, against 53.
- At hand-off the goal was at −91° for own and +46° for no-U.
- Up to about 11 of the 16 ticks are the search itself. So the null "cost of memory" in this family is mostly a
  hand-off cost that the reacquire rule reduces but does not remove.

**The family mean (−99.67) mixes these two kinds:** a large benefit in change, and a small, mostly geometric cost in
null.

## What this does and does not show

- **It shows:** once the field-of-view hand-off failure is removed, equally for every condition, the v3 family
  design measures the intended contrast on this family. Own memory avoids a real closure. In this family that saves
  about 0.6 of no-U's change-kind ticks. This replaces memory-M1's +354, which was an artefact.
- **It does not show:**
  - a population effect: one family, n = 1 per cell, no test;
  - generality across the 48 rows;
  - anything about the registered v3 phases;
  - a biological or physical claim.

  The reacquire side rule was chosen with knowledge of the M1 failure pose (protocol, "Disclosure"). It is not a
  general solution: over sampled unsafe poses it chooses the shorter side 52.8% of the time.
- **Cost:** 566.07 CPU-s for 15 owners, in line with M1 (558.76). The v3 block cost estimate in the M1 RESULT
  (about 51.2k CPU-s, 1.19× the lane) is unchanged.

## Disclosures

- `analysis.json` lists the 3 acquisitions under `failure_reasons` with null values. They appear only because the
  script checks `goal is not True`, and acquisitions carry no goal. They are not failures.
- `analysis.json` computes C1 and G-sham from `report.json` owner rows. The audit re-derived both from the raw
  recordings and they agree.
- The pinned protocol `.md` still carries its pre-GO header ("DRAFT… no GO"). It is pinned by the GO record and was
  not edited.
- The audit entry stores the target as `landmark_id`. The side is derived from the bearing; there is no separate
  `side` key.

## Evidence

Copied here, with the full raw evidence at `palimpsest-authored-test-evidence/memory-m2/`:

- `go-M2.json`
- `launcher-receipt.json`
- `ledger-rows.jsonl`
- `plan.json`
- `report.json`
- `analysis.json`
- `SHA256SUMS`
