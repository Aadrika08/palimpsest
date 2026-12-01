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
- **Canonical branch:** `study/navigation-v10`, in worktree `.worktrees/navigation-v10`. It contains v8 and v9.
- **v9 is done:** audit confirmed, no candidate passed. Seed pattern: seed 10 passed in 2 of 12 non-control augmented
  arms; seeds 11 and 12 passed in none.
- **Memory feasibility:**
  - The registered v3 chain is weeks of work.
  - A warm fork would not fix the budget, because ticks dominate (about 50.8k s for the development block).
  - Feasible instead: one "memory feasibility family". Adapt the pilot-v2 worker (`scripts/memory_decision_pilot.py`)
    to `make_family_case` (`src/palimpsest/memory_decision_world.py:155`). Run 3 acquisitions + 12 continuations
    (own, swapped, no-U, sham) = 15 owners, about 1,100 CPU-s, under `run_research_stage.py`.
  - It gives the first measured memory CPU, plus one-family primary contrasts.
- **v10 is built.** It decomposes the collapse into init seed vs data-order seed: a 3×3 factorial plus diagonals for
  13 seeds per corpus, 32 models. Manifest `b6da6dfe…` at HEAD `2fb69dd`. Review running.
- **Next action:**
  - Apply the v10 review, then the GO, then run.
  - Then the audit computes A1–A3, followed by the v10 RESULT.
  - Then start the memory feasibility family.
- **Ledger:** navigation 2,565.993 of 14,400; memory 0 of 43,200.

## Time boxes (IST)
- v8-S1 started by 2026-12-04 23:59, otherwise skip v8 (done).
- v10-S1 started by 2026-12-03 23:59.
- Memory feasibility family: built and reviewed by 2026-12-06, run by 2026-12-07.
- v8-S2, if earned, started by 2026-12-07 23:59.
- Memory feasibility decision by 2026-12-07.
- Final follow-up report by 2026-12-11.
