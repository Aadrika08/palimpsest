> **AI audit, not human acceptance.** Independent read-only audit by a Claude subagent on 2026-12-02, copied verbatim. Its helper scripts and derived JSON lived in a session scratchpad and are not retained; every check can be re-run from the raw evidence.

# memory-M4 independent read-only audit (block 1, 24-row sample)

Auditor: independent read-only pass, 2026-12-02. I modified nothing in the repo or the evidence tree. I ran no pytest and
no simulation. The only programs I ran were `scripts/analyze_memory_m4.py` (to stdout, about 14 CPU-s of pure reading)
and my own numpy and JSON readers. My helper scripts are in the scratchpad dir (`a1.py`, `derive.py`, `evaluate.py`,
`stuck.py`, `cpu.py`, `r0.py`, `uniq.py`, `decomp.py`, `envchk.py`), with per-row derived JSON in `derived/rNN.json`.
`derive.py` re-derives everything from `events.jsonl`, `manifest.json` and `chunks/*.npz`. It does not import
`analyze_memory_m3`, `analyze_memory_m4` or `memory_search_sides`. It uses the report only to cross-check the
run_id→owner mapping, and it derives kind and condition from each run's own manifest and selector event.

Paths: repo `R=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-m4` (HEAD `837c785c`), evidence
`E=/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence`.

---

## 1. Identity and governance: PASS

- **Sample.** `census_order()` gives `random.Random(20261203).shuffle(range(48))`. Its first 24 rows are
  [32, 39, 15, 3, 30, 45, 6, 36, 13, 10, 24, 46, 7, 33, 31, 0, 18, 21, 26, 25, 22, 1, 12, 20]. This equals the
  MANIFEST, plan JSON `sample.rows` and `launch_order.order[:24]`.
  - The sample is 13 avoid / 11 same, and 13 local_cue / 11 paired_cue, as the protocol states.
  - Plan `predictions_change_kind` equals the signs I recomputed from the probe for all 48 rows. The sample has
    37 "<0" and 11 "0" predictions.
- **Evidence directories.** Exactly 24 `memory-m4-rNN` directories exist, and no other M4 row directory.
- **Decision.** `go-decision.json` (sha `9f513e9f…`) was written at 11:25:45 IST, 30 s after the 837c785c commit
  (11:25:15).
  - All 7 decision hashes (protocol json/md, MANIFEST `fb00ab14…`, runtime, analysis, probe, launcher) equal the files
    in `git show 837c785c:` and in the working tree.
  - `current_tree_head` = 837c785c.
- **MANIFEST pins.** All 23 pins match both 837c785c and the working tree.
- **Code identity.** Every one of the 360 runs (24 × 15) has an `environment` event whose `source_sha256` (93 src
  files) matches 837c785c exactly. `lock_sha256` = the `uv.lock` pin. `memory_runtime` = `v2-reacquire-v1` in every
  manifest.
- **Per-row GO records.** Each `go-M4-rNN.json` equals the decision, minus `note` and `reviewed_halted_rows`, plus
  `stage=memory-M4-rNN`, `row=NN` and `batch_decision_sha256=9f513e9f…` (24/24 exact dict equality).
  - Each GO has lane memory, `cpu_quota_k` 1 and `code_protocol_sha256` `e0e73aa5…`.
  - `reviewed_halted_rows` is `[]`.
- **Reports.** Every `report.json` has status complete, `infrastructure_stop` null, `unattempted` [], errors [],
  failed_gates [], retries 0, 15 owners and every `raw_audit_pass` true. Each binds row, block 1, stage `memory-M4` and
  `protocol_sha256` `e0e73aa5…`.
- **Batch log.** One `dry-run` event (row 32), then 24 `launch` events, exactly once each and in sample order. Each
  `done` has rc 0 and `receipt_ok` true. The last event is `batch-complete`. There is no `HALT` file, and
  `launcher.out` is empty.
