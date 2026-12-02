# Memory stage memory-M4: execution manifest (seeded 24-row sample of development block 1)

**Status:** pre-GO. This manifest needs a delta review against memory-M3, then one recorded GO decision. The decision
is written outside the repository at `palimpsest-authored-test-evidence/memory-m4-batch/go-decision.json`, because it
records the tree head. The launcher writes each row's GO from it. Labelled feasibility; **not** the registered v3
development phase.

| Item | Value |
| --- | --- |
| Pre-registration | `docs/plans/memory-m4-census-protocol.md` and `.json` |
| Code protocol | `e0e73aa5756dfb0a11f54fd856fd0fa1f33ecc779aebb0fe791bd8dc65420b36`: block 1, rows 0–47 admitted. Baseline: memory-M3 `3e9832cf…` |
| Runtime | `v2-reacquire-v1`, unchanged since memory-M2 |
| Order | `random.Random(20261203).shuffle(range(48))` = [32, 39, 15, 3, 30, 45, 6, 36, 13, 10, 24, 46, 7, 33, 31, 0, 18, 21, 26, 25, 22, 1, 12, 20, 4, 16, 14, 29, 38, 43, 37, 42, 35, 9, 28, 27, 40, 41, 47, 23, 34, 5, 44, 17, 19, 11, 2, 8] |
| Sample (disk-limited) | the first 24 rows of the order, in launch order: [32, 39, 15, 3, 30, 45, 6, 36, 13, 10, 24, 46, 7, 33, 31, 0, 18, 21, 26, 25, 22, 1, 12, 20] |
| Stages | `memory-M4-rNN`; each has k = 1, RuntimeMaxSec 1,795 and a 1,800 CPU-s worst case |
| Ledger before | memory 2,956.627 of 43,200; all ledger stages 6,206.7 CPU-s |
| Expected | about 570 CPU-s, 13 min of wall time and 1.2 GiB of raw evidence per row; about 13.7k CPU-s, 5.3 h and 29 GiB for 24 rows |
| Launcher | `scripts/run_memory_m4_batch.py --decision <decision>`, run detached (`setsid nohup`). It logs to `memory-m4-batch/batch.jsonl` and writes `HALT` on any refusal or bad receipt. |
| Other pins | `upstream/fly-gym` at `8d96459` |

## File pins (sha256)

| Path | sha256 |
| --- | --- |
| `docs/plans/memory-m4-census-protocol.json` | `89b3a9cc6f04845509269a0c0f9d8b28cd75854935b78134c7128d276b5e1a53` |
| `docs/plans/memory-m4-census-protocol.md` | `7216f3f0b8043ffe109ccd4816a4009f688c64b761e176e4a5292d4693a4970b` |
| `docs/reports/memory-m4/row-screen-block1.json` | `c3b3990552422c2016716d5ae942881ba366e4dd429bf755d412dd04dde67131` |
| `docs/reports/memory-m4/commitment-probe-block1.json` | `1f9e30070aec9388f3379a5d0f3bf0b13f5fd4839e0ed3fe6bbf775af81463c7` |
| `scripts/probe_memory_commitments.py` | `f28a6c76a9add8e1b080d340dd7966cc07949923963a1c9ca9867e9f72651919` |
| `scripts/analyze_memory_m4.py` | `4d432ce22519f0c6360e10b7af93a8ce82242f2120a10bb76ccddba3ed8538f0` |
| `scripts/analyze_memory_m3.py` | `09c39fd79da84502f7f6ca77f5ea85ba44af2643e1672494c8ad1146869627b1` |
| `scripts/memory_search_sides.py` | `71594dc1bc25ea9311d91d7526cd6b4651f175b28687a63a8982cc557b3c4cab` |
| `scripts/run_memory_m4_batch.py` | `0d4b89c5604b96980cb56c5c2de9282726e819cced8b0101d7198970451c96be` |
| `scripts/memory_m4_family.py` | `b28d2987d4272d3a534d50859c670038754fd53157c9452d93f445b4e53331de` |
| `scripts/memory_m3_family.py` | `6261a6d6711f8392d9bf0cb438f04c94075e9698df2c4e5cf98d7c9e6da0c8bc` |
| `scripts/memory_m2_reacquire_family.py` | `88befb4f9e1df5767d299ec7d5f87c4f7465be92141071931a081b88db325b15` |
| `scripts/memory_feasibility_family.py` | `0b59ea62288fa1128a0c88817d40acaa2a68d764d8a237ef12090086e8e9de10` |
| `scripts/memory_decision_pilot.py` | `586d22eaf2e6271d91c62553f0022d6c0c701939e5415da5fba6d548de1c6d3c` |
| `scripts/run_research_stage.py` | `a76de323489141165ede9a64797bfb20443b86f3b291f9fb8b24022a0df8ed5a` |
| `src/palimpsest/memory_decision_reacquire.py` | `55d4cdf5e4e1e2860e910d35188ceee9e31ac23bbc20f235852dd1efb50eaa0a` |
| `src/palimpsest/memory_decision.py` | `064c589f33711b4afd5de995f0132562cd5808ca1b420444a24c68ddeadb8526` |
| `src/palimpsest/memory_decision_world.py` | `d518e0cdaa6ac2352c7ed681ca85d7722708b50feb106ad0f9cb8c3f6fa75991` |
| `src/palimpsest/engine.py` | `33d3dc4e22b0377440101b8a4c337f2eaab14ed503f59b1346ef71b0c0a854f8` |
| `src/palimpsest/replay.py` | `c1eb446745ce90ad6063de342ab58e19fd9807a0fdd3669628c6f5935c5826c8` |
| `docs/reports/memory-m0/local_cue-history.json` | `055b32ef3e3554234b3eb70df15b9d2b424cebc8e5a4901e7edfc3ab42267621` |
| `docs/reports/memory-m0/paired_cue-history.json` | `c7d85452157d7beceacf3be8b3e667008f0d555fa77bcaf26b6a2468912e2729` |
| `uv.lock` | `8a7a880d020c1907e221575fda65642241f809fc628a55381f1b6137bff1b732` |

## Pre-launch (once, before starting the launcher)

1. The worktree `.worktrees/memory-m4` is clean at the decision's head, and every pin above matches. The launcher
   re-checks both before every row.
2. There is no `memory-m4-rNN` evidence directory and no `memory-M4-*` ledger row. `memory-m4-batch/` holds only
   the decision.
3. The M4, M3 and memory tests pass. This is the **last** local test run until the batch ends.
4. `--dry-run` validates row 32's GO with `load_go`, prints its command and GO, and launches nothing.
5. The owner stays logged in for the batch, since lingering is off.
6. The host is quiet, and `E` has ≥ 40 GiB free (24 × 1.2 GiB, plus the driver's 10 GiB start floor).

## Post-run

1. Run `scripts/analyze_memory_m4.py docs/reports/memory-m4/commitment-probe-block1.json <E> --output
   <E>/memory-m4-analysis.json`. Readings come only from that output.
2. One scripted independent read-only audit over all rows, as listed in the protocol.
3. Write the RESULT, copy the compact evidence (reports, receipts, ledger rows, GO records, analysis) into
   `docs/reports/memory-m4/` with `SHA256SUMS`, and update the findings report.
