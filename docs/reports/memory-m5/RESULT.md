# Memory stage memory-M5: result (exit-orbit escape — not supported: rescues row 22, not row 12; every screen and identity check holds)

memory-M5 ran four per-row stages once each, on 2026-12-03 from 19:11 to 20:27 IST, all from tree `07f1305`, through
`scripts/run_memory_m5_batch.py`.

- **Runtime:** `v2-reacquire-escape-v1`. When a target is lost abeam (≥ 70°) late in its leg (leg age ≥ 125 ticks),
  the fly goes straight for 15 ticks and then turns hard on the lost side.
- **Rows:** 12, 20, 22 and 40 of block 1. These are the only rows in which the exact replay screen found an owner that
  would diverge.
- **Decision:** one batch GO (decision sha `10cfe2d9…`), granted by Claude under the owner's delegation of
  2026-12-01. The owner had approved the stage in principle on 2026-12-03.
  - **Pre-GO review:** NO-GO as committed. The fly-gym submodule was missing from the worktree; that was fixed and the
    review's suggestions S1–S8 were applied.
  - **Delta review:** APPROVE WITH CHANGES (B2 and S9, both applied).
  - CI was green on the exact head. These are AI reviews, not human acceptance.
- **Batch:** 4 launches in order, then `batch-complete`, with no HALT. Every receipt is complete and drained, rc 0,
  with exactly one charged ledger row.
- **Label:** feasibility, and a within-sample fix test. It is not the registered v3 development phase, and it does
  not touch the paper.

**Analysis.** `analysis.json` (sha `5f0d3017…`) is the output of the pre-registered `scripts/analyze_memory_m5.py`.
An independent read-only AI audit (`AUDIT.md`, PASS WITH NOTES):
- reproduced it byte for byte;
- re-derived S, I, C, P and the verdict from the raw records without calling the analysis code;
- found 0 field differences.

## Verdict (pre-registered): **not supported**

| Measure | Result |
| --- | --- |
| **S** screen agreement (premise) | **holds.** The 18 owners that escape are exactly the screened ones, each at its predicted tick, each with one 15-tick escape and no second escape |
| **I** identity (premise) | **holds.** All 42 non-diverging owners equal their M4/M4b runs in `trace_digest`, continuation, capped ticks, goal and acquisition ticks. The audit found them, and all 12 acquisition owners, bit-identical in every array and per-tick event |
| **C** completion | **fails.** Rows 20, 22 and 40 read complete; row 12 still reads incomplete (2 owners time out) |
| **P** signed predictions | **fails, because two predictions could not be checked.** 6 specified, 4 checked, 4 met. Row 12's two predictions are unchecked because the row is incomplete. Their observed values (−79 and −79) have the predicted sign, but they do not count |
| Determinism checks (= 0) | 2 / 2 met |
| Probe/native first commitments | 48 / 48 cells agree |

The premise held, so the outcome is a real negative for the rule as registered, not an artefact of the screen or of
replay.

## Per-row readings (change kind; base run → M5; predicted sign in parentheses)

Generated from `analysis.json`, the memory-M4/M4b analyses, the ledger rows and the batch log.

| Row | Base | Reading (base → M5) | own − no-U (pred) base → M5 | own − swapped (pred) base → M5 | Diverging owners | CPU-s | ms/tick |
| ---: | --- | --- | --- | --- | ---: | ---: | ---: |
| 12 | memory-m4 | incomplete: descriptive only → incomplete: descriptive only | -72 → -79 (<0) unchecked | -72 → -79 (<0) unchecked | 4 | 714.181 | 50.1 |
| 20 | memory-m4 | complete → complete | 0 → 0 (0) ✓ | -318 → -318 (<0) ✓ | 7 | 670.766 | 43.9 |
| 22 | memory-m4 | incomplete: descriptive only → complete | -323 → -323 (<0) ✓ | -323 → -323 (<0) ✓ | 6 | 671.016 | 45.2 |
| 40 | memory-m4b | complete → complete | 0 → 0 (0) ✓ | -480 → -427 (<0) ✓ | 1 | 605.123 | 44.7 |

**What changed, by diverging owner** (base continuation ticks → M5):
- **Row 22, null/no-U and null/swapped plus all four no-event owners:** timeout at 435 → **goal at 434**. This
  rescues one of the two failing exit geometries.
- **Row 12, null/own and null/sham:** timeout at 435 → **timeout at 435**. Not rescued.
- **Row 12, change/own and change/sham:** 446 → 439.
- **Row 20, seven owners:** 421 → 423, two ticks slower.
- **Row 40, change/swapped:** 800 → 747.
  - The audit attributes only 6 of those 53 ticks to the exit leg.
  - The other 47 come from a goal search the base run made and M5 avoided.
  - So the protocol's "orbit is about 204 of −480" does not describe what the escape changed.