- **Note (not a failure).** The worktree is no longer clean. It now has untracked
  `docs/reports/memory-m4/{analysis.json, batch.jsonl, go-decision.json, r*/}`, written at 18:53, after batch-complete
  at 18:49. These are post-run copies (`analysis.json` sha equals the E copy). They did not exist during the batch,
  because the launcher's per-row clean-tree preflight passed every time.

## 2. Receipts and ledger: PASS (budget note)

All 24 receipts are complete and drained, with rc 0, `survivors_killed` [] and `unit_returncode` 0. Each stage has
exactly one `reserved` row and one `charged` row in the ledger (48 M4 rows). Each charge equals the receipt's
`cpu_seconds`. The ledger has no non-M4 rows after the first M4 reservation.

Every M4 ledger row binds lane memory, `protocol_sha256` `89b3a9cc…` (the protocol JSON), its own
`go_record` path `E/memory-m4-rNN/go-M4-rNN.json` and its `receipt_dir`. Disclosure, as in M3: the ledger and GO
records use the protocol-JSON hash (`89b3a9cc…`), while `report.json` uses the code protocol (`e0e73aa5…`). Both
were checked.

| row | CPU-s | wall s | | row | CPU-s | wall s |
|---|---:|---:|---|---|---:|---:|
| 32 | 640.9 | 880 | | 7 | 1100.0 | 1329 |
| 39 | 541.9 | 725 | | 33 | 1129.8 | 1392 |
| 15 | 544.3 | 733 | | 31 | 1149.5 | 1408 |
| 3 | 539.3 | 711 | | 0 | 1126.5 | 1412 |
| 30 | 574.4 | 776 | | 18 | 1038.8 | 1298 |
| 45 | 582.3 | 788 | | 21 | 956.2 | 1172 |
| 6 | 550.8 | 752 | | 26 | 1011.1 | 1255 |
| 36 | 557.8 | 750 | | 25 | 992.9 | 1244 |
| 13 | 593.3 | 840 | | 22 | 1181.1 | 1519 |
| 10 | 561.1 | 774 | | 1 | 1034.6 | 1302 |
| 24 | 572.0 | 818 | | 12 | 1103.0 | 1403 |
| 46 | 662.2 | 934 | | 20 | 1169.6 | 1498 |

- **M4 total:** 19,913.386 CPU-s (5.53 CPU-h). The pre-registered expectation was about 13.7k, so this is +45%. It is
  within the 24 × 1,800 worst case.
- **Memory lane:** 31 charged rows, 22,870.013 CPU-s of 43,200 (52.9%). That is 2,956.627 before M4 plus 19,913.386.
  The first M4 reservation records `lane_charged_before` 2,956.626797, which matches.
- **All ledger stages:** 58 charged rows, 26,120.1 CPU-s (7.26 CPU-h). That is 6,206.7 before plus M4. The protocol
  expected "about 5.5" CPU-h.
- **The protocol's second aggregate** (report-based audit and final charges, "about 3.0, rising to about 6.8 of 24")
  is now about 3.0 + 5.53 ≈ **8.5 of 24** CPU-h.
- Both overruns come from the slowdown in item 6.

## 3. Reproducing the analysis: PASS

`scripts/analyze_memory_m4.py docs/reports/memory-m4/commitment-probe-block1.json E` (stdout, no `--output`) is
byte-identical to `E/memory-m4-analysis.json` (`cmp` clean). Both have sha256
**`d74a82cbae15e46fc6c8823900c1ff1aa9bd1a1dc0da7239d07be232df4a3bd4`**, as does the untracked repo copy
`docs/reports/memory-m4/analysis.json`.

Summary of the analysis output:
- Readings: 22 complete and 2 "incomplete: descriptive only" (rows 22 and 12). CP95 [0.730, 0.990].
- Probe/native agreement: 288/288.
- Signed predictions: 37 specified, 33 checked, 33 met. Rows with all substantive predictions met: 22/22.
- Determinism checks: 11/11.
- Searches: 72 / 12 / 2472.

## 4. Independent re-derivation from raw records: PASS

- **Run mapping.** I mapped all 288 condition runs (12 per row) from manifest `memory_case.kind` plus
  `memory_selector_configured.selector.condition`. The mapping equals the report's run_ids in every row.
