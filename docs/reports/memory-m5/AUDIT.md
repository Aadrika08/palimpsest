> **AI audit, not human acceptance.** This is an independent read-only audit by a Claude subagent, made on 2026-12-03.
> Its helper scripts and derived data live in a session scratchpad and may not be kept. Every check can be re-run
> from the raw evidence.

# memory-M5 independent read-only audit (exit-orbit escape; block-1 rows 12, 20, 22 and 40)

**Overall verdict: PASS WITH NOTES. The analysis verdict, `not supported`, is reproduced and faithful.**

- **The premise holds exactly.** S is true and I is true.
- **C is false.** Row 12 null/own and null/sham still end in `waypoint_timeout`.
- **P is false only because predictions went unchecked.** Row 12's two signed predictions are unchecked because
  the row is incomplete. Their observed values are −79 and −79, which would meet "< 0". No prediction was unmet.
- **Partial repair.** The escape repairs one of the two failing exit approaches (row 22) but not the other (row 12
  null). It also does not work by the mechanism the protocol modelled (item 5).

Auditor: independent read-only pass on 2026-12-03, about 20:20–20:40 IST.
- **Nothing modified.** I modified nothing in the repo or the evidence tree. The worktree is still clean at `07f13055`,
  and no file in it is newer than the GO decision.
- **Nothing run except the analysis.** I ran no pytest and no simulation. The only repo program I ran was
  `scripts/analyze_memory_m5.py`, writing to a scratch `--output` (0.19 s).
- **Own readers.** Everything else comes from my own readers in the scratchpad:
  - `derive.py`: per-run extraction, with per-tick hashes of every chunk member;
  - `evaluate.py`: S, I, C, P, the verdict, and pre-divergence identity;
  - `mech.py`: escape geometry;
  - `events_all.py` and `paths.py`: all-event-kind diffs;
  - `rescreen.py`: an independent 720-owner trigger replay;
  - `arrival_and_diff.py`: arrival distances, plus a scripted diff against the analysis JSON;
  - inline ledger, receipt and host checks.
- **Independence.** `derive.py` and `evaluate.py` do not import `analyze_memory_m3/m4/m5` or the driver.
  - Run → label mapping comes from each run's manifest (`memory_case.kind`) and its `memory_selector_configured`
    event, with no selector meaning an acquisition owner. The mapping equals the report's `run_id`s in all 8 run sets
    (M5 and base × 4 rows).
- **Array identity.** I compared the sha256 of every per-tick slice of every npz member, truncated to 64 bits.
  - This covers cameras, raw cameras, `encoded_input`, pose, next_pose, action, control, sensors, reward,
    raw_output, eyes, revision, population_stats and simulation_time.
  - Only `latency` and `step_latency` are excluded.
- **Event identity.** I compared, per tick:
  - the full `memory_decision` details;
  - the full `memory_sensed` packets;
  - the `memory_cue` bearings (commanded and raw upstream);
  - the `neural_policy_call` records, minus `run_id` and `sequence`;
  - the terminal outcome.

Paths:
- `R=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-m5` (HEAD `07f130552adb`);
- `E=/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence`;
- ledger: `~/.local/state/palimpsest/research-ledger.jsonl`.

---

## 1. Identity and governance: PASS

- **Decision file.** `E/memory-m5-batch/go-decision.json` has sha256 `10cfe2d95f25edb5…7349`.
  - It is exactly `json.dumps(obj, indent=1)+'\n'`.
  - It has no `note` key and no resume, and `reviewed_halted_rows` is `[]`.
  - `current_tree_head` is `07f130552adb93e47e9fb5d247d47a80c14c1cab`, the HEAD.
  - mtime is 19:10:41 IST, one second before the dry-run.
- **Decision hashes.** All 7 equal both `git show 07f1305:` and the working tree:
  - protocol json `6334b20f…`;
  - protocol md `1f5194a1…`;
  - MANIFEST `f2a45fc8…`;
  - runtime `memory_decision_escape.py` `8ec99b5c…`;
  - analysis `d730f0e8…`;
  - probe `1f9e3007…`;
  - launcher `2e8ac8f9…`.
  - `code_protocol_sha256` `19c3ac2f…` equals the protocol JSON and the test pin.
