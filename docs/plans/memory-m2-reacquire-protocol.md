# memory-M2: does the M1 contrast become a memory contrast once the exit-to-goal hand-off is fixed?

Status: DRAFT pre-registration, 2026-12-02. Nothing in this stage has run. Not yet reviewed and no GO.

## Why

memory-M1 (row 4, 15 owners) gave own − no-U = own − swapped = +354 ticks with a goal difference of −2/3. The audit
traced the difference to a field-of-view hand-off failure, not to memory:

- own and sham arrived at the route-a exit facing about 62°, with the goal at about −93°;
- the frozen runtime raises `CueUnavailable` when the next waypoint is not visible (`memory_decision.py:497`), and
  the rule scores that as 900.

A pure screen of all 48 v3 rows (`scripts/screen_memory_exit_goal_hazard.py`) finds 46.4–46.8% of legitimate exit
arrival poses with the goal unavailable. Every case is a field-of-view miss, with the goal in range and in line of
sight. A fixed-direction in-place turn of at most 180° recovers all of them. Until the hand-off is fixed, no v3 row can
measure memory.

## Question

With one non-privileged reacquisition rule added equally to every condition, what are own − no-U and own − swapped
on the same family (row 4, kinds change/null/no-event)?

## The rule (runtime variant `memory-decision-v2-reacquire-v1`)

`src/palimpsest/memory_decision.py` (sha256 `064c589f…`) stays byte-identical, so every existing registration still
verifies. The variant module `src/palimpsest/memory_decision_reacquire.py` reuses everything except the cue step:

- **When:** the phase is not `failure` and the current target landmark is not in the packet's visible landmarks.
  Under the frozen runtime this raised `CueUnavailable`.
- **Action:** emit the fixed bearing `[cos(+π/2), sin(+π/2)]`, a hard left, and record a `memory_reacquire` audit
  entry with the tick, target and phase. When the target is visible again, the frozen bridge logic resumes unchanged.
- **Bound:** none new. The existing waypoint deadline (300 ticks from waypoint start) ends an unsuccessful search as
  `waypoint_timeout`, which scores 900.
- **Non-privilege:**
  - The rule reads only the packet's visible-landmark ids and the current phase and target. It never reads pose, the
    goal position, geometry or the condition.
  - The direction is fixed in advance. It is never chosen per case.
  - The code path is the same for own, swapped, no-U and sham.

**Engine:** one option, `memory_runtime ∈ {'v2' (default), 'v2-reacquire-v1'}`, on `Engine.__init__` and
`Engine.open`. It is admitted only with scenario `memory-decision-v2` and is used only where the engine calls
`advance_memory`.

- The default writes nothing new, so existing recordings are unchanged.
- The variant writes `manifest['memory_runtime']`.
- Each run's `environment` event already records the sha of every `src/palimpsest/*.py`, including both runtime modules.
- The snapshot schema is unchanged. The M2 audit must check that every owner, acquisitions included, recorded
  `memory_runtime = 'v2-reacquire-v1'` and the pinned variant sha.
- Tests:
  - `tests/test_memory_decision_reacquire.py` pins the frozen sha and checks the copied core against the frozen source
    (one hunk). It runs the whole synthetic `test_memory_decision` suite against the variant, and pins the exact engine
    diff.
  - `tests/test_engine_allow_list_v5.py` is re-pinned to the pre-M2 engine (`4f91a596`).

This is shared code and gets its own independent review before the GO.

## Design (unchanged from M1 except the runtime)

- Family `make_family_case('development', 0, 4, kind)`, kinds change/null/no-event.
- Histories: the memory-M0 bundles, pinned as in M1.
- 15 owners: 3 acquisitions plus 12 conditions (own, swapped, no-U, sham per kind). One attempt each, no retries.
- Caps as in M1. Score: ticks if the goal is reached, otherwise 900, capped at 900.
- Driver: a declared-edit copy of `scripts/memory_feasibility_family.py`. Its only edits are the protocol hash, the
  runtime option and the output root.

## Pre-registered readings

**Control C1 (confound-removal check, evaluated first).** In M1, no-U and swapped never hit an unavailable target.
Their goal, continuation ticks, path length and route commits must therefore equal M1's in every kind. The no-event
kind must also equal M1's for every condition.

- C1 fails if any of these differ. Then the variant changed more than the hand-off. Stop, report it, and do not
  interpret the contrasts.

**Gate G-sham.** Own and sham must be identical in every kind, as in M1.

If C1 and G-sham pass, the readings are:

| Reading | Condition | Interpretation |
| --- | --- | --- |
| R-a: reacquire insufficient | own or sham still fails at a hand-off (timeout or another `CueUnavailable`-class end) in change or null | The rule does not fix the confound. Record it; memory v3 stays blocked. |
| R-b: memory contrast measured | own reaches the goal in change and in null | Report own − no-U and own − swapped per kind and as the family mean. **Prediction, not a gate:** change < 0 (own avoids the blocked route-z directly; no-U and swapped retreat, 534 ticks in M1); null > 0 (own takes the slightly costlier route-a); no-event = 0. |

Neither reading is a qualification or capability claim. This is one family: n = 1 per cell, with no inferential test.

## Budget and stop rules

- M1 charged 558.8 CPU-s. This stage has a worst-case cap of 1,800 CPU-s (owner caps × 15). Memory lane: 721.5 of
  43,200 used.
- One attempt. A kill, timeout or receipt that is not `complete` is an operational failure that ends M2.
- Thresholds and caps are as in M1. The prediction is never converted into a gate after the fact.

## Order

1. Implement the variant, the engine option, tests and an old-sha pin test.
2. One independent AI review covering:
   - the variant and the engine hunk;
   - this protocol;
   - a re-derivation of the hazard-screen numbers (which so far have no audit).
3. Manifest and GO record (Claude under the owner's delegation). Pre-launch checks, one run.
4. Independent read-only audit, then RESULT.

Time box: steps 1–2 by 2026-12-04, the run by 2026-12-07, otherwise close memory with the M1 finding.