- **First route commitment vs probe.** 288/288 agree (first `memory_commitment` event `route_id` vs the probe's
  route_id).
  - Independently, for the change kind, "commit `subject_id` == case `closure_subject_id`" equals the probe's
    `closure` flag in all 96 cells.
- **Scores.** For every one of the 288 cells, my scores equal the report's `continuation_ticks`, `capped_ticks`,
  `goal` and full `route_commits` list (0 disagreements). Continuation = `episode_finished.tick −
  application_restored.tick`. Goal = `outcome.reason == 'goal'`. The score is continuation if goal, else 900.
- **G-sham.** In all 72 (row × kind) pairs, own and sham are bit-identical apart from the allowed fields.
  - Arrays: every chunk array is byte-equal (pose, next_pose, action, control, cams, raw cams, encoded_input,
    raw_output, sensors, reward, eyes, revision, population_stats, simulation_time). Only `latency` and
    `step_latency` differ.
  - Events: event count and content are identical except run_id, chunk sha (which follows the latency arrays),
    diagnostics free bytes, `selector.condition` and its hash, and the initial `snapshot_registered`
    sha256/snapshot_id.
- **No-event identity.** In all 24 rows, own vs no-U, swapped and sham are byte-equal in every array except latency.
  Their events differ only in the selector/U provenance fields (`u.payload`, `provenance_sha256`, `hashes.u`), which
  is the intended difference. All no-event contrasts are 0.
- **Change-kind contrasts.** My values match the analysis for every row (all 24 rows: change, null, reading and search
  triples identical).

| row | pattern | own−no-U (pred) | own−swapped (pred) | met |
|---|---|---:|---:|---|
| 32 | avoid | −316 (<0) | −316 (<0) | ✓✓ |
| 39 | same | 0 (=0) | −350 (<0) | ✓✓ |
| 15 | same | 0 | −329 | ✓✓ |
| 3 | same | 0 | −301 | ✓✓ |
| 30 | avoid | −347 | −347 | ✓✓ |
| 45 | same | 0 | −269 | ✓✓ |
| 6 | same | 0 | −353 | ✓✓ |
| 36 | avoid | −301 | −301 | ✓✓ |
| 13 | avoid | −172 | −172 | ✓✓ |
| 10 | same | 0 | −351 | ✓✓ |
| 24 | same | 0 | −318 | ✓✓ |
| 46 | avoid | −342 | −342 | ✓✓ |
| 7 | same | 0 | −324 | ✓✓ |
| 33 | avoid | −317 | −317 | ✓✓ |
| 31 | avoid | −326 | −326 | ✓✓ |
| 0 | avoid | −314 | −314 | ✓✓ |
| 18 | avoid | −316 | −316 | ✓✓ |
| 21 | same | 0 | −304 | ✓✓ |
| 26 | avoid | −328 | −328 | ✓✓ |
| 25 | same | 0 | −323 | ✓✓ |
| 22 | avoid | −323 | −323 | not checked (incomplete); sign would be met |
| 1 | avoid | −301 | −301 | ✓✓ |
| 12 | avoid | −72 | −72 | not checked (incomplete); sign would be met |
| 20 | same | 0 | −318 | ✓✓ |

- **Tally.** 37 signed specified, 33 checked, 33 met. Determinism: 11 checked, 11 met.
- **Independence.** The 33 met checks are not 33 independent results. In every avoid row, change no-U and swapped have
  identical `trace_digest`. In every same row, own and no-U are identical. That leaves 22 independent
  closure-trajectory comparisons: 11 avoid rows plus 11 same-row swapped runs. All 22 have the predicted sign.

### Rows 12 and 22: which owners did not reach the goal, and why

- **Failing owners.**
  - Row 22: null/no-U, null/swapped and all four no-event owners. These 6 owners are **one physical trajectory**:
    their pose and action arrays are byte-identical, the null pair share one trace_digest, and the no-event 4 share
    another, which differs only through kind-specific IDs.
  - Row 12: null/own and null/sham, one trajectory.
  - The 8 non-goal owners are therefore **2 physical trajectories**.
