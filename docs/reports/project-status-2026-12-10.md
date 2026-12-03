# Palimpsest: closing status (first written 2 December 2026; updated the same evening after the research run's navigation v8–v10 and memory M0–M4 stages, and on 3 December after memory-M4b and memory-M5; for the 10 December 2026 deadline)

This report records what the project shows, what it does not show, and which gates remain open. It closes the
research work scoped by the owner on 1 December 2026: submit the paper, and run navigation v5 to a pass or fail.
It also covers the 10-day research run that followed: navigation v8–v10 and memory M0–M4. The detailed record is in
`docs/reports/research-run-2026-12-findings.md`. Nothing open is declared done here.

## Shown

**Workshop paper (AAAI-27 W23, AI4Research).**

- The revised version is merged on `main` (`0de3d08`, PR #199). It is 7 pages: body, references and appendix.
- Every number comes from generated macros, and every claim is traced in `paper/workshop/CLAIM-TRACE.md`.
- Three independent AI reviews were applied.
- The upload file is `paper/workshop/build/anon-aux/aaai27-w23.pdf`, built by `make anon`.
- It reports:
  - authority-aware replay: RQ1–RQ4, with its conformance, continuation, replay and cost results;
  - a machine-checked audit bound together with what it costs to run;
  - a pre-specified hybrid-restore ablation;
  - the failed v4 navigation gate, reported as a negative result.

**Navigation, after the v4 failure.** Covered by PR #200 for v5 and the `study/navigation-v7` branch for v6 and v7.

| Stage | CPU-s | Outcome |
| --- | ---: | --- |
| v5-A0 | 11.6 | Advice labels share the old corpus's target space. The open-loop collapse detector G1 was calibrated on the six v4 checkpoints: it passes the original-corpus arm and fails the collapsed augmented arm on every seed. |
| v5-S1 | 513.6 | Five-arm fix screen. No candidate passed: R1 (drop recovery labels), 4× updates, and R1 + 4×. R1 went with lower velocity error, but heading stayed collapsed. |
| v6-D0 | 2.7 | `none-flagged`; its `readout_dead` rule could not fire on layer 2 (a calibration defect, recorded). Descriptively, the readout's second ReLU layer is ≥ 93.75% dead in every augmented model. In the four models with an exactly constant output it is 100% dead, so the output is the final bias by construction. |
| v7-S1 | 208.6 | Disclosed post-hoc screen of the two candidates mapped to that mechanism beforehand: learning rate 1e-4, and gradient cap 0.1. Neither passed. The 1e-4 arm kept layer 2 alive but was undertrained (weights barely moved). The cap arm's layer 2 died anyway. Both R1 candidates anti-correlate with the target heading. |

- **Overall.** Two pre-specified screens (v5-S1, v7-S1) tested five candidate fixes. None restored an input-dependent heading on
  every seed.
- **Controls.** The positive and negative controls behaved in every screen, and the control checkpoints are
  tensor-equal to v4's.
- **Fresh scenes.** None were used. The 3/4 development and 6/8 held-out thresholds were never relaxed.
- **Capability.** No capability claim is made. Even v4's uncollapsed original-corpus models reached only 1, 2 and 1
  of 4 development goals.

**Navigation v8–v10 (research run; audited; findings report section 1).**

- **v8 (advice dose × LeakyReLU readout).** Any dose of 3 or more advice sources fails G1 under both activations; the
  leaky readout neither rescues nor harms.
- **v9 (advice heading targets clipped to ±π/2 or ±π/4).** Not on every seed: ±π/2 passes G1 on seed 10 only.
- **v10 (initialisation seed vs data-order seed; pre-registered).** The initialisation seed decides.
  - The augmented corpus collapses heading in **12 of 13** initialisations (95% CI 0.64–1.00), including all 10
    hypothesis-free seeds.
  - The old corpus collapses in **0 of 13** (95% CI 0–0.25).
  - Data order changes how big the escape is, not whether it happens.
- **Scope.** Open-loop G1 only; closed-loop navigation was not tested after v4.

**Memory M0–M4 (research run; each stage audited except M1-smoke; findings report section 2).**

- **M0.** The lost E/U history bundles were regenerated. The fitted U payloads are byte-identical to the lost
  2026-10-02 bundles.
- **M1.** One v3 development family (block-0 row 4). Its raw contrast (+354 ticks) turned out to be a field-of-view
  hand-off artefact at the route exit, not a memory cost. A pure screen found the hazard in every v3 row.
- **M2.** A reviewed reacquire rule (`v2-reacquire-v1`) fixes the hand-off. On the same family, the change kind gives
  own − no-U = **−315 ticks**: own memory skips the closed route.
- **M3.** Replication on three seeded block-0 rows (9, 42, 17). **5 of 5** signed predictions were met, and row 17
  shows specificity.
- **M4.** A seeded 24-row sample of unregistered development block 1:
  - **22/24** rows complete (95% CI 0.730–0.990);
  - the zero-CPU probe matched **288/288** native first commitments;
  - every checked signed prediction was met, in **22/22** rows;
  - **11/11** determinism checks.
- **M4b (2026-12-03).** The remaining 24 rows of block 1, which completes the census:
  - **24/24** complete (95% CI 0.858–1.000);
  - the probe matched **288/288** commitments;
  - **35/35** signed predictions were met, in **24/24** rows;
  - **13/13** determinism checks.
  - Census of all 48 rows: **46/48** complete, **576/576** agreement, and **68/68** checked predictions met.
  - Row 40, on a north exit that was not pre-named, orbited its exit and arrived 22 ticks before a timeout.
- **M5 (2026-12-03).** An exit-orbit escape for the reacquire rule, run natively on rows 12, 20, 22 and 40, the only
  rows an exact replay screen showed it would change. The verdict, pre-registered, is **not supported**.
  - The screen and identity premises held exactly.
  - **Row 22 was rescued:** 6 owners that timed out now reach the goal.
  - **Row 12 still fails.** Its escape fired at leg age 219, with 81 ticks left, after its first abeam loss came at
    leg age 114, just under the 125 threshold.
- **Across M2–M4b:** 52 families from two development blocks have run, and 50 are complete.
- **Caveats:**
  - n = 1 per cell, and there is no pooled test.
  - Predictions within a row are not independent.
  - The reacquire rule still goes the long way on some goal searches (12 of 58 physically distinct searches in the block-1 census), and it orbits north exits.
  - M4's two incomplete rows share one exit geometry.
- **Not claimed:** the registered v3 phases, a population effect, or any capability or qualification.

## Not done (open; not declared finished)

- **Navigation capability.** Not achieved.
  - v8 tried a LeakyReLU readout and v9 tried clipping advice heading targets; neither works on every seed.
  - v10 shows that whether a model escapes the collapse is fixed by the initialisation seed.
  - Untried, and each would need a new protocol: unfreezing the recurrent weights, giving the student the teacher's
    recovery phase, relabelling the advice heading targets, and closed-loop testing of any model that passes G1.
- **Puck v4.** Stopped after scene-ID admission; 173 CPU-s of the 18,000 lane charged.
  - It relabels with the same analytic teacher, so the v5–v10 findings are likely relevant.
  - Missing tooling: collection launcher, data preparation, trainer, mechanism admission, and the 24-owner evaluator.
- **Registered memory v3 phases.** Not run. The feasibility stages above are not the registered phases.
  - Measured cost: the v3 development block would take about 51k CPU-s, 1.19 times the 43.2k memory lane. Fixed
    per-owner overhead is about 83% of that.
  - A warm-fork or reused-owner contract would be needed first. So would a better non-privileged hand-off rule.
  - The remaining 24 block-1 rows were first held back by a NO-GO. After the owner restored the performance profile,
    they ran as memory-M4b.
- **Owner decisions on memory:**
  - whether M2–M4b enter the paper (freeze 2026-12-08);
  - whether a registered phase excludes block-0 rows 4, 9, 17 and 42, which M1–M3 ran under a different runtime and
    4 of 9 conditions.
- **Owner and co-author gates (only the owner or Aadrika can close these):**
  - a full read of the paper, and the OpenReview submission by 10 December 23:59 AoE;
  - the first author reviewing three other submissions, as the workshop's call for papers requires;
  - the Apache-2.0 attestations;
  - the six-artwork human review;
  - reproduction on a second machine;
  - a public archive.

## Budget (research ledger plus reported figures)

| Lane | Cap (CPU-s) | Used (CPU-s) |
| --- | ---: | ---: |
| navigation | 14,400 | 3,076.9 |
| puck | 18,000 | 173.2 |
| audit | 3,600 | 1,222.5 (report-based) |
| final | 7,200 | 3,450.8 (report-based) |
| memory | 43,200 | 39,868.1 |

The total is about 47,790 CPU-s, or 13.28 of the 24 aggregate CPU-hours. Ledger-charged stages alone come to
43,118.2 CPU-s. No paid compute was used.

## Governance record

- **Approvals.**
  - Stage GOs up to and including v5-S1 were the owner's.
  - From 1 December 2026, the owner delegated stage decisions: "decide yourself for go and no-go this point
    onwards". The v6-D0 and v7-S1 GOs and the no-go decisions after them were Claude's under that delegation, and
    each is recorded in its GO file.
- **Reviews.** Every stage had a manifest and at least one independent AI review, and one attempt. AI review is
  recorded as AI review, not human acceptance.
- **Not covered by the delegation.** No attestation, authorship decision or acceptance was made on behalf of the owner
  or Aadrika.
- **Commit identity.** From 2 December 2026, on the owner's instruction, commits in this project are authored as
  Aadrika Maurya and pushed via the Aadrika08 account.
- **Process issues, disclosed.**
  - PR #205 (memory-M4) merged before its `fixtures` CI check finished. The merge watcher read an in-progress check
    as complete. Main's CI on the merge commit then passed, and watchers now require every check to be completed and
    successful.
  - The full local test suite does not pass on this host. 82 failures are in puck, lab-refresh and memory-publisher
    tests, from host-environment checks such as `$HOME` churn and tmpfs-only tests; some were not classified. CI on a
    clean runner is the gate.
  - The M4 batch ran partly on battery, with a low-battery suspend. Its cost rose 45%, but its results did not change,
    because the simulation is deterministic.
  - **M4b halted after row 4** on its pre-registered host rule, because the CPU was clamped at 3.2 GHz.
    - It was resumed once after the clamp cleared. The resume met the rule in substance but not its letter: the cause
      was seen in sysfs, not in the journal or upower history, and the clamp's source is unidentified.
    - The decision note's timestamps are wrong. The RESULT gives the correct ones.
    - Whether the deviation is acceptable is the owner's call.
