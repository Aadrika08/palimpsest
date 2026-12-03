# Research run, December 2026: findings

Written 2026-12-02. The run covers stages v5–v10 (navigation) and memory M0, M1-smoke, M1, M2, M3, M4, M4b and M5 (M2–M4 added the same day; M4b and M5 on 2026-12-03).

**Governance.** Stage decisions up to v5-S1 were the owner's. From 2026-12-01 they were Claude's, under the owner's
delegation ("decide yourself for go and no-go this point onwards"). Every stage had:

- a frozen protocol and an execution manifest;
- at least one independent AI review before it ran;
- one attempt;
- an independent read-only audit afterwards, except M1-smoke, which has no recorded audit. The memory hazard
  screen in section 2 is a post-hoc script with no RESULT and no audit.

Reviews and audits are AI review, not human acceptance. Thresholds were never relaxed and no paid compute was used.
**No capability or qualification claim is made.**

## 1. Navigation: DAgger-style advice collapses the student's heading, and the initialisation seed decides it

**Setting.** The student is the connectome-constrained FLYNN controller on the MaleCNS-reduced original topology. Its
recurrent weights are frozen; the encoder and readout are trained. It is trained on the v4 matched clock (1,440
updates × 32 rows) with Adam (lr 1e-3, gradient cap 1). There are two corpora:

- the old corpus: teacher and recovery rows, 2,117 rows;
- the augmented corpus: the old corpus plus 5,080 advice rows that the analytic teacher labelled on learner-visited
  states.

**Measure.** The open-loop collapse detector G1 is computed on recorded-dev rows 1008–1011 and calibrated on v4's
checkpoints. A model passes when its heading circular-std ratio is ≥ 0.5 and its correlation with the target is > 0.

| Stage | Question | Outcome |
| --- | --- | --- |
| v5 (A0, S1) | Do recovery-label filtering (R1), 4× updates or both fix the collapse? | Not on every seed. R1 lowers velocity error, but heading stays collapsed on seeds 11–12; `augmented-4x` passes G1 on seed 10 only. |
| v6 (D0) | Where is the signal lost? | Readout layer 2 is ≥ 93.75% never-positive in every augmented v5-S1 model. In the 4 models with exactly constant output it is 100%, so the output is the final bias by construction. The rule could not fire on layer 2, a calibration defect that is recorded. |
| v7 | Do lr 1e-4 or gradient cap 0.1 fix it? | No. lr 1e-4 keeps layer 2 alive but barely trains; with cap 0.1, layer 2 dies anyway. |
| v8 | Advice dose × LeakyReLU readout | Any dose ≥ 3 advice sources (1,581 rows, one scene) fails G1 under both activations. Four of those cells stay above the v10 collapse cut (ratio < 0.1) but still fail G1. A leaky readout neither rescues nor harms. |
| v9 | Clip advice heading targets to ±π/2 or ±π/4? | Not on every seed: ±π/2 passes G1 on seed 10 only. Advice targets are far wider than the old corpus's: median \|target\| 1.20 rad vs 0.019. |
| **v10** | **Init seed vs data-order seed** | **The initialisation seed decides (A0 init-determined; A1 9.3×).** |

**Headline (v10, audited; pre-registered A0–A3).**

- **The augmented corpus collapses heading in 12 of 13 random initialisations**, Clopper–Pearson 95% interval
  [0.64, 1.00]. That includes all 10 of 10 hypothesis-free seeds (13–22), interval [0.69, 1].
- **The old corpus collapses in 0 of 13**, interval [0, 0.25].
- **G1 pass rates are 0/13 and 10/13** respectively.
- **Every interval pair is disjoint.**
- The only escaping initialisation (seed 10) still fails G1.
- Data order changes the size of the escape, not whether it happens.

**Reading.** Adding learner-state advice labels with wide heading targets drives this frozen-recurrence student into an
input-independent heading output in almost every initialisation. None of the single-knob fixes tried prevents it on every seed. Two arms passed G1 on seed 10 only (v5 `augmented-4x`,
v9 `clip-pi2`). The fixes tried were:

- data filtering;
- longer training;
- lower learning rate;
- tighter gradient clipping;
- a leaky readout;
- target clipping.

Whether a model escapes is fixed at initialisation. This is consistent with the v4 S2 failure, where augmented arms
scored 0/4 on every seed. v2 used a different update budget, and v3 never reached a gate.

**Scope.** Open-loop G1 only; closed-loop navigation was not tested after v4. Fixed corpus and model. The recorded-dev
rows were reused for every look.