- **MANIFEST pins.** All 29 pins match both 07f1305 and the working tree.
- **Per-row GO records.** 4/4 equal the decision minus `note`/`reviewed_halted_rows`, plus `stage=memory-M5-rNN`,
  `row`, and `batch_decision_sha256=10cfe2d9…`. They are equal as dicts and in key order.
  - Each GO file's mtime equals its row's `launch` time (19:10:46, 19:28:41, 19:46:03, 20:02:35).
  - Each `report.json` mtime falls between its row's launch and `done` events.
- **Code identity.**
  - **Environment events.** All 60 runs (4 × 15) have exactly one `environment` event. Its `source_sha256` covers 94
    files, including `src/palimpsest/memory_decision_escape.py` and `src/palimpsest/engine.py`, and every file equals
    `git show 07f1305:`.
  - **Lock file.** `lock_sha256` equals the `uv.lock` pin (`8a7a880d…`).
  - **Runtime.** `memory_runtime` = `v2-reacquire-escape-v1` in all 60 manifests.
  - **Report input hashes.** Each report's `input_hash_ledger` (29 files) equals 07f1305.
- **fly-gym.** All 60 environment events record `upstream_commit` `8d964599119b420de67ee259434d273651a1a76d`. All 60
  diagnostics `upstream` checks read status ok, dirty false and expected commit `8d96459`. The submodule is at
  `8d96459` now.
- **CI.** There are two `Fixture checks` runs on `07f1305`, both completed/success, created 12:41 UTC (18:11 IST).
  Both are before the GO.
- **Reports.** All 4 reports read:
  - status complete, `infrastructure_stop` null, `unattempted` [], errors [], failed_gates [], retries 0;
  - 15 owners each (3 acquired and 12 scored), with `audit.raw_audit_pass` true on all 60 (it is nested under
    `audit`);
  - `source_identity_unchanged` true;
  - stage `memory-M5`, protocol `19c3ac2f…`, family row equal to the row, block 1, `v3_development_phase` false;
  - all receipt `stderr.log` files empty.
- **Batch log** (`batch.jsonl`, IST, 2026-12-03). Events run in registered order with no halt:
  - 19:10:42 `dry-run` r12, then 19:10:46 `launch` r12;
  - 19:28:41 `done`/`host-speed`, then `launch` r20; 19:46:03 the same for r22; 20:02:35 the same for r40;
  - 20:17:33 `done`/`host-speed` r40, then `batch-complete`.
  - Every `done` has rc 0, receipt_ok true, complete, drained, `survivors_killed` [] and `charged_rows` 1.
  - `launcher.out` is empty, and there is no `HALT` file.
  - Batch-directory contents are only `batch.jsonl`, `go-decision.json`, `launcher.out`, `lock` and `rNN.log`.
  - `memory-m5-analysis.json` mtime is 20:17:40, 7 s after `batch-complete`.

## 2. Receipts and ledger: PASS

| row | charged CPU-s | receipt work + sup | wall (s) | wall (min) |
|---|---:|---:|---:|---:|
| 12 | 714.180853 | 713.250648 + 0.930205 | 1075.13 | 17.9 |
| 20 | 670.765971 | 669.949469 + 0.816502 | 1041.01 | 17.4 |
| 22 | 671.015564 | 670.236061 + 0.779503 | 992.11 | 16.5 |
| 40 | 605.123487 | 604.440337 + 0.683150 | 898.06 | 15.0 |
| **M5** | **2,661.085875** | | 4,006.3 | 66.8 (launch to batch-complete: 66 min 47 s) |

- **Ledger rows.** Each stage has exactly one `reserved` (1,800) and one `charged` ledger row: ledger lines
  164–171, the last 8, with nothing after them.
  - Every row binds lane memory, `protocol_sha256` `6334b20f…`, its own GO path and receipt directory, and
    `unit_returncode` 0.
- **Charges equal receipts.** Each charge equals the receipt `cpu_seconds`. Row 22 differs by 1.1e-13 (float
  formatting).
- **`lane_charged_before` chain.** 37,207.001285, then 37,921.182138, then 38,591.948109, then 39,262.963673. Each
  equals my running sum.
- **Memory lane.** 37,207.001 before M5, plus 2,661.086, gives **39,868.087 of 43,200** after M5 (3,331.9 left).
- **Ledger aggregate.** 43,118.176 CPU-s = **11.977 CPU-h**: memory 39,868.087, navigation 3,076.891, puck 173.197.
  This is 11.24 + 0.739, as the protocol projected.
