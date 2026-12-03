> **AI audit, not human acceptance.** Independent read-only audit by a Claude subagent on 2026-12-03. Its helper
> scripts and derived JSON live in a session scratchpad and may not be retained; every check can be re-run from the
> raw evidence.

# memory-M4b independent read-only audit (block 1, the remaining 24 rows; completes the 48-row census)

Auditor: independent read-only pass, 2026-12-03. I modified nothing in the repo or the evidence tree (the worktree
is still clean at `84c3b02c`). I ran no pytest and no simulation. The only repo program I ran was
`scripts/analyze_memory_m4b.py` to a scratch `--output` (24.4 CPU-s). Everything else is my own numpy/JSON readers
in the scratchpad (`a1_identity.py`, `derive.py`, `evaluate.py`, `ledger.py`, `cpu.py`, `reports.py`, `near.py`,
`legs.py`; per-row derived JSON in `derived/rNN-<prefix>.json`, including all 24 M4 rows for the census).

`derive.py` re-derives everything from `events.jsonl`, `manifest.json` and `chunks/*.npz`. It does not import
`analyze_memory_m3`, `analyze_memory_m4` or `memory_search_sides`. It uses `report.json` only to cross-check, and maps
kind and condition from each run's own manifest (`memory_case.kind`) and `memory_selector_configured` event.
Array identity is checked by the zip directory's size + CRC32 of every npz member in every chunk (the npz members are
stored uncompressed), plus full byte equality of the small arrays (pose, next_pose, action, control, sensors,
reward, raw_output, eyes, revision, population_stats, simulation_time). Cameras and `encoded_input` are therefore
compared by CRC32 + size, not byte-for-byte (disclosed; 32-bit check, but the pose/action bytes they derive from
are compared in full).

Paths: repo `R=/home/utkarsh/Work/shraddha/palimpsest/.worktrees/memory-m4b` (HEAD `84c3b02c`), evidence
`E=/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence`.

---

## 1. Identity and governance: PASS WITH NOTES

- **Rows.** `census_order()` = `random.Random(20261203)` shuffle of range(48). `census_order()[24:48]` =
  [4, 16, 14, 29, 38, 43, 37, 42, 35, 9, 28, 27, 40, 41, 47, 23, 34, 5, 44, 17, 19, 11, 2, 8]. This equals the plan
  JSON `rows` and `launch_order.order`, the MANIFEST, and `rows_sorted`; it is disjoint from M4's 24 and the union is
  0–47.
  - Composition re-derived from the probe: local_cue 8 same / 3 avoid, paired_cue 5 same / 8 avoid (11 avoid, 13
    same), as registered.
  - Plan `predictions_change_kind` equals the signs I recompute from the probe for all 24 rows (35 "<0", 13 "0").
- **Evidence directories.** Exactly 24 `memory-m4b-rNN` directories, each containing only `go-M4b-rNN.json`,
  `receipt/`, `family/` and `.palimpsest-storage.lock`. Other M4b-named entries: `memory-m4b-batch/` and
  `memory-m4b-analysis.json` only.
- **Decision files.**
  - `go-decision.pre-resume-80cfa8db3435.json`: sha256 `80cfa8db3435b284…86df` (matches its name).
  - `go-decision.json`: sha256 `525041c9f6b20359…e069`.
  - The edited decision differs from the original **only by one added key, `note`**, appended last: same key order,
    every other value equal, and the original text is an exact prefix of the edited text up to the closing brace.
    Both files are exactly `json.dumps(obj, indent=1)+'\n'`.
  - `reviewed_halted_rows` is `[]` in both. `current_tree_head` = `84c3b02cd784…` in both.
- **Decision hashes.** All 7 (protocol json `221f4836…`, protocol md `a060a8c7…`, MANIFEST `303f4aa7…`, runtime
  `55d4cdf5…`, analysis `15f7b8d9…`, probe `1f9e3007…`, launcher `67453067…`) equal both `git show 84c3b02:` and the
  working tree.
- **MANIFEST pins.** All 26 pins match both 84c3b02 and the working tree.
- **Per-row GO records.** 24/24 exact dict equality to decision minus `note`/`reviewed_halted_rows`, plus
  `stage=memory-M4b-rNN`, `row=NN`, `batch_decision_sha256`.
  - Row 4 pins `80cfa8db…` (the pre-edit decision). The other 23 rows pin `525041c9…` (the edited decision).
    Because row 16's GO (written 10:30:22) pins `525041c9…`, and that is still the file's hash, the note has not
    changed since the resume.
  - Every GO file's mtime is at or before its row's `launch` event; every `report.json` mtime is between its launch and
    `done` events.
