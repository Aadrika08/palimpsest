# Research run, 2–12 December 2026: living state (read this first on every wake)

The owner's instruction on 2026-12-02: "you will be running for 10 days straight 24x7 you have to complete this
project with novel results".

Stage GO/no-go decisions are delegated to Claude (2026-12-01). Every stage still needs:
- a manifest;
- one combined independent AI review, which both audits the previous stage and reviews the next one;
- one attempt only, with thresholds unchanged (3/4 dev, 6/8 held-out per gated seed);
- no paid compute.

The paper is merged and belongs to the owner. Do not touch it.

## Honest framing given to the owner
- Novel results cannot be guaranteed, and the whole project will not be finished in 10 days. Puck tooling and both
  memory blocks are too large, and the owner and co-author gates stay open.
- The aim is one or two pre-registered experiments whose answer is informative either way.
- Usage quota is unknown from inside the session. Expect gaps; keep reviews lean (at most 3 parallel agents).
- Continuous running needs the owner's `/loop`. Without it Claude stops at the end of each turn.

## Tracks
1. **v8: does adding advice rows kill the readout, and does a leaky readout prevent it?** (navigation lane)
   - **Design.** Advice dose {0, 3, 6, 12 of the 12 sources; fixed order} × readout {ReLU, LeakyReLU(0.01)}
     × seeds {10, 11, 12}.
     - Dose 0 is the v4 old corpus. Doses 3 to 12 use the v4 augmented corpus (not R1).
     - Clock and G1 are unchanged from v5/v7.
   - **Questions.**
     - Primary: does leaky at 12/12 pass G1 on every seed?
     - Secondary: under ReLU, does readout layer-2 death rise with dose?
   - **Death measure.** "Pre-activation negative on every row" for both activations.
   - **Activation is part of model identity.** Carry it in the checkpoint and in the policy identity. A ReLU loader
     must refuse leaky weights. That change touches shared `male_model`/`male_policy` code and needs its own
     review, but only before any S2.
   - **S2.** Only if a leaky arm passes G1 on every seed. The closed-loop failure is expected (v4 old-corpus scored
     1/2/1 of 4). Scene IDs need a fast roster screen of JSON scene-ID fields and manifests.
2. **Memory feasibility** (memory lane, 0 / 43,200 charged). Starts after v8-S1 has run.
   - Read `docs/plans/memory-confirmatory-v3-design.md` and the feasibility reports.
   - Judge whether a reviewed warm-fork contract plus one measured development case (cap 1,800 CPU-s) can be built
     by about 2026-12-07.
   - If yes, build and run it. If no, record why and stop. Never the 48-family block in this window.
3. **Housekeeping.**
   - PRs #200 (v5) and #201 (v6, v7, closing report) merge on green exact heads; a background script runs this.
   - The v8 branch `study/navigation-v8` is cut from `study/navigation-v7`. Rebase onto main after both merge.