- **Note (pre-existing, not M5).** The whole ledger has 86 `charged` and 85 `reserved` rows. The odd row is an
  unreserved `v3-prior` charge, and `S1` has 2 + 2.
- **Against the protocol.** CPU (2,661) is inside the expected 2.4–2.9k. Per-row wall is 15.0–17.9 min, against
  "about 15 min".

## 3. Reproducing the analysis: PASS

- **Byte-identical.** Running `scripts/analyze_memory_m5.py docs/reports/memory-m4/commitment-probe-block1.json
  docs/reports/memory-m5/escape-screen.json E --output <scratch>` (rc 0) gives output **byte-identical** to
  `E/memory-m5-analysis.json`: `cmp` is clean, and both have sha256
  `5f0d30173273057ab011e91b067700a5d65c5ae6941928628369f1f68ef7f298`.
- **Analysis summary.**
  - support S true, I true, C false, P false; `premise_broken` [];
  - verdict **`not supported`**;
  - readings: 12 `incomplete: descriptive only`; 20, 22 and 40 `complete`;
  - signed predictions 6 specified / 4 checked / 4 met; determinism 2/2; probe/native 48/48.
- **Searches block.** The `searches` block is all zeros (`rows_screened` 0) because the M5 analysis does not pass
  search screens to the M4 analysis. Those zeros mean "not computed", not "no searches".

## 4. Independent re-derivation from raw records: PASS

**S (screen agreement).** In every row, the owners with any `memory_escape` decision are exactly the 18 owners the
screen and protocol name:
- row 12: change/own and change/sham at 985; null/own and null/sham at 1037;
- row 20: 7 owners at 998;
- row 22: 6 owners at 978;
- row 40: change/swapped at 1237.

Each owner's first escape tick equals the predicted tick. Each has exactly 15 `memory_escape` decisions and one
`started_tick`, so **no second escape fired anywhere**. The side is −1 (right) in all of them. No other owner among
the 60 has an escape.

**I (identity).** All 42 non-diverging owners and all 12 acquisition owners are **byte-identical** to their base runs:
- every chunk member at every tick, with equal lengths;
- every decision detail, sensed packet, cue bearing and neural-policy-call record;
- the outcome.

The report-level I check (`trace_digest`, continuation, capped, goal, acquisition) also holds, but it is vacuous for
acquisition owners: their `trace_digest` is `e3b0c442…`, the sha256 of the empty string, because only scored rows are
digested. The array check covers them. This is the first native re-run of the same block-1 rows. It used a different
runtime file and ran about 25 h after M4 rows 12, 20 and 22 (charged 2026-12-02 17:39–18:49) and about 7 h after M4b
row 40 (13:12). It reproduces 54 runs bit for bit.

**Pre-divergence identity.** All 18 diverging owners are byte-identical to their base run, in every array member, at
every tick **before** the first escape tick. The first difference is at the escape tick t0 itself:
- **At t0:** only `sensors` and `encoded_input` differ. These are the commanded-bearing input.
- **At t0+1:** action, control, raw_output, next_pose, reward and population_stats differ.
- **From t0+2:** pose, cameras and the sensed packets differ.

**All-event-kind check (`events_all.py`, `paths.py`).** This covers all 60 owners and all 10 per-tick event kinds:
decision, command_received, command_applied, sensed, inspected, cue, neural_policy_call, world_changed,
episode_finished and runtime_failure. The comparison runs leaf by leaf, after dropping `run_id`-type keys.
- **Diverging owners.** Before t0 the only differences are the no-U provenance leaves listed below. At t0 the first
  real difference appears, in `memory_decision`, `memory_cue` and `neural_policy_call`.