- **Not the cap and not a stage stop.** Every one ends with
  `runtime_failure: "Memory-v2 supervisor failure: waypoint_timeout"` (ValueError) at tick 1118, continuation 435.
  The score is 900 by rule.
- **Phase timeline (from the per-tick `memory_inspected.memory.supervisor`).** The timeline is identical in both rows.
  The acquisition ends at 683.
  - The route is committed at 685: row 22 route-a, row 12 route-z. Both routes pass subject-z on the north side.
  - The subject-z inspection is observed open at 743. The crossing is reached at 776 and the detour at 818.
  - From 818 the active waypoint is index 3, **subject-z-exit at (1.2, 1.0)**, with a deadline of 818 + 300 = 1118.
- **A search loop around the exit.** The fly orbits the exit waypoint at 0.35–0.39 m, with a period of about 100 ticks
  (yaw sweeps +57 → −4 → −74 → −145 → +144 → +74 …). The arrival radius is 0.35 m. The closest approaches are
  **0.353 m** (row 22, rev 1079) and **0.357 m** (row 12, rev 1034), just outside the disk, so it never arrives.
  - The rule fires reacquire episodes on subject-z-exit, all to the right and all the short way. The target starts
    abeam, at a bearing of about −90°.
  - Row 22: 881–916, 978–1019 and 1074–1115 (36 + 42 + 42 ticks).
  - Row 12: 932–991 and 1037–1095 (60 + 59 ticks).
  - The orbit continues until the 300-tick waypoint deadline fires. The episodes are not stuck on contact. They are a
    limit cycle just outside the arrival disk.
- **One shared geometry.** Rows 12, 22 and 20 share the same north subject-z leg: crossing (0, 1), detour (0.6, 1.2)
  and exit (1.2, 1.0).
  - Row 20's null/own and no-event/null-no-U owners do the same orbit for 2 laps (902–940 and 998–1042) and then
    escape, so they complete.
  - Row 12's change/own escapes after 2 laps; that is its −72, see item 7.
  - The two incomplete rows are therefore one waypoint geometry. They are not independent failures.

## 5. Searches: PASS (reproduced), with an interpretation NOTE

I grouped episodes independently from `memory_reacquire` decisions: consecutive ticks on the same landmark.
- **Pose at episode start.** Located by matching the decision's own `route_anchor.xy` to the recorded pose array, with
  no revision-offset assumption. All 100 episodes matched to < 1e-4 m.
- **Target bearing.** Taken from the case landmarks relative to the recorded yaw.
- **Second check.** I integrated the realised yaw change over each episode. Its sign agrees with the rule's chosen side
  in 100/100 episodes, sham included.