- **Code identity.** All 360 runs (24 × 15) have exactly one `environment` event whose `source_sha256` (93 src files)
  equals `git show 84c3b02:` for every file; `lock_sha256` = the `uv.lock` pin. `memory_runtime` = `v2-reacquire-v1`
  in all 360 manifests. Each report's `input_hash_ledger` (27 files) equals 84c3b02.
- **Reports.** All 24: status complete, `infrastructure_stop` null, `unattempted` [], errors [], failed_gates [],
  retries 0, 15 owners (3 acquired + 12 scored), all `raw_audit_pass` true, `source_identity_unchanged` true, stage
  `memory-M4` (disclosed driver stage), protocol `e0e73aa5…`, family row = NN, block 1. Receipt commands carry the
  right `--row`, `--output` and `--phase-root`. All receipt `stderr.log` are empty.
- **Batch log** (`batch.jsonl`, IST):
  - 12-02 23:47:49 `dry-run` row 4; 23:47:54 `launch` row 4; 12-03 00:06:12 `done` (rc 0, receipt_ok),
    `host-speed` 64.068, `halt` "slow host regime". `HALT-1-r4-slow.json` (mtime 00:06:12) holds exactly that halt;
    `launcher.out` = "HALT: slow host regime".
  - 12-03 10:30:17 `dry-run` row 16; 10:30:22 `launch` row 16; then 23 `launch`/`done`/`host-speed` triplets in
    registered order (16 … 8), each rc 0 and receipt_ok true; row 4 was not relaunched (skipped on its good receipt);
    15:52:09 `batch-complete`. No other halt; no `HALT` file now.
  - **Discrepancy with the stated history:** the resume relaunch was at **10:30:17–10:30:22**, not "~10:34". The note
    says it was "written ~10:35 IST", but `go-decision.json` has mtime **10:30:05** and was already pinned by row 16 at
    10:30:22. The pre-resume copy has mtime 10:29:47 (a copy, not the original file's mtime). The order of events is
    consistent; only the stated clock times are off by ~5 min.
- **Resume conditions (protocol: one resume after "slow host regime", only if the cause is identified from the
  journal or upower history and removed, evidence in the note).**
  - The note exists, says "Resume 1 of 1", records the halt figure, the identified proximate cause (every cpufreq
    policy's `scaling_max_freq` at 3,201,000 vs `cpuinfo_max_freq` 4,830,600), its removal (after the suspend all 16
    policies at 4,830,600 and a 4.64 GHz spin), AC checks, and the integrity trail. It honestly states the clamp's
    source was **not** identified.
  - Journal corroboration I found: `sudo tee …/policy{0..15}/scaling_max_freq` at 01:19:06; `acer_wmi` events at
    01:20:18 and 01:20:58 with upower discharging 01:20:19 → charging 01:20:59 (the AC replug); `Lid closed` →
    suspend at 01:41:03. Precisely there were **two** suspends: 01:41:03–01:41:44 (44 s), then 01:42:08–10:28:30
    (lid opened 10:28:29). The note's "01:41–10:28" glosses over the 44-s wake. Now: all 16 policies read 4,830,600,
    boost 1, amd_pstate active, platform_profile performance, ACAD/online 1.
  - The clamp readings themselves (at the halt, 01:07, 01:19, 01:21) came from sysfs, not from the journal or upower,
    and are not preserved anywhere except the note; I cannot verify them. Upower shows the machine on battery during
    the suspend (97% → 91%) and AC again from 10:29:31.
  - **DEVIATION (disclosed):** the protocol allows the resume "only if the cause is identified from the journal or
    upower history and removed". The journal and upower corroborate the operator's actions and the suspend, but not
    the cause: the clamp was seen only in sysfs readings that survive nowhere except the operator's own note, and the
    note states that its origin is not identified. The resume therefore deviates from the rule as written. The
    conditions are documented in the note, and the "removed" half is evidenced by the next 23 rows (40.3–53.8
    ms/tick, all below 60). Whether the deviation is acceptable is the owner's call.
  - **Attestation limit.** The pre-edit decision bytes (`80cfa8db…`) are attested only by row 4's own
    `go-M4b-r4.json`, a mutable file in the evidence tree. No ledger row or batch-log event carries a decision hash
    (the dry-run printed its GO to stdout only). The chain is internally consistent but not independently attested.

## 2. Receipts and ledger: PASS

All 24 receipts are complete and drained, with returncode 0 and `survivors_killed` []. Every stage has exactly one
`reserved` and one `charged` ledger row (48 rows, ledger indices 115–162, the last 48 lines; no non-M4b rows after
the first M4b reservation). Each charge equals the receipt `cpu_seconds` (6 rows differ only by float formatting,
max 1.1e-13). Every row binds lane memory, `protocol_sha256` `221f4836…` (the M4b protocol JSON), its own GO path and
receipt dir. The first reservation records `lane_charged_before` 22,870.012848, matching the protocol.

| row | launch | CPU-s | wall s | ms/tick | | row | launch | CPU-s | wall s | ms/tick |
|---|---|---:|---:|---:|---|---|---|---:|---:|---:|
| 4 | 23:47 | 864.2 | 1098 | **64.07** | | 27 | 12:43 | 580.2 | 823 | 40.92 |
| 16 | 10:30 | 559.3 | 788 | 40.67 | | 40 | 12:57 | 611.4 | 900 | 45.01 |
| 14 | 10:43 | 541.2 | 766 | 41.53 | | 41 | 13:12 | 592.3 | 854 | 44.74 |
| 29 | 10:56 | 548.4 | 771 | 41.55 | | 47 | 13:26 | 553.0 | 768 | 43.70 |
| 38 | 11:09 | 563.3 | 804 | 41.91 | | 23 | 13:39 | 574.4 | 811 | 42.72 |
| 43 | 11:22 | 595.0 | 866 | 40.88 | | 34 | 13:53 | 561.3 | 789 | 42.60 |
| 37 | 11:37 | 577.6 | 808 | 41.18 | | 5 | 14:06 | 573.5 | 830 | 42.52 |
| 42 | 11:50 | 578.3 | 830 | 40.82 | | 44 | 14:20 | 584.1 | 854 | 44.68 |
| 35 | 12:04 | 564.5 | 794 | 42.15 | | 17 | 14:34 | 555.8 | 817 | 40.34 |
| 9 | 12:17 | 571.7 | 806 | 40.62 | | 19 | 14:47 | 617.1 | 884 | 45.88 |
| 28 | 12:30 | 558.7 | 770 | 45.36 | | 11 | 15:02 | 631.1 | 946 | **50.57** |
| | | | | | | 2 | 15:18 | 657.2 | 963 | 47.94 |
| | | | | | | 8 | 15:34 | 723.3 | 1060 | **53.79** |

- **M4b total: 14,336.988 CPU-s (3.98 CPU-h)**, against about 14k expected (+2.4%). Row 4 alone cost 864 (vs a
  ~560–580 fast-regime row): the clamp cost ~290 CPU-s.
- **Memory lane after M4b: 55 charged rows, 37,207.001 of 43,200 CPU-s (86.1%); 5,993 left**, i.e. room for only 3
  more worst-case (1,800) reservations. Every M4b row was admitted with margin (last reservation: 36,483.68 + 1,800).
- **All ledger stages: 82 charged rows, 40,457.090 CPU-s (11.24 CPU-h)** = 26,120.102 before + 14,336.988. The
  protocol's second aggregate ("about 8.55 of 24 CPU-h now, rising to about 12.5") becomes ≈ 8.55 + 3.98 = 12.53.
- Pre-existing ledger oddities outside M4b (not M4b defects): stage `S1` has 2 reserved / 2 charged, and `v3-prior`
  has a charged row with no reservation (82 charged vs 81 reserved overall).

## 3. Reproducing the analysis: PASS

`scripts/analyze_memory_m4b.py docs/reports/memory-m4/commitment-probe-block1.json E --output <scratch>` (rc 0,
24.4 CPU-s) is **byte-identical** to `E/memory-m4b-analysis.json` (`cmp` clean). Both sha256
**`87bd2f14601e720bd987721ecf6f0db8f14c93098cade64b2a97860d5db58d65`**. The worktree stayed clean.

Analysis summary:
- **Primary (24 M4b rows):** 24 complete; CP95 [0.858, 1.000]; probe/native 288/288; signed 35 specified / 35 checked
  / 35 met; 24/24 rows with all substantive met; determinism 13/13; searches 60 / 7 / 1721; 0 screen errors.
- **Secondary (48-row census):** 46 complete + 2 "incomplete: descriptive only" (M4 rows 12, 22); CP95
  [0.857, 0.995]; probe/native 576/576; signed 72 specified / 68 checked / 68 met; 46/46 rows; determinism 24/24;
  searches 132 / 19 / 4193. These are exactly M4 + M4b (37+35, 33+35, 11+13, 72+60, 12+7, 2472+1721).

## 4. Independent re-derivation from raw records: PASS

- **Run mapping.** All 360 runs mapped from manifest + selector event; equals the report's run_ids in every row.
- **First route commitment vs probe.** 288/288 agree (first `memory_decision` of kind `memory_commitment`, its
  `route_id` vs the probe). For the change kind, "commit `subject_id` == case `closure_subject_id`" equals the probe's
  `closure` flag in all 96 cells.
- **Scores.** For all 288 cells my continuation (`episode_finished.tick − application_restored.tick`), goal
  (`outcome.reason == 'goal'`), score (continuation if goal else 900) and full `route_commits` list equal the report.
  All 288 reached the goal; **0 `runtime_failure` events, 0 `waypoint_timeout`** anywhere in M4b. Max continuation is
  800 (row 40 change/swapped), 100 below the 900 cap.
- **G-sham.** 72/72 (row × kind) pairs: every chunk member equal except `latency` and `step_latency`; event streams
  equal in count and content except exactly these paths: `chunk.sha256`, diagnostics `free_bytes`/`available_bytes`,
  `memory_selector_configured.selector.condition`, `memory_inspected.memory.selector.condition` and
  `.hashes.selector`, and the initial `snapshot_registered` `sha256`/`snapshot_id`. (Same set as the M4 audit.)
- **No-event identity.** 24/24 rows: own vs no-U, swapped and sham equal in every array except latency; events
  differ only in selector/U provenance (`u.payload`, `payload_sha256`, `u.provenance.*`, `hashes.u`,
  `selector.provenance_sha256`) plus the sham-allowed fields. All no-event contrasts are 0.
- **Contrasts and predictions.** My change, null and no-event contrasts equal the analysis in all 24 rows. Signs:

| row | pattern | own−no-U (pred) | own−swapped (pred) | | row | pattern | own−no-U (pred) | own−swapped (pred) |
|---|---|---:|---:|---|---|---|---:|---:|
| 4 | avoid | −295 (<0) | −295 (<0) | | 27 | avoid | −343 | −343 |
| 16 | same | 0 (0) | −321 (<0) | | 40 | same | 0 | **−480** |
| 14 | same | 0 | −327 | | 41 | same | 0 | **−173** |
| 29 | same | 0 | −302 | | 47 | avoid | −305 | −305 |
| 38 | same | 0 | −318 | | 23 | avoid | −324 | −324 |
| 43 | avoid | −346 | −346 | | 34 | same | 0 | −320 |
| 37 | avoid | −314 | −314 | | 5 | avoid | −282 | −282 |
| 42 | avoid | −349 | −349 | | 44 | same | 0 | −232 |
| 35 | same | 0 | −324 | | 17 | same | 0 | −321 |
| 9 | avoid | −308 | −308 | | 19 | avoid | −322 | −322 |
| 28 | same | 0 | −271 | | 11 | same | 0 | −302 |
| | | | | | 2 | same | 0 | −352 |
| | | | | | 8 | avoid | −298 | −298 |

- **Tally.** 35 signed specified, 35 checked, 35 met; determinism 13 checked, 13 met. Census: 72 / 68 / 68 and
  24 / 24 (M4's rows 12 and 22 would also meet their 4 unchecked signs).
- **Independence.** In all 11 avoid rows change/no-U and change/swapped share one trace_digest; in all 13 same rows
  change/own and change/no-U do. The 35 met checks are **24 independent closure trajectories** (11 + 13); the census's
  68 are **46** (22 + 24), as the protocol anticipated ("up to 46").
- **Physical trajectory structure.** Every M4b row collapses its 12 condition runs to exactly 4 distinct pose+action
  trajectories. Same rows: {change own, no-U, sham}, {change swapped}, {null own, sham + all 4 no-event}, {null
  swapped}. Avoid rows: {change no-U, swapped}, {change own, sham}, {null no-U, swapped + all 4 no-event}, {null own,
  sham}.
- **Mechanism of the two atypical contrasts (legs from per-tick supervisor state):**
  - **Row 40, −480** = −281 (z-inspection 54 + retreat 197 + return 30: swapped's closure detour) + 1 (route legs) −
    **204 (a-exit leg: own 74 ticks vs swapped 278)** + 4 (exit-to-goal). About 204 of the 480 is a 2-lap exit
    orbit in change/swapped (item 7), not the memory mechanism.
  - **Row 41, −173** = −285 (detour) + 5 (route) + 48 (exit: own 75 vs swapped 27) + 59 (goal: own 110 vs swapped
    51). Own and no-U pay an exit search (22 ticks) and a long-way goal search (48 ticks) that swapped's route avoids.
    The sign is still met; the magnitude is reduced by searches.

## 5. Searches: PASS (reproduced), with the interpretation NOTE

Episodes grouped independently from `memory_reacquire` decisions (consecutive ticks, same landmark). Episode start
pose located by matching the decision's own `route_anchor.xy` to the recorded pose array (all 83 episodes, sham
included, matched to < 1e-4 m). Target bearing from case landmarks vs recorded yaw. Chosen side taken from the
**realised** yaw change integrated over the episode; it agrees with the rule's `bearing[1]` side in 83/83.

| | episodes | long-way | ticks |
|---|---:|---:|---:|
| M4b registered (`distinct_*`, excludes sham only) | **60** | **7** | **1721** |
| M4b dedup within kind by trace_digest | 33 | 5 | 963 |
| M4b physically distinct (byte-identical pose+action within a row) | **26** | **5 (19%)** | **770** |
| Census registered | 132 | 19 | 4193 |
| Census dedup within kind | 74 | 13 | 2365 |
| Census physically distinct | **58** | **12 (21%)** | **1846** |

All per-row registered triples equal the analysis. The M4 part of my census dedup (41/8/1402 and 32/7/1076) equals
the M4 audit's figures exactly.

- **Rows with searches:** 29, 38, 43, 35, 40, 41, 34, 5, 44, 11, 8 (11 of 24). Physically distinct long-way: row 35
  null/swapped (goal +115.6°), row 38 null/swapped (+98.3°), row 40 change own≡no-U≡sham (+104.0°) and change/swapped
  (+122.7°), row 41 change own≡no-U≡sham (+106.5°).
- **Pattern, as in M4:** all long-way episodes are goal searches at the route exit with the goal behind-left
  (+98° to +123°) and a right turn (realised −156° to −175°). All 34 non-sham exit-waypoint searches went the short
  way (target abeam right, −90° to −94°). 19 goal searches went the short way, including 10 (rows 40, 41 null and
  no-event) that turned **left** at bearings +90.4° and +92.8° after a right-turn exit search; so the side choice
  flips somewhere between +92.8° and +98.3°.
- **NOTE:** as in M4, `distinct_*` counts byte-identical replicated trajectories (no-event ×3, null replicas equal to
  no-event, change no-U ≡ swapped or own ≡ no-U). Row 40 alone is 17 registered episodes but 7 physical.

## 6. Host speed per row: PASS WITH NOTES (a late-batch slowdown, not explained by tick counts)

- **Rule reproduced.** Charged CPU / Σ `total_ticks` × 1000 equals the batch log's `host-speed` for all 24 rows (to
  float precision). Range: row 4 **64.07** (halted, > 60); rows 16 … 17 (10:30–14:47) 40.3–45.4; rows 19, 11, 2, 8
  (14:47–15:52) **45.9, 50.6, 47.9, 53.8**. No row after the resume exceeded 60; row 8 reached 89.6% of the threshold.
- **Rows 11 and 8 are not explained by fewer ticks or fixed overhead.** Σ total_ticks spans only 12,318–14,552 across
  the 23 post-resume rows. Row 8 has 13,448 ticks (row 5: 13,490 → 42.5 ms; row 4: 13,489). Row 28 has the fewest
  ticks (12,318) and was 45.4. Like-for-like measures rise with the slow rows:

  | rows (launch) | acquisition CPU / tick | median policy latency | median step latency | parent CPU-s |
  |---|---:|---:|---:|---:|
  | 16 … 17 (10:30–14:34), 19 rows | 65.4–71.6 ms | 19.1–19.8 ms | 3.94–3.99 ms | 29–36 |
  | 19 (14:47) | 78.2 | 20.0 | 4.08 | 35 |
  | 11 (15:02) | 80.4 | 22.4 | 4.13 | 34 |
  | 2 (15:18) | 76.8 | 22.2 | 4.09 | 36 |
  | 8 (15:34) | 84.4 | 23.8 | 4.31 | 39 |
  | 4 (23:47, clamped) | 103.1 | 26.8 | 4.51 | 51 |

  The acquisition prefixes (636–727 ticks, the same work in every row) cost 14–25% more per tick than the 67.3 ms
  median of the earlier rows, and the per-call policy latency rose 3% (row 19) to 22% (row 8). This is a host-side
  throughput loss starting ~14:47 and still worsening at the end. One acquisition owner (row 11 no-event, 636 ticks)
  took 113.8 s, 0.179 s/tick of worker wall time against 0.098–0.150 for every other M4b acquisition.
- **Not power source, not suspend.** `journalctl -b` shows no suspend, lid or `acer_wmi` event between 10:29 and
  16:30. Upower charge history: charging 92% → 100% (10:29–10:53), one `pending-charge 81%` sample at 11:01:12
  (immediately back to `fully-charged` 100% at 11:01:42, during row 29, which was a normal 41.6 ms), then no state
  change through 16:30. Current: ACAD 1, platform_profile performance, all 16 policies max 4,830,600.
- **Coincident interactive use (likely cause, not proven).** The journal shows the owner's session becoming active
  exactly then: terminals + Brave + Chromium launched 14:48:47–14:49:10 (row 19 launched 14:47:56), a Bluetooth audio
  device connected 15:01:31 (row 11 launched 15:02:40), Spotify launched 15:05:59 and core-dumped twice (15:06:07,
  15:06:37). CPU contention (shared cores/SMT, cache, boost budget) would raise cgroup CPU per tick as observed, and
  the rise in step latency (single-threaded physics) as well as policy latency points to a general throughput loss,
  not a policy-specific one. This is consistent with, not proof of, contention from interactive use.
- **Outputs unaffected.** The runtime is tick-based; G-sham, no-event identity and 288/288 commitments hold in rows
  19/11/2/8 as everywhere.

## 7. Pre-named near-geometry rows and exit orbits: PASS WITH A FINDING

Exit-leg metric: for every owner, the ticks its exit waypoint was active (from per-tick `memory_inspected`
supervisor state), the arrival tick, and the distance of the pre-control `route_anchor` (the position the 0.35 m
arrival test uses) to the exit. Validated on M4: rows 22 and 12 give 301 active ticks, no arrival, closest approaches
**0.353** and **0.357** m and reacquire starts 881/978/1074 and 932/1037, exactly the M4 audit's figures.

| row | named leg (detour, exit) | owners on it | exit ticks active | exit reacquire | outcome |
|---|---|---:|---|---|---|
| 8 | (0.6, 1.2), (1.1, 1.0) | 6 | 10–15 | none | all arrive at 0.346–0.348 m; complete |
| 29 | (0.6, 1.2), (1.1, 1.0) | 11 | 10–15 | none | all arrive; complete |
| 9 | (0.6, 1.2), (1.3, 1.0) | 6 | 30–45 | none | all arrive; complete |
| 11 | (0.6, 1.25), (1.2, 1.0) | 1 (null/swapped) | 64 | one 21-tick short-way search (start 0.455 m) | arrives at 837; complete |
| 14 | (0.7, 1.2), (1.2, 1.0) | 1 (null/swapped) | 17 | none | arrives; complete |

None of the five named rows came near the M4 limit cycle.

**Finding: the limit cycle did occur in an un-named row, 22 ticks from a timeout.** Row 40 change/swapped, on leg
detour (0.7, 1.25), exit (1.2, 1.0) (the a-side here is north):
- the a-exit became active at 1053 (deadline tick 1353); the fly passed it at 0.3533 m (1136) and 0.3502 m (1235, 0.2 mm
  outside the 0.35 m disk), with reacquire episodes 1140 (47 t) and 1237 (48 t), both short-way right at −90°;
- it arrived on the third pass at **1331, after 278 of the 300 allowed ticks**, then made a long-way goal search;
- that is the longest exit leg of any completing owner in the 48-row census (M4 row 12 change/own 260; M4 row 20
  229), and supplies ~204 of row 40's −480 contrast;
- the same leg geometry appears in M4 row 13 (null/own: 88 active ticks, 29-tick search) and in row 41 here (one
  short search, 71–75 ticks).

So the exit-orbit failure mode is not confined to the (0.6, 1.2)/(1.2, 1.0) geometry the protocol defined as
at-risk; the pre-named near list did not include this leg.

**North/south asymmetry (all 48 rows, sham excluded).** Exit legs were visited 216 times on the north side (exit
y = +1.0) and 216 times on the south side (y = −1.0) across the census. **All 68 legs with an exit search and all 13
legs with > 150 active exit ticks are north; the south side has 0 of either.** Every exit search had the target
abeam right (about −90°) and turned right. The exact mirror of the at-risk leg, (0.6, −1.2)/(1.2, −1.0), was visited 8
times (M4b row 11) with no search. So the exit-orbit mode is specific to the north side in this census. The protocol's
at-risk definition and near list are all north legs, so this sharpens rather than contradicts the row 40 finding: the
missing leg was a north leg. **No `waypoint_timeout` anywhere in M4b** (0/288 cells, 0
events), so no reading changes and the protocol's "new geometry" reporting trigger did not fire, but row 40 was one
lap short of being the first M4b incomplete row.

## 8. Deadline headroom: PASS

- **Conditions (150 s internal):** max worker 98.2 s (owner 98.9 s), row 40 change/swapped (800 continuation
  ticks) = **65.5%**; next row 8 change/no-U 93.5 s, row 4 change/swapped 93.2 s (clamped regime). M4's max was 128.6
  s (85.7%).
- **Acquisitions (180 s internal):** max 113.8 s (row 11 no-event) = 63.2% (M4: 142.7 s, 79.3%).
- **Stage:** max wall 1,097.6 s (row 4) against 1,740 internal and RuntimeMaxSec 1,795.
- **Counterfactual (estimate):** row 40 change/swapped ran at ~0.123 s per continuation tick. At row 4's clamped rate
  (~0.179 s/tick for its 522-tick swapped owner) the same 800-tick owner would take ~143 s (95% of 150); at M4's slow
  regime (0.24–0.27 s/tick) ~190–215 s, past the deadline. The per-tick stop rule was the right guard; had row 40
  been the probe row instead of row 4, the clamped host would have come within a few seconds of the condition deadline.

## 9. Other observations

- **Row 4 kept its reading**, as the protocol fixes; its outputs pass every control. It is the only row run in the
  clamped regime.
- **Battery during the halt window.** Upower shows a battery episode at 22:34–22:39 on 12-02 (99% → 97% discharging,
  then charging), about 70 min before the GO, consistent with the protocol's disclosure that `ACAD/online` read 0
  once during review. During row 4 (23:47–00:06) upower reported `charging` at 100% continuously (22:39 → 01:20), not
  `fully-charged`; rows 16/14 were fast while also `charging`, so this state alone does not explain the clamp.
- **The machine was on battery during the 8.8-h suspend** (01:41:43 97% discharging → 10:28:30 91%), i.e. AC was
  removed between 01:20:59 and 01:41:43; AC returned at 10:29:31, before the 10:30:17 relaunch.
- **The census interval** (46/48, CP95 [0.857, 0.995]) describes a finite, fully enumerated population; the RESULT
  must say so, as the protocol requires.
- **Memory lane headroom is now 5,993 CPU-s.** Any further memory stage needs a lane decision first.
- **MANIFEST pre-launch item 3 (no tests in this worktree after the GO).** `find R -path R/.git -prune -o -newermt
  '2026-12-02 23:40' -print` returns nothing; there is no `.pytest_cache` and no `__pycache__` newer than the GO. No
  evidence of tests (or any file write) in the worktree after the GO.
- **Latent one-tick offset in a pinned script (no effect here).** `memory_search_sides.pose_at(t)` reads the pose at
  revision t+1, but the rule's pre-control `route_anchor` at tick t equals the recorded pose at revision t+2 (row 9:
  the anchor at 906 is 0.3432 m from the exit, as is the pose at revision 908; revision 907 is 0.3507). It does not
  matter here: every M4b search bearing has magnitude 90.0°–122.7°, at least 57° from the 0°/180° side boundaries
  (far more than one tick of yaw), and all registered triples equal my anchor-matched recount.