## 2. Memory: the study's histories are recovered, but its contrast is confounded by a structural hand-off artefact

**M0: recovery of the lost histories (65 CPU-s).**

- The two E/U history bundles, lost, were regenerated with the unchanged producer.
- The fitted U payloads are **byte-identical** to the lost 2026-10-02 bundles.
- The bundles are now in the repository: `docs/reports/memory-m0/`.

**M1-smoke (97.8 CPU-s).** The copied audits passed on real v3 recordings. Per-owner cgroup CPU was measured.

**M1: one v3 development family, row 4, 15 owners (558.8 CPU-s).**

- **Raw contrast.** Own − no-U = own − swapped = +354 ticks; goal-rate difference −2/3.
- **Own memory behaved as designed.** Own U marked the closure subject uncertain, so `_choose` committed to the
  observed-open route-a, which is correct avoidance in the change case.
- **Own and sham then failed at the route-a exit-to-goal hand-off.** They arrived turned about 62°, which put the goal
  at about −93°, outside the ±90° field of view. The runtime raised `CueUnavailable`, which the rule scores as 900.
- **no-U and swapped reached the goal** through the other route or approach.
- **So the contrast measures a geometry artefact, not a memory cost.**

**Structural hazard (pure screen of all 48 v3 rows).**

- A post-hoc pure screen (`scripts/screen_memory_exit_goal_hazard.py`), with no RESULT or audit. The per-row figure is
  the worst case over kinds and sides.
- In every row, 46.4–46.8% of legitimate exit arrival poses have the goal unavailable at the hand-off; row 4 is
  46.7%.
- Every unavailable case is a field-of-view miss: the goal is in range with line of sight. A fixed-direction in-place
  turn of at most 180° would recover all of them, or at most 90° turning the shorter way.
- Correction: an earlier version of this screen divided by the visible count instead of the tested count. It reported
  0.865–0.880 and called that a fraction.
- A different row cannot avoid this. The v3 contrasts cannot measure memory until the hand-off is fixed.
- The fix is a reviewed, non-privileged reacquisition rule, applied equally to all conditions. memory-M2 below
  tests it.

**Cost (first measured memory CPU).**

- About 48 CPU-s per acquisition, and about 20.1 + 0.049 × ticks CPU-s per condition.
- The registered v3 development block (144 acquisitions + 1,296 conditions) is estimated at **about 51k CPU-s, 1.19×
  the 43.2k memory lane**.
- Fixed per-owner overhead alone takes about 83% of the lane. Warm or reused owners would be needed before v3 is
  affordable.

**M2: with the hand-off fixed, the same family measures a memory contrast (566.1 CPU-s; audited; `docs/reports/memory-m2/`).**

- **Runtime variant.** `v2-reacquire-v1` leaves the frozen runtime byte-identical. When the target is not visible,
  the variant emits a hard turn on the side of the last emitted bearing.
  - That rule was chosen with knowledge of the M1 failure pose, and this is disclosed.
  - The analysis script was written before the run.
- **Control C1 passed.** Every owner that never reached the edited branch reproduced M1 bit for bit, with zero
  searches. G-sham also passed.
- **Reading R-b.** All twelve conditions reached the goal. The searches were one right turn each, 8 and 11 ticks.

  | Kind | own − no-U (= own − swapped) |
  | --- | ---: |
  | change | **−315 ticks** |
  | null | **+16 ticks** |
  | no-event | 0 |

- **change:** own memory skipped the closed route-z. no-U and swapped committed to it, found it blocked, retreated
  and replanned.
- **null:** the +16 sits in route-a's exit-to-goal hand-off, with up to about 11 ticks of search. It is not a longer
  route.
- **Scope:** one family, n = 1 per cell, no inferential test, no generality across rows. This replaces M1's +354
  artefact.

**M3: replication on three fresh rows, with the M2 runtime unchanged (1,669 CPU-s; audited; `docs/reports/memory-m3/`).**

- **Probe.** A zero-CPU symbolic first-commitment probe of all 48 rows sorts them into 24 "avoid" rows and 24 "same"
  rows, split evenly by regime.
- **Rows.** A committed seeded stratified draw chose rows 9 (paired_cue, avoid), 42 (local_cue, avoid) and 17
  (paired_cue, same). Predictions were fixed before any run.
- **Result.** All three rows are complete. The probe matched every native first commitment, and the controls passed.

  | Row | change: own − no-U | change: own − swapped |
  | --- | ---: | ---: |
  | 9 | −170 | −170 |
  | 42 | −301 | −301 |
  | 17 | **0** | **−317** |

  **5 of 5 signed predictions met**, plus the row-17 determinism check.