## Current state (update after every step)
- **Navigation v5–v10 are done and merged** (PR #202, main `67500f0`).
  - Key finding (v10): the collapse is set by the initialisation seed. 12 of 13 advice-augmented seeds collapse;
    0 of 13 on the old corpus.
  - Navigation lane: 3,076.891 of 14,400.
- **Memory** (worktree `.worktrees/memory-feasibility`, branch `study/memory-feasibility`, PR #203):
  - **M0:** E/U bundles regenerated; U byte-identical to the lost 2026-10-02 bundles (65 CPU-s, audited).
  - **M1-smoke:** row 12, 97.8 CPU-s; audits pass on real v3 recordings; cgroup CPU measured.
  - **M1:** row 4, 15 owners, 558.8 CPU-s, audited. The raw contrast (+354 ticks, -2/3 goal) is an exit-to-goal
    FOV hand-off artefact (`CueUnavailable`, `memory_decision.py:497`), not a memory cost.
  - **Hazard screen (pure, all 48 v3 rows):** 0.464-0.468 of legitimate exit arrival poses have the goal unavailable, all field-of-view misses (the first screen version reported unsafe:visible odds 0.865-0.880 as a fraction; corrected).
    Structural; no row avoids it. Decision: no runtime patch in this run; a reviewed reacquisition rule is a v-next
    protocol item.
  - Cost: v3 dev block about 51k CPU-s (1.19x the 43.2k lane); fixed per-owner overhead about 83%.
  - Memory lane: 721.522 of 43,200.
- **Findings report written:** `docs/reports/research-run-2026-12-findings.md` (commit `a663f60`).
- **memory-M2 complete and audited (2026-12-02).** Reading R-b: change −315, null +16, no-event 0.
  `docs/reports/memory-m2/RESULT.md`.
- **memory-M3 complete and audited (2026-12-02).** Rows 9, 42 and 17; 5 of 5 signed predictions met, plus the
  determinism check. Row 17 shows specificity.
  - Caveats: three independent trajectories; the side rule went the long way in 2 of 4 searches (row 9).
  - `docs/reports/memory-m3/RESULT.md`.
  - Memory lane 2,956.627 of 43,200.
- PRs #203 and #204 (M0–M3 and findings) are merged; main `ba76bc9`.
- **Canonical branch for this state file:** `study/memory-m4b` (worktree `.worktrees/memory-m4b`) until PR #208 merges, and `main` after that.
- **Git identity from 2026-12-02 (owner):** commits are authored by Aadrika Maurya <aadrikamaurya@gmail.com> and pushed
  as Aadrika08, in this project only.
  - Repo-local `user.*`, plus `credential.https://github.com.username=Aadrika08`.
  - gh commands for this project run with `GH_TOKEN=$(gh auth token --user Aadrika08)`.
- **memory-M4 complete and audited (2026-12-02, PASS WITH NOTES).** `docs/reports/memory-m4/RESULT.md`.
  - 24 seeded rows of unregistered development block 1, run 11:26–18:49 IST from tree `837c785`; no HALT.
  - 22/24 complete (95% CI 0.730–0.990); probe/native agreement 288/288; 22/22 rows with every checked prediction
    met (33/33 registered count); 11/11 determinism checks.
  - Rows 12 and 22 are one exit-orbit geometry (`waypoint_timeout`), not two independent failures.
  - The side rule went the long way in 7 of 32 physically distinct searches, always on goal searches with the goal
    behind-left.
  - Cost 19,913.386 CPU-s (+45%): the host ran on battery from 14:02, with a low-battery suspend 15:30–15:45. Part of
    the slowdown persisted after recharge, unexplained.
  - Memory lane 22,870.013 of 43,200. Ledger total 26,120.1 CPU-s (7.26 CPU-h); about 8.55 CPU-h including the
    report-based charges.
- **Precondition for any further native stage:** AC power and a confirmed per-tick CPU near ~100 ms. One owner used
  128.6 s of its 150 s deadline in the slow regime.
- **Owner decisions pending (in the findings report and the M4 RESULT):**
  - whether M2–M4 enter the paper (freeze 2026-12-08);
  - whether a registered phase excludes block-0 rows 4, 9, 17 and 42 (run by M1–M3 under a different runtime and 4
    of 9 conditions);
  - lingering is off, so a long batch assumes the owner stays logged in.
- **Possible next stage:** the other 24 block-1 rows. These ran as memory-M4b; see below.
- **PR #205 (memory-M4) merged 2026-12-02 20:26 IST; main `b3dd800`.**
  - **Process breach, disclosed.** The merge watcher merged before the `fixtures` check finished: its jq read an
    in-progress check as an empty string. Main's push CI on `b3dd800` then passed (run 46908574161).
  - Fix: future watchers require every check to have `status == COMPLETED` and `conclusion == SUCCESS`, or gate on
    the exit code of `gh pr checks --watch`.
  - The full local suite does not pass on this host. It had 82 failures, in puck, lab-refresh and memory-publisher
    tests, none of them touching changed code. They are environmental, from `$HOME` churn and tmpfs-only tests, and
    some were not classified. CI is the gate.
- **Decision (Claude, under delegation, 2026-12-02): NO-GO for the remaining 24 block-1 rows in this run.**
  - **Lane headroom.** The memory lane has 20,330 CPU-s left. In the slow host regime 24 rows cost about 26k
    (about 1,100 each), and the per-row worst-case reservation is 1,800.
  - **Host.** The machine is on AC, but the power profile is `power-saver`, which is the owner's setting. Per-tick CPU
    has not been confirmed back near ~100 ms, and one owner used 128.6 s of its 150 s deadline in the slow regime.
  - **Value.** 22 independent complete rows already answer the M4 questions. A further 24 rows would narrow the
    interval but would not change a reading.
  - **When to revisit.** After the owner restores a normal power profile, and if the owner wants it, run it as a new
    stage with its own manifest, review and GO.
- **That NO-GO was superseded by memory-M4b (2026-12-02/03).** The owner switched the power profile to
  `performance` in reply to Claude's offer. Protocol: `docs/plans/memory-m4b-census-completion-protocol.md`, with
  AI review APPROVE WITH CHANGES, delta APPROVE, and CI green on `84c3b02`.
- **memory-M4b complete and audited (2026-12-03, PASS WITH NOTES).** `docs/reports/memory-m4b/RESULT.md`.
  - **Primary:** 24/24 complete (95% CI 0.858–1.000), 288/288 agreement, 35/35 signed predictions, 13/13 determinism.
  - **Block-1 census:** 46/48 complete, 576/576 agreement, 68/68 checked predictions met.
  - **Halt and resume.** Row 4 halted the batch at 64.07 ms/tick because of a 3.2 GHz CPU clamp. The clamp cleared
    after suspend, and one resume followed at 10:30:22.
    - Deviation, disclosed: the cause was observed in sysfs, not in the journal or upower, and its source is unknown.
    - The decision note's timestamps are wrong; the RESULT gives the correct ones.
    - Two decision hashes: `80cfa8db…` for row 4, and `525041c9…` for rows 16 onward.
  - **Row 40** orbited a north exit that was not pre-named, and arrived after 278 of 300 ticks. All exit searches
    in the census are on north exits.
  - **Cost:** 14,336.988 CPU-s. Memory lane 37,207.001 of 43,200; ledger 40,457.1 CPU-s (11.24 CPU-h); about
    12.54 CPU-h aggregate.
- **PR #208 (memory-M4b) merged on 2026-12-03,** after all checks completed and succeeded on the exact head; main
  is at `9a67d08`.
- **Owner decisions, 2026-12-03 (about 17:30 IST).**
  - Claude listed the open decisions with their pros and cons. The owner then asked: "if this was your research what
    would you suggest we do".
  - The owner replied to Claude's recommendation: "i go with your recommendation". That reply adopts the following,
    each as the owner's decision:
    1. **Paper.** Submitted unchanged (option A). Memory M2–M4b does not enter the workshop paper; it is kept for a
       separate write-up.
    2. **Submission timing.** The owner and Aadrika read the PDF and submit by 2026-12-09 IST, a day early.
       - Aadrika's three reviews are to be confirmed first. That is an owner action.
    3. **M4b resume deviation.** Accepted, with the disclosure kept as written in `docs/reports/memory-m4b/RESULT.md`.
    4. **Block-0 rows 4, 9, 17 and 42.** Deferred; they would be excluded if a registered phase is ever run.
    5. **Public archive.** Only after acceptance, to protect double-blind review. The Apache-2.0 attestations and the
       six-artwork review are done at release time.
       - These stay owner and co-author gates. Claude does not attest or accept on their behalf.
    6. **Second-machine reproduction.** After submission; the paper does not claim it.
    7. **Navigation.** Stopped. v5–v10 stand as the negative result.
    8. **One final memory stage, the exit-orbit fix (memory-M5).**
       - A pre-registered change to the reacquire rule, screened first at zero CPU on every block-1 exit leg.
       - Then native runs of only the affected rows, 12, 22, 20 and 40, expected to cost about 2,400 CPU-s.
       - It needs its own manifest, AI review and GO, made by Claude under the delegation, and it is planned for
         2026-12-04 to 07.
       - It does not touch the paper.
- **memory-M5 complete and audited (2026-12-03, PASS WITH NOTES).** `docs/reports/memory-m5/RESULT.md`.
  - **Stage.** Protocol in PR #210. The pre-GO review was NO-GO until the fly-gym submodule was fixed, then APPROVE
    WITH CHANGES. The delta review was APPROVE WITH CHANGES. GO at `07f1305`; decision sha `10cfe2d9`.
  - **Run.** 19:11–20:27 IST, 2,661.086 CPU-s, with no HALT.
  - **Verdict: not supported.** S and I held exactly. C failed because row 12 still times out; P failed only because
    row 12's two predictions were unchecked.
  - **Rows.** Row 22 was rescued (6 owners). Row 40 went from 800 to 747 ticks. Row 20 added 2 ticks.
  - **Mechanism (audit).** The escape works through controller lag. Row 12's escape fired too late: first abeam loss
    at leg age 114, escape at age 219, 81 ticks left.
  - **Budget.** Memory lane 39,868.087 of 43,200 (3,332 left). Ledger 11.98 CPU-h; about 13.28 aggregate.
  - **No further native memory stage in this run.** An earlier trigger would diverge in far more rows than the lane can
    fund.
- **Next action:**
  1. Merge PR #210 only when every check is completed and successful on the exact head.
  2. Refresh the final follow-up report by 2026-12-11.
  3. Owner actions: confirm Aadrika's reviews, read the paper, submit by 2026-12-09, and close the co-author gates.

## Time boxes (IST)
- v8-S1 started by 2026-12-04 23:59, otherwise skip v8 (done).
- v10-S1 started by 2026-12-03 23:59.
- Memory feasibility family: done (M1).
- memory-M2: reviewed by 2026-12-04, run by 2026-12-07, otherwise close memory with the M1 finding.
- v8-S2, if earned, started by 2026-12-07 23:59.
- Memory feasibility decision by 2026-12-07.
- Final follow-up report by 2026-12-11.