---

## Discrepancies found

1. **None** in identity, GO records, decision hashes, manifest pins, code identity, receipts, ledger, analysis
   reproduction, commitments, controls, scores, contrasts, prediction tallies or registered search totals.
2. **Timing in the narrative:** resume relaunch 10:30:17 (dry-run) / 10:30:22 (launch), not ~10:34; the note says
   "written ~10:35" but the edited decision's mtime is 10:30:05 and row 16 pinned it at 10:30:22. Two suspends
   (01:41:03–01:41:44, 01:42:08–10:28:30), not one.
3. **Governance deviation (disclosed in the note):** the resume rule requires the cause to be identified from the
   journal or upower history; the clamp was seen only in sysfs readings recorded in the operator's note, and its
   source is stated as not identified. The pre-edit decision bytes are attested only by row 4's mutable GO file.
4. **Host:** a second, milder slowdown from ~14:47 (rows 19, 11, 2, 8: 45.9 → 53.8 ms/tick; acquisition CPU/tick
   +14–25%, policy latency +3–22%), not explained by tick counts, coincident with interactive use; AC and no
   suspend throughout.
5. **Geometry finding:** row 40 change/swapped orbited the exit twice on an un-named leg (0.7, 1.25)/(1.2, 1.0) and
   arrived after 278 of 300 ticks; row 40's −480 includes ~204 ticks of orbit. No waypoint_timeout in M4b. All exit
   searches and orbits in the 48-row census are on north exits (0 of 216 south leg visits).
