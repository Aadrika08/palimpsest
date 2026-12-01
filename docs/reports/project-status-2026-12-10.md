# Palimpsest: closing status (written 2 December 2026, for the 10 December 2026 deadline)

This report records what the project shows, what it does not show, and which gates remain open. It closes the
research work scoped by the owner on 1 December 2026: submit the paper, and run navigation v5 to a pass or fail.
Nothing open is declared done here.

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

## Not done (open; not declared finished)

- **Navigation capability.** Not achieved. Fixes that remain untried and would each need a new protocol:
  - a different readout activation, such as LeakyReLU;
  - unfreezing the recurrent weights;
  - giving the student the teacher's recovery phase;
  - clipping or relabelling advice heading targets.
- **Puck v4.** Stopped after scene-ID admission; 173 CPU-s of the 18,000 lane charged.
  - It relabels with the same analytic teacher, so the v5–v7 findings are likely relevant.
  - Missing tooling: collection launcher, data preparation, trainer, mechanism admission, and the 24-owner evaluator.
- **Memory study.** Not started; 0 of 43,200 CPU-s charged.
  - It is blocked by process start-up cost: 2,880 fresh workers × about 25 CPU-s = 20.1 CPU-h, against a 12-hour lane.
  - A reviewed warm-fork contract, where the nine conditions fork from one warm source, would bring start-up to about
    7,245 CPU-s (`docs/plans/memory-confirmatory-v3-design.md:97`). No such contract exists yet.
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
| navigation | 14,400 | 1,987.3 |
| puck | 18,000 | 173.2 |
| audit | 3,600 | 1,222.5 (report-based) |
| final | 7,200 | 3,450.8 (report-based) |
| memory | 43,200 | 0 |

The total is about 6,834 CPU-s, or 1.9 of the 24 aggregate CPU-hours. No paid compute was used.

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