- **Non-diverging owners.** No per-tick event differs anywhere, apart from the same provenance leaves.
- **The complete set of differing leaves outside that:**
  - no-U only: `memory_selector_configured.selector.provenance_sha256`, and in `memory_inspected`,
    `selector.provenance_sha256` and `hashes.selector`. The no-U selector's provenance is the code-protocol sha:
    `19c3ac2f…` in M5 against `e0e73aa5…` in M4.
  - all runs: `environment.source_sha256` of `engine.py` and `memory_decision_escape.py`;
  - all runs: diagnostics `free_bytes`, `available_bytes` and `path` (the worktree);
  - all runs: `snapshot_registered` `sha256` and `snapshot_id`;
  - all runs: `chunk.sha256` (file hash; the arrays inside are identical);
  - all scored runs: `application_restored.parent_event_prefix` and `memory_continuation_admitted`
    `native_sha256`/`snapshot_state_sha256`/`source_run_id`;
  - all scored runs: `memory_decision_armed.schedule.acquired_state_sha256`. *Inference, not verified:* the
    application state hashed there embeds source or runtime identity, since the acquisition arrays are identical.
  - diverging owners only: `chunk.count` and the number of chunks.

**C and P.** Score is the continuation if the goal is reached, else 900. My contrasts:

| row | reading | change own−no-U (pred) | change own−swapped (pred) | M4/M4b change | null own−no-U / own−swapped (M4/M4b) |
|---|---|---:|---:|---|---|
| 12 | incomplete (null/own, null/sham `waypoint_timeout`) | −79 (<0, unchecked) | −79 (<0, unchecked) | −72 / −72 | 696 / 696 (696 / 696) |
| 20 | complete | 0 (0, met) | −318 (<0, met) | 0 / −318 | 0 / 199 (0 / 197) |
| 22 | complete | −323 (<0, met) | −323 (<0, met) | −323 / −323 | −208 / −208 (−674 / −674) |
| 40 | complete | 0 (0, met) | −427 (<0, met) | 0 / −480 | 0 / 58 (0 / 58) |

- **Tally.** 6 signed specified / 4 checked / 4 met; determinism 2 checked / 2 met. C false, P false, so the verdict
  is **`not supported`**. This is identical to the analysis.
- **Signs.** The probe-derived prediction signs equal the protocol JSON `predictions_change_kind`.
- **Owner scores.**
  - Row 12: change/own and sham 446 → 439; null/own and sham 900 (435 + timeout) → 900 (435 + timeout).
  - Row 20: the 7 diverging owners 421 → 423, so the escape cost **2 ticks**.
  - Row 22: the 6 diverging owners 900 (timeout) → 434.
  - Row 40: change/swapped 800 → 747.
- **Distinct trajectories.** Each row still collapses to 4 distinct scored pose+action trajectories. The 18 diverging
  owners are **5 distinct physical trajectories**, not "about 7":
  - 12-change (own, sham);
  - 12-null (own, sham);
  - 20 (null own/no-U/sham + 4 no-event);
  - 22 (null no-U/swapped + 4 no-event);
  - 40 change/swapped.

  - **Counting basis, not an error.** The protocol's "about 7" equals the 7 diverging (row, kind) cells:
    12-change, 12-null, 20-null, 20-no-event, 22-null, 22-no-event and 40-change. Physically, the null and no-event
    owners of rows 20 and 22 are byte-identical in pose and action.
  - **Failing trajectories.** The protocol's "3" failing owners C depends on are 2 physical trajectories. The
    protocol itself says row 22's null and no-event owners "share one exit approach".

**Independent re-screen of all 48 base rows (`rescreen.py`).** This is my own trigger replay over the decision streams
of all 720 base runs, using no repo code.
- It finds 133 lost-abeam onsets, a largest onset age below 125 of 114, and a smallest at or above 125 of 136.
- It finds exactly the same 18 diverging owners, ticks and leg ages as the screen, and none in the other 44 rows.
- So the protocol's "other 44 rows are unchanged" rests on a re-derived screen. That premise is supported only by
  the replay plus the 54 bit-identical runs here. Those 44 rows were not run natively under M5.

## 5. Mechanism: PASS (facts reproduced), with a FINDING on the modelled mechanism

All 5 trajectories orbit the north exit at (1.2, 1.0), arrival radius 0.35 m. Each escape fires on the **second**
abeam loss, at a bridge bearing of −89.8° to −90.0°, with the exit −90° (right abeam).

