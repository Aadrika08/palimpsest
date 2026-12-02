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
- **Canonical branch for this state file is now `study/memory-reacquire`** (worktree `.worktrees/memory-reacquire`,
  cut from `study/memory-feasibility` at `822ecdd`).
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
- **memory-M2 (reacquire rerun of row 4)**, decided 2026-12-02 after an advisor check:
  - Pre-registration: `docs/plans/memory-m2-reacquire-protocol.md` and `.json`. Code protocol `da20791d…`.
  - Runtime variant `src/palimpsest/memory_decision_reacquire.py`; the frozen `memory_decision.py` is untouched.
    Engine gains a `memory_runtime` option. The driver is `scripts/memory_m2_reacquire_family.py`, a declared-edit copy
    of the M1 driver. Tests pin the frozen sha, the one-hunk copy, the engine diff and the driver diff.
  - Commits `01da6a4`, `c922044`, `4c84ebb`, not pushed.
  - An independent pre-GO review (code, protocol and hazard-screen re-derivation) is running.
- **Next action:**
  1. Apply the review. Then write the manifest and GO record (`E/memory-m2/go-M2.json`, hashes from computed files only),
     run the pre-launch checks and run once.
  2. After PR #203 merges, rebase this branch onto main and open a PR.
  3. Audit, write the RESULT, and update the findings report.

## Time boxes (IST)
- v8-S1 started by 2026-12-04 23:59, otherwise skip v8 (done).
- v10-S1 started by 2026-12-03 23:59.
- Memory feasibility family: done (M1).
- memory-M2: reviewed by 2026-12-04, run by 2026-12-07, otherwise close memory with the M1 finding.
- v8-S2, if earned, started by 2026-12-07 23:59.
- Memory feasibility decision by 2026-12-07.
- Final follow-up report by 2026-12-11.
