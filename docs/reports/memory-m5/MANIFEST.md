# Memory stage memory-M5: execution manifest (exit-orbit escape; block-1 rows 12, 20, 22 and 40)

**Status:** pre-GO. Before the GO, this manifest needs:
- an independent AI review;
- CI green on the exact head;
- then one recorded GO decision.

The decision is written outside the repository, at `palimpsest-authored-test-evidence/memory-m5-batch/go-decision.json`,
because it records the tree head. The launcher writes each row's GO from it.

The stage is labelled feasibility. It is **not** the registered v3 development phase, and it is a within-sample fix
test.

| Item | Value |
| --- | --- |
| Pre-registration | `docs/plans/memory-m5-exit-orbit-protocol.md` and `.json` |
| Code protocol | `19c3ac2f2f0eea17303f08e785f6753f7a162ad112b05c83ec2c632cb4e68879`, the memory-M5 driver. Its baseline is the memory-M4 code protocol `e0e73aa5…` |
| Runtime | `v2-reacquire-escape-v1`: lost bearing 70°, minimum leg age 125 ticks, escape 15 ticks |
| Rows, in launch order | [12, 20, 22, 40], every block-1 row in which the exact replay screen finds a diverging owner (18 owners) |
| Stages | `memory-M5-rNN`; each has k = 1, RuntimeMaxSec 1,795 and a 1,800 CPU-s worst case |
| Host stop rules | as memory-M4b: `HALT` before a row unless `ACAD/online` = 1; `HALT` after a row whose charged CPU per recorded tick is > 60 ms |
| Ledger before | memory 37,207.001 of 43,200 |
| Expected | about 540–720 CPU-s and about 15 min of wall time per row; about 2.4–2.9k CPU-s and 1 h in all |
| Launcher | `scripts/run_memory_m5_batch.py --decision <decision>`, run detached (`setsid nohup`). It logs to `memory-m5-batch/batch.jsonl` and writes `HALT` on any refusal, bad receipt or host stop |
| Other pins | `upstream/fly-gym` at `8d96459` |

## File pins (sha256)