- **Row 17 shows specificity.** Own memory equals no memory, and the wrong memory pays the closure detour.
- **Caveats:**
  - These are three independent closure-avoidance trajectories, not five. no-U equals swapped in rows 9 and 42.
  - The side rule went the long way in 2 of 4 search episodes (all in row 9). That cost about 110 ticks, and the
    hand-off, not memory, set row 9's null +115.
  - n = 1 per cell; no pooled test.

**M4: a seeded 24-row sample of unregistered development block 1, with the M2 runtime unchanged (19,913 CPU-s;
audited, PASS WITH NOTES; `docs/reports/memory-m4/`).**

- **Design.**
  - The first 24 rows of a seeded order of block 1, fixed before any run; block 0 stays reserved for the registered
    v3 phase.
  - One batch GO, one stage per row, run by a detached launcher with stop rules.
  - Predictions came from the zero-CPU probe of block 1.
- **Result** (pre-registered `scripts/analyze_memory_m4.py`; reproduced byte for byte by the audit):

  | Measure | Result |
  | --- | --- |
  | Completion | **22 / 24** (exact 95% CI 0.730–0.990) |
  | Probe/native first-commitment agreement | **288 / 288** cells |
  | Rows with every checked signed prediction met | **22 / 22** |
  | Signed predictions (registered count) | 33 of 33 checked met; 37 specified |
  | Determinism checks | **11 / 11** |

- **Avoid rows (11 complete):** own memory avoids the closure, by −172 to −347 ticks.
- **Same rows (11, all complete):** own memory equals no memory, and the wrong memory pays the detour, by −269 to −353.
- **Caveats:**
  - **Independence.** The 33 met predictions are 22 independent trajectories: no-U equals swapped in avoid rows, and
    own equals no-U in same rows.
  - **The two incomplete rows are one geometry.**
    - Rows 12 and 22 are both a `waypoint_timeout` orbit around the same subject-z exit, with closest approaches of
      0.353 and 0.357 m against a 0.35 m arrival radius.
    - Row 20 shares that geometry and escaped.
    - Their contrasts (−72, −323) have the predicted sign but are not counted.
  - **The side rule.** It went the long way in 7 of 32 physically distinct searches; the pre-registered count is 12 of
    72, which repeats replicated trajectories. Every long-way search is a goal search with the goal behind-left, and
    all 52 exit-waypoint searches went the short way.
  - **Cost.** M4 cost +45% over expectation. From 14:02 the host ran on battery, and a low-battery suspend followed at
    15:30. Per-tick CPU then about doubled, and part of that persisted after recharge, unexplained. Results are
    unaffected (deterministic).
  - **Deadline headroom.** One owner used 128.6 s of its 150 s deadline. Any further native stage needs AC power and a
    confirmed per-tick CPU first.
  - **Disk.** The 24-row limit overstated the disk cost, because btrfs compression cut the real use to about 7 GiB.
    The other 24 rows would likely fit, as a separate stage.
**M4b: the remaining 24 rows of block 1, completing its census (14,337 CPU-s; audited, PASS WITH NOTES;
`docs/reports/memory-m4b/`).**

- **Design.**
  - Rows `census_order()[24:48]`. The rows and their predictions were fixed before M4 ran, but the decision to continue
    was made after M4's results were known.
  - The runtime and driver are unchanged.
  - The new launcher adds two host stop rules: AC power before each row, and ≤ 60 ms CPU per recorded tick after each
    row.
- **Primary result** (pre-registered `scripts/analyze_memory_m4b.py`; reproduced byte for byte by the audit):

  | Measure | M4b (24 rows) | Block-1 census (48 rows, secondary) |
  | --- | --- | --- |
  | Completion | **24 / 24** (95% CI 0.858–1.000) | **46 / 48** (0.857–0.995; a finite-population census) |
  | Probe/native first-commitment agreement | **288 / 288** | **576 / 576** |
  | Rows with every checked signed prediction met | **24 / 24** | **46 / 46** |
  | Signed predictions | 35 of 35 checked met | 68 of 68 checked met; 72 specified |
  | Determinism checks | **13 / 13** | **24 / 24** |