| traj. | t0 (leg age) | pose at t0 (x, y, hdg) | d(t0) | 15 escape ticks: chord / Δheading / d(t0+15) | base same window | reacquire after | exit back in view at d | final bridge | arrival (t0 → arrival) |
|---|---|---|---:|---|---|---:|---:|---:|---|
| 12 change | 985 (166) | 1.551, 0.947, −98.6° | 0.355 | 0.345 m / −45.5° / 0.367 | 0.329 / −54.1° / 0.360 | 38 | 0.698 | 34 | 1072 (87); base 1079 |
| 12 null | 1037 (219) | 0.854, 1.096, 74.7° | 0.359 | 0.346 / −45.7° / 0.369 | 0.330 / −53.9° / 0.361 | 38 | 0.659 | 28, **cut by the deadline** | none: timeout 1118; base timeout 1118 |
| 20 | 998 (136) | 1.158, 1.350, 7.0° | 0.353 | 0.347 / −44.1° / 0.371 | 0.331 / −53.6° / 0.362 | 40 | 0.750 | 34 | 1087 (89); base 1091 |
| 22 | 978 (160) | 1.545, 1.086, −75.9° | 0.356 | 0.349 / −44.7° / 0.373 | 0.332 / −53.0° / 0.367 | 39 | 0.698 | 34 | 1066 (88); base: 3rd loss at 1074, timeout 1118 |
| 40 | 1237 (184) | 1.209, 0.649, −178.5° | 0.351 | 0.348 / −44.4° / 0.369 | 0.330 / −53.7° / 0.359 | 39 | 0.709 | 34 | 1325 (88); base 1331 |

### What the escape did

This section is observed. Inferences are labelled.

- **The "straight" segment is an arc.** For about 7 ticks after the (1, 0) command, the heading keeps turning at the
  hard-turn rate (−3.4 to −3.6° per tick). The rate then decays only to about −2°/tick by t0+14. The fly turns −44° to
  −46° during the 15 escape ticks, against −53° to −54° under the base reacquire turn.
  - The chord is 0.345–0.349 m, not the modelled about 0.38 m.
  - The distance to the exit at the end of the escape is 0.366–0.373 m, only about 0.006–0.009 m more than base.
- **The turn.** The hard right reacquire command is issued while the turn rate is still decaying. The rate falls
  further, to about −1.3°/tick, about 4 ticks into the reacquire, then rebuilds to −3.5°/tick over about 25–35
  ticks.
  - The path therefore swings wide. The distance grows from about 0.37 m to 0.66–0.75 m when the exit re-enters
    view, 38–40 ticks into the reacquire.
  - In base, the exit re-enters view at 0.38–0.39 m.
- **Approach.** From 0.66–0.75 m, pursuit at the maximum turn rate spirals in and enters the disk 34 ticks later.
  Distances are taken at the pose of the tick whose sensed packet first lists the exit as an arrival.
  - **M5 arrivals cross the disk edge steeply:**
    - 12-change: 0.3643 → **0.3458** at 1072;
    - 20: 0.3674 → **0.3465** at 1087;
    - 22: 0.3649 → **0.3459** at 1066;
    - 40: 0.3513 → **0.3312** at 1325.
  - **Base arrivals graze the edge:**
    - 12-change: 0.3512 → **0.3500** at 1079;
    - 20: 0.3502 → **0.3492** at 1091;
    - 40: 0.3502 → **0.3494** at 1331.
    - Row 22 base never enters; it is at 0.387 at its last pose, 1117.
  - **Closest approach.** After t0, the closest approach is the arrival itself. Before arrival, the distance never
    drops below d(t0) (0.351–0.359 m).
- **Interpretation.** The protocol's model was "the straight segment moves the turn circle's centre onto the target".
  What happened is instead a widening of the next lap through controller lag, followed by a spiral approach from
  further out.
  - *Inference:* the fix works through the heading lag that the protocol says it did not model, not through the
    geometry it modelled.
- **Cost of a full escape cycle.** From t0 to arrival takes 87–89 ticks, against 93–94 for the base's next lap in the
  three trajectories that arrived anyway (rows 12-change, 20 and 40).
  - So in those three the escape replaced a lap that would have arrived anyway, and saved only 4–7 ticks of exit leg.
  - Only row 22 converts a failure: the base's second post-loss approach missed at 0.353–0.354 m and orbited a third
    time.
- **Whole-run effects** of the arrival heading on the next leg (the goal) dominate the score changes:
  - **Row 40, −53** = −6 on the exit leg, and −47 on the goal leg. Base pays a 44-tick goal reacquire search
    (1331–1374), which M5 does not.
  - **Row 20, +2** = −4 on the exit leg, and +6 on the goal leg. M5 pays a 15-tick goal reacquire (1087–1101), which
    base does not.
  - **Row 12-change, −7** is all on the exit leg.