## Mechanism (from the audit's trajectories)

**The escape works, but not through the geometry the protocol modelled.**
- **The "straight" 15 ticks are an arc.** The fly keeps turning, by −44° to −46° over the window (−54° in the base
  run). It covers 0.345–0.349 m and ends 0.367–0.373 m from the exit.
- **What actually helps is controller lag.** When the hard turn resumes, the turn rate is still decaying, so the next
  lap is wider. The exit comes back into view at 0.66–0.75 m instead of about 0.38 m.
- **Pursuit then spirals in.** It arrives about 34 ticks later, crossing the 0.35 m edge steeply. A full cycle, from
  escape to arrival, takes 87–89 ticks.

**Why row 22 arrived and row 12 did not.** Both legs started at tick 818, so both had the same deadline, tick 1118.
- **Row 22** escaped at 978, with 140 ticks left, and arrived at 1066.
- **Row 12 null** escaped at 1037, with 81 ticks left. It ran the same cycle, and the exit came back into view at
  0.659 m.
  - Pursuit was cut off at the deadline after 28 of the roughly 34 ticks it needed. At the deadline the fly was 0.439 m
    from the exit and closing at about 0.014 m per tick.
  - There was no second escape, because the exit stayed in view.
- **Why row 12 escaped so late.** Its first abeam loss came at leg age **114**, just under the 125 threshold, after an
  unusually slow first lap. So the trigger waited a whole extra lap.
  - That 114 is exactly the lower edge of the gap used to set 125. The protocol's description of the gap was looser
    than this: the ≤ 114 onsets include row 12 null's first loss, which did lead into the failing orbit.
  - Inference (audit): about 6–7 ticks short.
  - Correction: an earlier status message gave this first loss as 82; that was the change owners' onset.
- **Rows 12-change, 20 and 40** would have arrived on their next lap anyway; the base runs took 93–94 ticks per lap.
  The escape saved only 4–7 ticks of exit leg there.

**Reading.** The escape fixes a near-miss exit orbit when it fires with enough of the waypoint deadline left, and it
changes nothing else: S and I hold exactly. As registered, though, its leg-age threshold of 125 fires too late for one
of the two failing geometries. The data suggest the obvious next step is an earlier trigger, for example on the first
abeam loss.
- That suggestion is post hoc, drawn from these same rows.
- It would need its own protocol and a wider native set: an earlier trigger diverges in many more rows (the first-onset
  screen found 22).
- The memory lane, with 3,332 CPU-s left, cannot fund that in this run.

## Cost and host

- **Charged:** 2,661.086 CPU-s for the four rows, against about 2.4–2.9k expected. Wall time was 15.0–17.9 minutes per
  row, 66.8 minutes in all.
- **Memory lane:** 39,868.087 of 43,200.
- **Ledger:** 11.98 CPU-h for all ledger stages. Including the earlier report-based audit and final charges, the
  aggregate is about 13.3 of 24 CPU-h. No paid compute was used.
- **Host:** per tick, 50.1, 43.9, 45.2 and 44.7 ms, all under the 60 ms rule.
  - Row 12 ran about 11% slower; the cause is unidentified. Docker and NVIDIA activity ran throughout.
  - No suspend, lid or AC change during the batch.
  - fly-gym was at `8d96459` and clean in every run.

## Not claimed

- **This is not a generalisation result.** The constants were chosen on these data, and the 44 rows not rerun are
  unchanged only by the exact screen plus determinism, which I confirmed on the 42 non-diverging owners. They were not
  run natively.
- **It is not the registered v3 development phase.** It makes no population, biological, physical, capability or
  qualification claim, and it is not a workshop-paper result.

## Disclosures

- **Timing.** Claude's recommendation said "only after you've submitted", but also scheduled this run for Dec 4–8. The
  run happened on Dec 3, before submission. The GO decision records this inconsistency. The paper was not touched.
- **Counting basis.** The protocol's "about 7 trajectories" and "3 failing owners" count (row, kind) cells. Physically
  there are 5 and 2 (audit).
- **Shared code.** `engine.py` gained an allow-list entry and a two-line dispatch, AI-reviewed as for memory-M2.
- **Copy timing.** The compact copies in this directory were made after `batch-complete`.

## Evidence

In this directory:
- `analysis.json`, `escape-screen.json` and `MANIFEST.md`;
- `go-decision.json` and `batch.jsonl`;
- `AUDIT.md`, the independent AI audit;
- per row in `rNN/`: `go-M5-rNN.json`, `launcher-receipt.json`, `ledger-rows.jsonl`, `plan.json` and `report.json`;
- `SHA256SUMS`.

Full raw evidence: `palimpsest-authored-test-evidence/memory-m5-r*/` and `memory-m5-batch/`.
