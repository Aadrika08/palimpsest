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
- **Action:** emit a hard turn, the bearing `[cos(±π/2), sin(±π/2)]`, and record a `memory_reacquire` audit entry
  with the tick, target, phase and bearing.
  - The side continues the controller's last emitted bearing: right if its y component is < 0, otherwise left
    (including when there is none or it points straight ahead).
  - During a search the emitted bearing keeps that side.
  - When the target is visible again, the frozen bridge logic resumes unchanged.
- **Disclosure (choice of side):**
  - The first draft used a fixed left turn.
  - The pre-GO review read M1's recordings and showed why that fails. FLYNN does not turn in place: it walks about
    0.024 m/tick while turning about 2–2.5°/tick. At row 4's route-a exit the goal lies about 3° to the right of the
    field of view, so a left search needs about 177° and likely meets the post or the separator.
  - "Continue the last side" was then adopted. It is a non-privileged rule, and the review confirmed it fixes the M1
    pose.
  - **The rule was chosen with knowledge of the M1 failure pose.** Over all sampled unsafe poses it picks the shorter
    side 52.8% of the time (16,398 ties), so it is not generally better than a fixed side. M2 is not a test of the rule.
    The rule only removes the confound, equally for every condition. The quantity under test is the memory contrast.
- **Bound:** none new. The existing waypoint deadline (300 ticks from waypoint start) ends an unsuccessful search as
  `waypoint_timeout`, which scores 900.
- **Non-privilege:**
  - The rule reads only the packet's visible-landmark ids and the current phase and target. It never reads pose, the
    goal position, geometry or the condition.
  - The side depends only on the controller's own previous command. It never depends on the case or the condition.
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
- Driver: `scripts/memory_m2_reacquire_family.py`, a declared-edit copy of `scripts/memory_feasibility_family.py`.
  `tests/test_memory_m2_reacquire_family.py` pins the exact diff, which covers:
  - the stage name and protocol identity, including `memory_runtime` and the M1 baseline hash;
  - the report and plan schema names, the plan path and the input files;
  - `Engine.open(memory_runtime=…)`, which the manifest check requires;
  - the independent packet replay through the variant;
  - a per-owner `reacquire` summary (ticks, episodes, first and last tick, phases, targets and sides) plus
    `supervisor_failure_reason`;
  - the CLI no longer offers `--stage smoke`.
- Disclosed leftovers, not used by M2:
  - `protocol_mode` still admits the M1 smoke protocol hash;
  - `main()` keeps dead smoke branches;
  - the row screen still emits schema `memory-m1-row-screen-v1`.
- Shared-code change: `src/palimpsest/replay.py` forwards `manifest['memory_runtime']` (default `'v2'`) to
  `Engine.open`, so an M2 recording replays under its own runtime.

## Pre-registered readings

**Control C1 (determinism and confound-removal check, evaluated first).** The edited branch is reached only
where the frozen runtime would have raised. No M1 owner raised except own and sham in change and null. So these M2
owners must reproduce M1 exactly:
- all 3 acquisitions;
- no-U and swapped in every kind;
- every condition in no-event.

For each, all of these must hold:
- zero `memory_reacquire` events;
- `trace_digest` equal to M1;
- goal, continuation ticks, path length and route commits equal to M1;
- for acquisitions, equal `path_length_m` (M1: 18.049703597061338), acquisition ticks and total ticks.
  Acquisition `trace_digest` is vacuous: it scores only rows after the snapshot, so it is the empty digest in M1.
  A `reacquire` of None (a failed acquisition) counts as not evaluable, so C1 fails.

C1 fails if any of these differ. Then determinism or the variant changed more than the hand-off. Stop, report it,
and do not interpret the contrasts.

**Gate G-sham.** Own and sham are identical in every kind, as in M1.

**Readings.** These are exhaustive and are applied only if C1 and G-sham pass. They are judged on own and sham in
change and null:

| Reading | Condition | Interpretation |
| --- | --- | --- |
| R-b: memory contrast measured | own (and so sham) reaches the goal in both change and null | Report own − no-U and own − swapped per kind and as the family mean, with each owner's reacquire summary. **Prediction, not a gate:** change < 0 (own avoids the blocked route-z directly; no-U and swapped retreat, 534 ticks in M1); null > 0 (own takes the slightly costlier route-a); no-event = 0. |
| R-a: reacquire insufficient | anything else: a natural failure of any kind (including `waypoint_timeout`, a stall or contact end, or a `continuation_timeout`), or an infrastructure stop caused by the search | The rule does not remove the confound. Record the failure reason, the reacquire summary and the final pose; memory v3 stays blocked. Contrasts are reported descriptively only. |

**Infrastructure stops during a search.** A separator crossing outside the admitted apertures fails `audit_run`'s
bypass check, which is an infrastructure failure. The M1 driver then stops the stage, and the remaining owners go
unattempted. The first condition owner is change/own, so this can end M2 after one condition.
- Pre-registered classification: R-a ("search left the admitted route"). The run is not repeated.
- Any other infrastructure stop that is unrelated to a search (receipt, kill, identity) is an operational failure
  that ends M2, as in M1.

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