6. **Interpretive:** registered searches 60 / 7 / 1721 are 26 / 5 / 770 physically distinct (census 132 / 19 / 4193
   → 58 / 12 / 1846); 35/35 met is 24 independent closure trajectories (census 68/68 → 46).

## Summary

| Item | Verdict | Key evidence |
|---|---|---|
| 1 Identity/governance | PASS WITH NOTES | rows = `census_order()[24:48]`; 24 GO = decision + row (row 4 pins `80cfa8db…`, 23 pin `525041c9…`); edited decision = original + `note` only; 7 hashes + 26 pins match 84c3b02; 360 runs' source matches 84c3b02; halt → dry-run → resume → batch-complete; note timing off by ~5 min; resume deviates from the "cause identified from journal/upower" rule (disclosed) |
| 2 Receipts/ledger | PASS | 24 complete, drained, rc 0; 1 reserved + 1 charged each, charge = receipt; M4b 14,336.988 CPU-s; memory lane 37,207.001 / 43,200; all stages 40,457.09 (11.24 CPU-h) |
| 3 Analysis reproduction | PASS | byte-identical; sha `87bd2f14…8d65` |
| 4 Raw re-derivation | PASS | 288/288 commitments and closure flags; 288/288 scores and commit lists; G-sham 72/72; no-event identity 24/24; contrasts equal in all rows; 35/35 signed, 13/13 determinism; 24 independent trajectories |
| 5 Searches | PASS (note) | 60 / 7 / 1721 reproduced; within-kind 33 / 5 / 963; physical 26 / 5 / 770; census physical 58 / 12 / 1846; all long-way are goal searches behind-left turning right |
| 6 Host speed | PASS WITH NOTES | per-row rule reproduced; late slowdown to 53.8 ms (rows 19/11/2/8) is host-side, not tick count; no suspend, AC on |
| 7 Near-geometry | PASS WITH A FINDING | rows 8/29/9/11/14 clean; no waypoint_timeout; row 40 change/swapped 2-lap orbit, 278/300 ticks, on an un-named north leg; all census exit searches/orbits are north |
| 8 Deadline headroom | PASS | max condition 98.2 / 150 s (65.5%), acquisition 113.8 / 180 s; stage 1,098 / 1,740 s |

**Verdict: PASS WITH NOTES.** The analysis output, every primary measure and every control are reproduced from the
raw records, and the halt/resume trail is intact and hash-consistent. The notes cover a ~5-min misstatement of the
resume times, a resume that deviates from the rule's "cause identified from journal/upower" wording (disclosed in
the note; acceptability is the owner's call), a second host slowdown
in the last four rows that the stop rule tolerated, and an exit-orbit near-miss (row 40) on a geometry the protocol
did not name. None changes a reading.