- **Avoid rows (11):** own memory avoids the closure, by −282 to −349 ticks.
- **Same rows (13):** own memory equals no memory, and the wrong memory pays the detour, by −173 to −480.
- **Exit orbits.**
  - No `waypoint_timeout` occurred, and the five pre-named near-geometry rows all completed.
  - **Row 40, on a north exit leg that was not pre-named, orbited twice.** It missed by 0.2 mm and arrived after 278
    of 300 ticks.
  - Across all 48 rows, all 68 exit searches and all 13 long exit legs are on north exits; south exits have none.
  - The at-risk set was drawn too narrowly.
- **Side rule.** It went the long way in 5 of 26 physically distinct searches; across the census, 12 of 58.
- **Host.**
  - Row 4 halted the batch at 64.07 ms/tick because the CPU was clamped at its 3.2 GHz nominal clock. The clamp
    survived a sudo write and an AC replug, and cleared after an overnight suspend.
  - One resume followed, and rows 16 onward ran at 40.3–53.8 ms/tick.
  - **Disclosed deviation.** The resume rule asked for the cause "from the journal or upower history". The clamp was
    seen in sysfs, and its source is unidentified.
  - The decision note's timestamps are wrong; the RESULT gives the correct ones.
- **Across M2–M4b:** 52 families from two development blocks have run, and 50 are complete. Block 1 is now a full
  census.
  - In every complete family, the probe predicted the native first commitments, and every checked change-kind sign was
    met.
  - n = 1 per cell. There is no pooled test, and no claim is made beyond the rows run.

**M5: an exit-orbit escape for the reacquire rule (2,661 CPU-s; audited, PASS WITH NOTES; `docs/reports/memory-m5/`).
Verdict, pre-registered: not supported.**

- **Rule.** When a target is lost abeam (≥ 70°) late in its leg (leg age ≥ 125 ticks), the fly goes straight for 15
  ticks, then turns hard on the lost side.
  - The rule reads only the controller's own decisions and its leg clock.
  - The constants were chosen on the M4 and M4b data, so this is a within-sample fix test.
- **Exact replay screen.** The recorded commands of all 720 block-1 owners reproduce bit for bit. The trigger diverges
  in 18 owners, all in rows 12, 20, 22 and 40, and only those rows were run natively.
- **Result.**
  - The premise held exactly: the 18 owners escaped at their predicted ticks (S), and the 42 non-diverging owners were
    bit-identical to M4 and M4b (I).
  - **Row 22 was rescued:** 6 owners that timed out now reach the goal.
  - **Row 12 was not:** both of its null owners still time out. C fails, and P fails only because row 12's two
    predictions could not be checked.
- **Mechanism (audit).** The escape works through controller lag, which widens the next lap, not through the modelled
  geometry. A full cycle takes about 88 ticks.
  - Row 12's first abeam loss came at leg age 114, just under the threshold. The escape fired one lap later, with 81
    ticks left, and pursuit was cut off about 6–7 ticks short.
  - An earlier trigger is the obvious next step. That suggestion is post hoc, and it would diverge in many more rows.

## Budget

Totals from the ledger, plus the earlier report-based charges:

| Lane | Used | Cap |
| --- | ---: | ---: |
| navigation | 3,076.9 | 14,400 |
| memory | 39,868.1 | 43,200 |
| puck | 173.2 | 18,000 |
| audit (report-based) | 1,222.5 | 3,600 |
| final (report-based) | 3,450.8 | 7,200 |

Total: about 47,790 CPU-s, or 13.28 of 24 CPU-hours (ledger-charged stages alone: 43,118.2 CPU-s, 11.98 CPU-h).

## What remains open

- **Navigation:** a fix for advice-induced collapse that does not depend on the initialisation, for example a
  different readout, unfrozen recurrence, or a student that can observe the teacher's recovery phase. Each would be a
  new protocol. Closed-loop testing of any G1-passing model.
- **Memory:**
  - The M2–M4b result covers 52 families (50 complete), including the full block-1 census. Before the registered v3
    blocks, two things are needed:
    - a better non-privileged hand-off rule. The current one takes the long way on goal searches with the goal
      behind-left (12 of 58 distinct searches in the block-1 census). It also orbits north exits, which was fatal in
      2 M4 rows and came within 22 ticks of a timeout in M4b row 40. The M5 escape rescued one of the two failing
      geometries; an earlier trigger is untested;
    - lower per-owner overhead, since the v3 block is about 51k CPU-s against the 43.2k lane (3,332 CPU-s are left in it).
- **Puck v4:** stopped after scene-ID admission (173 CPU-s charged); no training. It uses the same analytic teacher, so the navigation findings likely apply.
- **Owner and co-author gates:** the paper submission (due 2026-12-10), the Apache-2.0 attestations, the six-artwork
  review, second-machine reproduction and a public archive.
