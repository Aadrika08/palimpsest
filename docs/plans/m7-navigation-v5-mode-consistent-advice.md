# M7 navigation v5: mode-consistent advice

> **Status:** prospective protocol (2 December 2026, base `63d06ef`). It supersedes the earlier
> draft [budget diagnostic](m7-navigation-v5-budget-diagnostic.md), which is kept as history and is
> never run. Each stage needs a reviewed execution manifest and an explicit owner GO naming this
> protocol's JSON sha256. The JSON [protocol](m7-navigation-v5-mode-consistent-advice-protocol.json)
> is authoritative.

## Relationship to v4

V4 stands: S2 **failed its gate** (augmented 0/4 on every seed) and S3 is `locked-permanently`. V5
does not retry or amend v4. It never uses scenes 3160–3163 or 3170–3177.

V5 reuses the frozen v4 corpus. That is the S0f data manifest `4a1be092…`, pinned by S0z. Its
sources are:

- old-arm arrays: `male-v4-data/S0f/data/historical-arrays.npz`;
- advice recordings: `male-v4-runs/S0e/collection/…`.

Every stage re-verifies each source against its manifest `feature_target_sha256` before using it.
The unpinned file `male-v4-data/S1/train/transient-arrays.npz` is never read.

## Hypothesis

The analytic teacher (`upstream/fly-gym/agents/teacher_analytic_agent.py:160-205`) labels in two
modes:

| Mode | Label |
| --- | --- |
| planner | `[0.7, steer]` |
| recovery | `[-0.35, ±0.1]` for a fixed run of queries after a new contact |

A private counter selects the mode. The student is recurrent, but backpropagation stops every 32
rows (`train_male_navigation_v4.py:293-296`). It cannot learn a counter that runs longer than 32
steps. Squared-error training then learns roughly the average of the two modes. This is
**consistent with** the near-constant augmented actions seen in v4 S2, but not yet tested.

V4's "train loss 12×" figure is a running mean over training, not a terminal loss (see the corrected
[underfit note](../reports/male-v4-s2/UNDERFIT-NOTE.md)). It is only suggestive.

## Stages

One attempt per stage. Every stage runs under `scripts/run_research_stage.py`:

- systemd unit, cgroup census, ledger `/home/utkarsh/.local/state/palimpsest/research-ledger.jsonl`;
- k = 1, worst case = RuntimeMaxSec + 5;
- ledger stage names are prefixed `v5-`.

The first fault, refusal or kill is an operational failure. It ends v5 and leaves later stages
`not_started`.

| Stage | Content | Kill / worst CPU-s | Continue only if |
| --- | --- | --- | --- |
| v5-A0 | `scripts/analyze_male_navigation_v5_a0.py`: label diagnosis; no training, no simulator | 300 / 305 | outcome `a-mode-averaging-apply-R1` |
| v5-S1 | matched-clock training (1,440 updates × 32 rows, v4 clock and remainder domain string unchanged) of both arms × seeds 10/11/12; old arm unchanged; augmented arm = old prefix + advice rows whose label is not recovery-mode (filter **R1**) | 2,160 / 2,165 | **G1** |
| v5-P6 | probe of the v5 binding (S1 shas hard-coded) and one `engine.py` allow-list line under v4 Amendment 2's invariants | 120 / 125 | probe passes |
| v5-S2 | fresh development scenes **3180–3183**, 24 owners; the worker accepts no other ID | 4,430 / 4,435 | **≥ 3/4 goals per augmented seed** |
| v5-S3 | fresh held-out scenes **3190–3197**, 48 owners; **separate owner GO**; scenes stay unminted until then | 8,750 / 8,755 | **≥ 6/8 goals per augmented seed** |

**A0 outcomes.** The rule is the pure function `decide` in the A0 script, frozen with this protocol.

- **(a) Mode averaging: continue to v5-S1 with filter R1.** All of these must hold:
  - old and advice targets are in the same space: every label is planner- or recovery-valued, \|turn\| ≤ π, and the planner-turn standard deviation ratio is within [0.5, 2];
  - the advice recovery fraction is ≥ 0.1;
  - the between-mode share of advice forward-label variance is ≥ 0.5;
  - each seed's v4 S2 collapsed mean action is within 0.1 of the augmented-arm label mean, on **both** components.
- **(b) Target-space mismatch:** stop. Fixing the targets is a new protocol decision.
- **(c) Neither:** stop. Publish A0 as a refutation of mode averaging.

**G1.** On recorded-dev 1008–1011 (teacher rows only), the filtered augmented model, on every seed,
must have:

- velocity standard deviation ≥ 0.5 × the teacher-target velocity standard deviation;
- wrapped heading standard deviation ≥ 0.5 × the teacher-target heading standard deviation;
- positive correlation with the targets on each channel.

If G1 fails, stop and publish S1 as the finding. No scene is minted before G1 passes.

**Reported, not gating:**

- loss by row type, from an eval-mode pass from reset over each training source (window 32);
- turn tracking of the goal bearing;
- how well recovery mode can be predicted from contact edges within 32 vs 45 rows.

## Thresholds (unchanged; no relaxation)

- **Development:** all 24 owners admitted and normal. Each augmented seed must independently reach
  ≥ 3/4 goals (`last_outcome.reason == "goal"` within 600 ticks).
- **Held-out:** only after a development pass and a separate GO. All 48 owners normal, and ≥ 6/8
  goals per augmented seed.
- No pooling, winning seed, retry, replacement or rescue. A kill or timeout is an operational
  failure, never a non-goal.

## Budget (navigation lane)

| Item | CPU-s |
| --- | ---: |
| Lane cap | 14,400 |
| Charged by v4 (ledger) | 1,250.835227 |
| Remaining | 13,149.164773 |

**Worst case through v5-S2** = 305 + 2,165 + 125 + 4,435 = **7,030**, which fits.

**v5-S3 is admitted only if the measured v5 charge through v5-S2 is ≤ 4,394.164773.**

- Expected charge through v5-S2 is ≈ 700.
- Basis: v4 S1 measured 173.589 CPU-s and v4 S2 measured 413.050 CPU-s.
- Before each stage, the runner admits it against the lane total.

## Not claimed

- No claim about topology, biology or physical behaviour.
- No generality beyond these seeds, scenes and budget.
- A0 is descriptive.
- A pass or fail is about this fixed procedure only.
- `qualification_claims` is empty until a held-out pass is independently audited.
