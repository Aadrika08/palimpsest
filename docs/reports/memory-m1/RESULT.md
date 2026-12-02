# Memory stage memory-M1: result (feasibility family; the contrast reflects a geometry hand-off artefact, not a memory cost)

memory-M1 ran once on 2026-12-02. Claude granted the GO under the owner's delegation of 2026-12-01 (`go-M1.json`:
protocol `c89510af…`, manifest `bc37fc9c…`, code protocol `f6cd8624…`, tree `7009625`).

- **Scope.** One development family (row 4) of the v3 family design, with 15 owners. It is labelled **feasibility**: it
  is not the registered v3 development phase, and `r2_complete` is false.
- **Receipt.** `complete` and `drained`, returncode 0, no survivors.
- **Charge.** It charged **558.759 CPU-s** (741 s of wall time). The memory lane now stands at **721.522** of 43,200.

| Kind | own | sham | no-U | swapped |
| --- | --- | --- | --- | --- |
| change | fail: CueUnavailable at the route-a exit, tick 146 → 900 | same as own | goal, 534 | goal, 534 |
| null | fail: CueUnavailable at the route-a exit, tick 144 → 900 | same as own | goal, 204 | goal, 204 |
| no-event | goal, 204 | goal, 204 | goal, 204 | goal, 204 |

**Family contrasts.** Each is an equal average over the three kinds, scoring ticks if the goal was reached and 900
otherwise.

| Contrast | Value |
| --- | --- |
| own − no-U | +354 ticks |
| own − swapped | +354 ticks |
| goal-rate difference (both) | −2/3 |

Own and sham produce identical traces in every kind.

## What the contrast measures (from the independent audit)

**The memory behaved as designed.**

- Own U (`{local_cue, cue_changed}`) marked the closure subject's fact *uncertain* at the cue change (tick 729).
- `_choose` then preferred the observed-open route-a over the slightly cheaper route-z (cost 5.106 vs 5.075). The row
  screen's symbolic probe predicted exactly this commitment.
- In the change kind this is correct avoidance: there was no stall, no collision and no blocked mark.

**Own and sham then failed at the exit-to-goal hand-off on route-a.**

- They arrived within 0.345 m of the route-a exit while yawed about 62°.
- The next waypoint, the goal, lay at about −93° and 2.0 m, outside the ±90° field of view.
- The runtime raised `CueUnavailable` (memory_decision.py:497), which the pre-registered rule counts as a natural
  failure scored 900.

**no-U and swapped succeeded because of their route choice.**

- In the null kind, both chose the cheaper route-z, where the goal stays visible at the exit.
- In the change kind, both found route-z blocked, retreated and replanned onto route-a. They reached its exit from a
  different approach, with the goal in view.

**Reading.**

- The +354 and the −2/3 measure which route meets a field-of-view hand-off failure. They are not a cost of memory.
- This is a world/geometry artefact, correctly scored under the frozen rule. It is not a driver bug or a defect in U.
- Pilot-v2's own-null failure was the same class.

**Forward risk.** `arrival_analysis` finds 46.7% unsafe headings on both exit-to-goal transitions. The row screen
only required that the goal be visible at some point, so it cannot catch this, and the failure is likely to recur on
other rows. The v3 study needs a hand-off fix, or a stricter screen, before its contrasts can measure memory.

## First measured memory CPU (cgroup per owner)

- **Acquisitions:** 47.2, 47.5 and 49.0 CPU-s for 728 ticks each.
- **Conditions:** 26.9–47.5 CPU-s, fitting CPU ≈ 20.1 + 0.0494 × ticks.
- **Parent overhead:** about 2.05 CPU-s per owner.
- **Reconciliation:** the owners plus the parent come to 557.62 CPU-s, against 558.20 of work CPU (within 0.10%).

**Extrapolation to the registered v3 development block** (144 acquisitions + 1,296 conditions; assumes the 5
unmeasured conditions follow the same per-tick model):

| Scenario | CPU-s | Share of the 43,200 lane |
| --- | ---: | ---: |
| At the measured mean | about 51.2k | 1.19× |
| Every condition at its measured minimum | about 44.7k | 1.04× |
| Fixed per-owner overhead alone | about 35.9k | 0.83× |

The registered block does not fit the memory lane, and fixed per-owner overhead must come down first, for example
through warm or reused owners.

## Disclosures

- The histories were regenerated in M0. Their U payloads are byte-identical to the lost 2026-10-02 bundles.
- One family; the cases are correlated, so no inferential claim is made.
- The oracle and the broad baselines were dropped.

The independent read-only audit **confirmed**:

- every owner row;
- integrity: the receipt, the ledger (558.758972 = work + supervisor), the GO and manifest pins, and the per-owner
  cgroup CPU reconciliation;
- the contrasts;
- the failure mechanism: recomputing `capture_symbolic` from the recorded final pose reproduces the recorded
  landmarks.

It is AI review, not human acceptance. `qualification_claims` is empty.