Totals (excluding sham, the analysis's definition): **72 episodes, 12 long-way, 2472 ticks**. These match exactly, and
every row's triple matches.

Rows with long-way episodes (non-sham):

| row | owner(s) | exit search (target, bearing, chosen) | goal search (bearing, chosen, realised turn) |
|---|---|---|---|
| 32 | change/own | 876, 34 t, z-exit −92°, right (short) | 941, 49 t, goal **+97.6°**, right → −175° **LONG** |
| 32 | change/no-U = swapped | 1204, 23 t, −90°, right (short) | 1263, 43 t, goal **+127.3°**, right → −152° **LONG** |
| 32 | null/own | 875, 36 t, −91°, short | 943, 50 t, goal **+94.2°**, right → −177° **LONG** |
| 13 | change/own | 794, 23 t, −90°, short | 858, 34 t, goal **+162.6°**, right → −120° **LONG** |
| 13 | null/own | 790, 29 t, −90°, short | 858, 34 t, goal **+164.2°**, right → −121° **LONG** |
| 46 | no-event own/no-U/swapped and null no-U/swapped (5 identical traces) | 877, 34 t, a-exit −91°, short | 943, 49 t, goal **+101.6°**, right → −174° **LONG** (×5) |
| 7 | null/swapped | 831, 36 t, a-exit −92°, short | 900, 45 t, goal **+119.7°**, right → −159° **LONG** |

Row 32 is 4 long of 8, row 13 is 2 of 4, row 46 is 5 of 10 and row 7 is 1 of 2: 12 in total.

**Pattern.** All 12 long-way episodes are goal searches at the route exit. In each, the goal is behind-left
(+94° to +164°), and "continue the last side" keeps turning right after a right-turn exit search. All 52 exit-waypoint
searches went the short way (the target abeam right, about −90°). 8 goal searches went the short way.

**NOTE: "distinct" overstates independence.** `distinct_*` excludes only sham. It still counts trajectories that are
byte-identical:
- the no-event ×3;
- null no-U/swapped, which are pose-identical to no-event in many rows;
- change no-U/swapped in avoid rows.

I deduplicated in two ways.
- **Within kind, by trace_digest:** 41 episodes, 8 long-way, 1,402 ticks.
- **By byte-identical pose+action arrays within a row:** **32 physically distinct episodes, 7 long-way (22%),
  1,076 ticks.** This second dedup also merges null and no-event runs whose arrays are identical but whose
  trace_digests differ, because they differ only through kind-specific IDs.

Compare 72 / 12 (17%) / 2,472. Row 46 alone is 2 episodes and 1 long-way, not 10 and 5.

**Soundness check on the dedup.** Across all rows, no pair has equal trace_digest but different poses. Within a kind,
equal poses always mean equal digests (0 exceptions). Every disagreement is a cross-kind null/no-event pair with equal
poses and different digests.

The pre-registered numbers are reproduced correctly. The RESULT should not present 72 as independent searches.

## 6. Suspicious items

### a. CPU doubling: not specific to rows 7, 33 and 31, and not caused by row content

- **It is a step change at 14:03 IST.** It applies to every row from row 7 on (the 13th launch), so to 12 of the 24
  rows, not 3.
- **The per-tick cost doubled, at similar tick counts.**

  | rows | CPU / simulated tick | median policy latency | median step latency | wall / tick |
  |---|---:|---:|---:|---:|
  | first 12 rows (11:25–14:03) | 96–108 ms | 19.1–19.8 ms | 3.97–4.02 ms | 0.140–0.164 s |
  | rows 7, 33, 31, 0 (14:03–15:51) | 195–205 ms | 42–45 ms | 7.85 ms | 0.26–0.27 s |
  | rows 18 … 20 (after resume, 15:51–18:49) | 163–182 ms | 36.2–37.1 ms | 6.2–6.4 ms | 0.23–0.25 s |

- **Not row content.** Total simulated ticks per row (4,700–6,800) overlap fully between the regimes. Row 7 is a
  "same" row with only 2 search episodes.
  - Like for like, the acquisition-prefix owners (637–727 ticks in every row, with the same range in both regimes)
    cost about 45–59 CPU-s each in the first 12 rows and about 81–106 CPU-s in the slow rows. The tick counts are
    similar and the CPU-s roughly double.
- **The cause is host power state (evidence).** I read `/var/lib/upower/history-{charge,rate}-AP18E7M-58-14223.dat`
  read-only.
  - The battery switched from fully-charged to **discharging at 14:02:12**, 1.7 min before row 7 launched (14:03:53).
  - It fell from 99% to 41% by 15:01. The journal then shows `localsearch: Running on LOW Battery` at 15:20:38 and an
    `upowerd`-requested (low-battery) suspend at 15:30:12.
  - Charging resumed at 15:45:42, at the wake, and the battery was fully-charged at 17:24:32.
  - The rows after the resume stayed at an intermediate cost (about 36 ms policy latency, about 1.85× the morning),
    even after full charge (rows 1, 12 and 20). I did not determine the cause of that residual; a power profile left
    in a saver mode or a thermal or boost state are possibilities.
- **The outputs are unaffected.** G-sham, no-event identity and 288/288 commitments hold in the slow rows too, and the
  runtime is tick-based.
- **Fragility.** A slow-regime row's change/swapped owner took up to 128.6 s of worker wall time (row 33) against the
  150 s internal per-condition deadline (`CONDITION_SECONDS = (150, 160)`). An owner that ran to the 900-tick cap at
  0.24–0.27 s/tick (about 215–240 s) would have hit that deadline rather than scoring 900. The driver's
  `deadline_check` raises `TimeoutError('Stage/owner allocation exhausted…')`, and the outer 160 s bound is enforced
  by `bounded_process`. I did not trace how the stage classifies that case (infrastructure stop or a failed owner), so
  the exact consequence is not checked. No owner in M4 ran to
  the cap, because the timeouts ended at 435 ticks, so nothing changed here. Future batches should run on mains and
  pin the power profile, or treat the per-tick latency as a precondition.

### b. Row 0 and the suspend: unaffected

- **Timing.** Row 0 was launched at 15:12:44 and finished at 15:51:40 (2,336 s of wall time). The receipt's
  `wall_seconds` is 1,412. The 924 s difference is about the length of the suspend (15:30:13 → 15:45:43, about
  930 s), because the monotonic clocks exclude it.
- **The owner that straddled it.** From the chunk mtimes, only owner 9, **no-event/own**, straddled the suspend: a
  934 s gap between chunks, with its first chunk at 15:29:59 and its events ending at 15:45:56. Its `worker_seconds`
  is 65 (monotonic). It reached the goal, and its `raw_audit_pass` is true.
- **Its output equals the unaffected runs.** Its arrays are byte-identical (except latency) to no-event no-U, swapped
  and sham, which ran entirely after resume. Its events are identical except the intended U fields.
- **No timeout of any kind in row 0.** All 12 condition owners reached the goal, and its contrasts (−314 / −314; null
  +9) fit the pattern. Owner wall maxima were 142.7 s against 180 s for acquisition. The stage took 1,412 s against
  1,740 s internal and a RuntimeMaxSec of 1,795.

### c. Other notes

- **The incomplete readings are applied correctly but are conservative.** In both rows 12 and 22, the change kind
  completed and its contrasts have the predicted sign. The rows are excluded only because null (row 12) or null and
  no-event (row 22) owners timed out. This is the pre-registered rule.
- **The null contrasts in rows 12 and 22 (+696 and −674) are artefacts.** They are 900 − 204 and 226 − 900, which come
  from the timeout score. They are not memory effects.

## 7. Mechanism (change kind; legs from per-tick supervisor state)

I split continuation into: pre-commit (2–3 ticks), detour (commit → replan), route leg (commit or replan → the tick
the goal becomes the active waypoint) and exit-to-goal (→ finish).

- **Row 30: avoid, no search, local_cue.**
  - no-U and swapped commit to route-a (the closure). They find it blocked, retreat and replan to route-z, a
    353-tick detour.
  - Own commits to route-z directly.
  - **−347 = −353 (detour) + 6 (route) + 0 (exit-to-goal)**, for both contrasts (no-U ≡ swapped).
  - There are no searches in any owner. The null contrast is −1.
- **Row 39: same, paired_cue.**
  - Own and no-U take route-a and are trace-identical, which gives the 0 determinism check.
  - Only swapped's misattributed history commits to route-z (the closure) and pays the detour.
  - **own−swapped −350 = −353 + 4 − 1.** There are no searches.
- **Row 12: avoid, −72, incomplete.**
  - no-U and swapped commit to route-a, blocked, with a 306-tick detour. They then take route-z with no search
    (route leg 156).
  - Own commits to route-z directly, but reaching the subject-z-exit costs 2 orbit laps (98 reacquire ticks; route
    leg 394). This is the same near-miss limit cycle that made null/own time out.
  - **−72 = −306 (detour) + 238 (route-leg exit orbit) − 4 (exit-to-goal).** Memory still avoids the closure.
  - The small net comes from the exit-waypoint orbit, not from the memory mechanism.
  - Both owners reach the exit through the same z-crossing and z-detour, and enter the exit waypoint in nearly the same
    state:
    - own at tick 819 at (0.60, 0.84), heading 31°;
    - no-U at tick 1121 at (0.51, 0.85), heading 25°.
  - no-U arrives 26 ticks later at (0.96, 1.26) without searching. Own misses the 0.35 m disk and orbits twice, arriving
    at 1079 from (1.52, 1.14), heading −69°.
  - A small difference in entry state decides "arrive" vs "orbit" at this exit geometry.
- **Row 32, for contrast: avoid, with searches in every owner.**
  - **−316 = −327 + 5 + 6.** Own and no-U both pay an exit search plus a long-way goal search, so these cancel in the
    contrast.
  - Null +95 = route +37 + exit-to-goal +58. Only own's route (z) triggers the searches there.
  - The null sign is set by the hand-off, as in M3 row 9.

---

## Discrepancies found

1. None in identity, receipts, ledger, analysis reproduction, commitments, controls, scores, contrasts or search totals.
2. **Interpretive:** `distinct_*` search totals count byte-identical replicated trajectories. Physically distinct:
   32 / 7 / 1076, not 72 / 12 / 2472.
3. **Interpretive:** 33/33 met is 22 independent closure trajectories (no-U ≡ swapped in avoid rows; own ≡ no-U in
   same rows).
4. **Budget:** 19,913 CPU-s against about 13.7k expected (+45%). The ledger aggregate is 7.26 CPU-h against about
   5.5 expected; the second aggregate is about 8.5 against about 6.8. The cause is the host slowdown from 14:02:
   - battery discharging until 15:45, which is upower evidence;
   - then an unexplained intermediate regime.

   The slowdown covers 12 rows and is not caused by row content.
5. **Fragility:** under the slow regime, an owner running to the 900-tick cap would have hit the 150 s condition
   deadline. This did not occur, and the consequence was not traced.
6. **Housekeeping:** the worktree now has untracked post-run copies in `docs/reports/memory-m4/` (after the batch).
   They need committing or cleaning before the clean-tree claims are re-used.
7. **Disclosure:** the 2 incomplete rows (12, 22) share one north-leg waypoint geometry with row 20. All three show
   the exit orbit just outside the 0.35 m arrival radius (closest approaches 0.353 and 0.357 m). The 8 non-goal owners
   are 2 physical trajectories of one geometry-specific failure mode.

## Summary

| Item | Verdict | Key evidence |
|---|---|---|
| 1 Identity/governance | PASS | sample = `census_order()[:24]`; 24 GO = decision + row; 7 decision hashes and 23 pins match 837c785c; 360 runs' source matches 837c785c; 24 launches once in order; batch-complete; no HALT |
| 2 Receipts/ledger | PASS (note) | 24 complete, drained, rc 0, no survivors; 1 reserved + 1 charged row each, bound to protocol `89b3a9cc…`, the GO record and the receipt; M4 19,913.386 CPU-s; memory lane 22,870.013 / 43,200 |
| 3 Analysis reproduction | PASS | byte-identical; sha `d74a82cb…3bd4` |
| 4 Raw re-derivation | PASS | 288/288 commitments; G-sham 72/72; no-event identity 24/24; 288/288 scores equal the report; 33/33 signed and 11/11 determinism; rows 12 and 22 are waypoint_timeout exit orbits |
| 5 Searches | PASS (note) | 72 / 12 / 2472 reproduced; all 12 long-way are goal searches turning right with the goal behind-left; dedup within kind 41 / 8 / 1402, physically distinct 32 / 7 / 1076 |
| 6 Suspicious | NOTES | CPU doubles from 14:02 in 12 rows (on battery per upower, then an intermediate regime; not content); row 0 suspend affected only no-event/own wall time, and its outputs are byte-identical to its unaffected siblings |
| 7 Mechanism | done | row 30 −347 = −353+6+0; row 39 −350 = −353+4−1; row 12 −72 = −306+238−4 |

**Verdict: PASS WITH NOTES.** The analysis output, every primary measure and every control are reproduced from the
raw records. The notes cover interpretation (replicated "distinct" searches, 22 independent trajectories, a shared
geometry behind both incomplete rows) and the budget and power-state slowdown. They do not change any reading.