### Why row 12 null/own (escape at leg age 219) timed out while row 22 (leg age 160) arrived

Observed:
- **Leg clock.** Both legs started at tick 818, so both deadlines are tick 1118 (818 + 300).
- **Row 22.** The escape fires at 978, leaving **140** ticks. It arrives at 1066, at leg age 248, with 52 ticks to
  spare.
- **Row 12 null.** The escape fires at 1037, leaving only **81** ticks. Its cycle runs exactly like the others: 15
  escape ticks, 38 reacquire ticks, the exit back in view at 0.659 m at tick 1090, then pursuit.
- **Cut by the deadline.** Pursuit is cut off after 28 of the 34 ticks the other four trajectories needed. At the
  deadline the distance is 0.454 m at tick 1117 and 0.439 m at the tick-1118 pose, closing at about 0.014 m/tick.
  The other trajectories were at 0.447–0.467 m at the same point, 28 ticks into the final bridge.
- **No second escape.** The exit stayed in view throughout the final bridge, so there was no further abeam loss.
- **Base for comparison.** At the deadline, base row 12 null was at 0.372 m at tick 1117 and 0.371 m at the tick-1118
  pose, still orbiting. *Inference:* it too would have needed a lap of about 94 ticks, like its siblings, and had
  only 81.
- **Why the escape fired so late.** Row 12 null's **first** abeam loss is at tick 932, at leg age **114**, below the
  125 threshold, so the escape did not fire then. A slow first lap is the reason: 114 ticks of bridging, against 40–87
  in the other trajectories.
  - Leg age 114 equals the screen's `onset_leg_age_max_below_threshold`. The lower edge of the gap that fixed 125 is
    set by the failing orbit's own first loss.
  - *Inference:* row 12 null was about 6–7 ticks short (81 available against 87–89 needed). With a trigger at or
    below 114, the escape would have fired at 932 with 186 ticks left. This audit cannot show whether that would have
    arrived.

## 6. Host speed per row: PASS

| row | ms CPU per total owner tick (launcher metric, reproduced exactly) | ms per recorded tick | base charge (CPU-s) |
|---|---:|---:|---:|
| 12 | 50.11 | 117.9 | M4 1,103.0 (slow regime) |
| 20 | 43.90 | 102.3 | M4 1,169.6 (slow regime) |
| 22 | 45.22 | 101.0 | M4 1,181.1 (slow regime) |
| 40 | 44.72 | 103.0 | M4b 611.4 (45.01) |

- **Below the stop rule.** All rows are below 60 ms, and the fast regime held.
- **Row 12 is about 11% slower** than the other three. The cause is not identifiable. The journal shows docker
  container start/stop (veth) and NVIDIA `NV_ERR_NO_MEMORY` messages spread across the whole 19:03–20:01 window, not
  only row 12.
- **Suspend and AC.** Between 19:00 and 20:25 the journal has no suspend, resume, lid or logind power events, and the
  upower battery history has no state change (the last change is 17:29:54 IST, "charging").
  - **Note:** two `acer_wmi: Unknown function number - 9 - 1` kernel lines at **19:08:26**, 2 min 20 s before the
    launch. In the M4b audit this event accompanied an AC replug. Here upower logged no change, and the launcher
    admits a row only with `ACAD/online` = 1, which it did for all 4 rows.
- **Now.** `ACAD/online` 1; all 16 cpufreq policies at `scaling_max_freq` = `cpuinfo_max_freq` = 4,830,600 with the
  performance governor; boost 1.

## 7. Other observations and faithfulness