| Path | sha256 |
| --- | --- |
| `docs/plans/memory-m5-exit-orbit-protocol.json` | `6334b20f2ce2fcdde68b80cdcebbd55dac768153828ca5d5e77a9130f331f486` |
| `docs/plans/memory-m5-exit-orbit-protocol.md` | `1f5194a1acba06dd5efe0bf8ca1fb276a527b6fe79d8f64bfbf9393073879081` |
| `docs/plans/memory-m4-census-protocol.json` | `89b3a9cc6f04845509269a0c0f9d8b28cd75854935b78134c7128d276b5e1a53` |
| `docs/reports/memory-m4/row-screen-block1.json` | `c3b3990552422c2016716d5ae942881ba366e4dd429bf755d412dd04dde67131` |
| `docs/reports/memory-m4/commitment-probe-block1.json` | `1f9e30070aec9388f3379a5d0f3bf0b13f5fd4839e0ed3fe6bbf775af81463c7` |
| `docs/reports/memory-m5/escape-screen.json` | `4987bce83d768f2cc9163b910559860d6531c33c3de181de8869ffb851401f9c` |
| `scripts/screen_memory_m5.py` | `afe4f2327dec34d044de0d7e5c3b0e17fb0f87c35e2ab7d1ac56a6b82b101c62` |
| `scripts/probe_memory_commitments.py` | `f28a6c76a9add8e1b080d340dd7966cc07949923963a1c9ca9867e9f72651919` |
| `scripts/analyze_memory_m5.py` | `d730f0e88d4f90946995ecec653ca2d97882584012bdecd627f004afd06feb33` |
| `scripts/analyze_memory_m4.py` | `4d432ce22519f0c6360e10b7af93a8ce82242f2120a10bb76ccddba3ed8538f0` |
| `scripts/analyze_memory_m3.py` | `09c39fd79da84502f7f6ca77f5ea85ba44af2643e1672494c8ad1146869627b1` |
| `scripts/run_memory_m5_batch.py` | `2e8ac8f9865a91f330c9adff58bd5f84c3d2abe22bf937b99283f74f4b397898` |
| `scripts/run_memory_m4b_batch.py` | `67453067f364f4811b0ed7015c3e30b07b6a42ff3e2e07e5b311da0639ee6972` |
| `scripts/memory_m5_family.py` | `5d5a6fdb919891716012c3772bfbc3943c162464e6ebd55288e7c96a29d124cb` |
| `scripts/memory_m4_family.py` | `b28d2987d4272d3a534d50859c670038754fd53157c9452d93f445b4e53331de` |
| `scripts/memory_m3_family.py` | `6261a6d6711f8392d9bf0cb438f04c94075e9698df2c4e5cf98d7c9e6da0c8bc` |
| `scripts/memory_m2_reacquire_family.py` | `88befb4f9e1df5767d299ec7d5f87c4f7465be92141071931a081b88db325b15` |
| `scripts/memory_feasibility_family.py` | `0b59ea62288fa1128a0c88817d40acaa2a68d764d8a237ef12090086e8e9de10` |
| `scripts/memory_decision_pilot.py` | `586d22eaf2e6271d91c62553f0022d6c0c701939e5415da5fba6d548de1c6d3c` |
| `scripts/run_research_stage.py` | `a76de323489141165ede9a64797bfb20443b86f3b291f9fb8b24022a0df8ed5a` |
| `src/palimpsest/memory_decision_escape.py` | `8ec99b5ce26bc96f309c059a833122a88fd00afa79a0ceb6c43e37fd88490fab` |
| `src/palimpsest/memory_decision_reacquire.py` | `55d4cdf5e4e1e2860e910d35188ceee9e31ac23bbc20f235852dd1efb50eaa0a` |
| `src/palimpsest/memory_decision.py` | `064c589f33711b4afd5de995f0132562cd5808ca1b420444a24c68ddeadb8526` |
| `src/palimpsest/memory_decision_world.py` | `d518e0cdaa6ac2352c7ed681ca85d7722708b50feb106ad0f9cb8c3f6fa75991` |
| `src/palimpsest/engine.py` | `f40fcce73a8a1600610f191e06b1b094c020c204dc9c2457d4447759eb1225b5` |
| `src/palimpsest/replay.py` | `c1eb446745ce90ad6063de342ab58e19fd9807a0fdd3669628c6f5935c5826c8` |
| `docs/reports/memory-m0/local_cue-history.json` | `055b32ef3e3554234b3eb70df15b9d2b424cebc8e5a4901e7edfc3ab42267621` |
| `docs/reports/memory-m0/paired_cue-history.json` | `c7d85452157d7beceacf3be8b3e667008f0d555fa77bcaf26b6a2468912e2729` |
| `uv.lock` | `8a7a880d020c1907e221575fda65642241f809fc628a55381f1b6137bff1b732` |

## Pre-launch (once, before starting the launcher)

1. **Clean tree and green CI.** The worktree `.worktrees/memory-m5` is clean at the decision's head, CI is green on
   that head, and every pin above matches. `upstream/fly-gym` is initialised and clean at `8d96459`. The launcher
   re-checks the tree, the submodule and the pins before every row.
2. **No earlier evidence.** There is no `memory-m5-rNN` evidence directory and no `memory-M5-*` ledger row.
   `memory-m5-batch/` holds only the decision.
3. **No tests after the GO.** No tests run in this worktree after the GO.
4. **Dry run.** `--dry-run` validates row 12's GO with `load_go` and prints its command and GO. It launches
   nothing.
5. **Host.** The host is on AC with the `performance` profile, and `scaling_max_freq` equals `cpuinfo_max_freq` on
   every policy. The lid stays open, and the owner stays logged in, since lingering is off.
6. **Disk.** `E` has at least 11.5 GiB free. The launcher checks this before every row.

## Post-run

1. **Analysis.** Run:

   ```
   scripts/analyze_memory_m5.py docs/reports/memory-m4/commitment-probe-block1.json docs/reports/memory-m5/escape-screen.json <E> --output <E>/memory-m5-analysis.json
   ```

   Readings come only from that output.
2. **Audit.** One scripted, independent, read-only audit, as listed in the protocol.
3. **Reports.** Write the RESULT, copy the compact evidence into `docs/reports/memory-m5/` with `SHA256SUMS`, and update
   the findings report, the closing status and the state file.