- **The verdict is faithful to the pre-registration.** `not supported` with the premise intact is the correct
  mechanical reading, and C is the part that failed.
  - **The RESULT should say P failed only through non-checking.** Row 12's observed −79/−79 meet both signs, and
    neither prediction was contradicted.
  - **The RESULT should not describe the stage as fixing the orbit in general.** It fixed 1 of 2 failing
    trajectories (row 22's 6 owners).
- **Protocol model vs data.** The protocol says "15 ticks at 0.0252 m per tick ≈ 0.38 m … moves the next turn
  circle's centre onto the target".
  - Observed: a 0.345–0.349 m arc with −44° to −46° of turn. The mechanism that worked was different (item 5).
  - The protocol did disclose that heading lag is unmodelled.
- **Row 40.** The protocol says "the orbit accounts for about 204" of row 40's 480. The escape removed only 6 exit-leg
  ticks. Most of the 53-tick change came from avoiding a goal search. The sign was never at risk, as predicted.
- **Effective-sample wording.** "About 7" and "3" count (row, kind) cells. There are 5 and 2 physical
  trajectories. This is a counting basis, not an error, and nothing depends on it.
- **Scope limit on the "44 other rows unchanged" premise.** That premise rests on the replay screen, which my
  independent re-screen reproduces exactly: 18 owners, 133 onsets, 114/136. Native M5 runs were made only for the 4
  named rows.
  - In those rows, the 42 non-diverging and 12 acquisition owners are bit-identical, which supports deterministic
    replay.
  - A screen false negative elsewhere would remain invisible by construction.
- **Threshold wording.** The protocol says 125 sits between "at most 114 ticks for every onset that did not continue
  an orbit and at least 136 for every one that did".
  - The 114 onset is row 12 null's first loss, which *was* followed by another lap and the failing timeout.
  - The wording is accurate only if "continue an orbit" means "is itself a second or later lap's loss".
  - So the trigger is built to fire only on second laps. This is why row 12 null escaped too late.
- **The I check in the analysis is weaker than it looks** for acquisition owners, because of the empty-digest
  `trace_digest`. The raw arrays close that gap.
- **No test or file activity in the worktree after the GO.** No file is newer than `go-decision.json`, and there is no
  `.pytest_cache`.

## Discrepancies with `E/memory-m5-analysis.json` or the protocol

- **Analysis JSON: none.** This is a scripted check (`arrival_and_diff.py`), field by field, of `evaluate.json`
  against the analysis, with 0 differences. It covers:
  - S, I, C and P and the verdict;
  - the tally (6/4/4) and determinism (2/2);
  - the readings of the 4 rows;
  - the change, null and no-event contrasts of every row;
  - each prediction's observed value and checked flag;
  - for all 60 owners: first escape tick, escape starts, continuation, goal, failure reason, base goal and
    `identical_to_base`.
- **Protocol, escape geometry.** The modelled straight run is "≈ 0.38 m" at 0.0252 m/tick. Observed: a 0.345–0.349 m
  chord with −44° to −46° heading change, and speed 0.0226–0.0253 m/tick.
- **Protocol, row 40 orbit "about 204" ticks of the 480.** The escape changed the contrast by 53 (−480 → −427), and
  only 6 of those ticks came from the exit leg.
- **Protocol, row wall time.** "About 15 min per row, 1 h in all": observed 15.0–17.9 min per row, 66.8 min in all.
- **Present in the analysis JSON but not anticipated by the protocol.** Row 20's 7 diverging owners got 2 ticks
  slower (`continuation_ticks` 423 against `base_continuation_ticks` 421). Row 20's descriptive null own−swapped
  changes from 197 to 199. The protocol presents the escape as a repair. In row 20 it is a small cost: −4 ticks on the
  exit leg and a new 15-tick goal search.
- **Counting basis (not discrepancies).** The protocol counts "about 7" trajectories and "3" failing ones by
  (row, kind) cell. Physically there are 5 and 2.

## Summary

| item | result |
|---|---|
| 1 Identity and governance | PASS |
| 2 Receipts and ledger | PASS (M5 2,661.086 CPU-s; memory 39,868.087 / 43,200; aggregate 11.977 CPU-h) |
| 3 Reproduction | PASS (byte-identical, `5f0d3017…`) |
| 4 Re-derivation | PASS (S, I true; C, P false; `not supported`; 54 runs bit-identical; pre-divergence identical up to t0; independent 720-owner re-screen gives the same 18) |
| 5 Mechanism | PASS, with a FINDING: the escape is an arc that widens the next lap through controller lag. Row 12 null had 81 ticks left and needed 87–89 |
| 6 Host speed | PASS (43.9–50.1 ms/tick; no suspend or AC change; acer_wmi note at 19:08) |
| 7 Faithfulness | PASS WITH NOTES (P unchecked, not unmet; the protocol's mechanism model is not what happened; trajectory counts) |
