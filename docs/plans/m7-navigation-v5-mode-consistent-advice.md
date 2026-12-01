# M7 navigation v5: mode-consistent advice

> **Status:** prospective protocol, revision 2 (1 December 2026, base `63d06ef`). It supersedes the earlier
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

## Question

Why did v4's augmented students collapse to a near-constant action that ignores their inputs, and
does a cheap corpus or budget change fix it? There are three candidate explanations, and none of
them is established:

- **Mode averaging.** The teacher labels in two modes: `[0.7, steer]` and a fixed recovery label
  `[-0.35, ±0.1]`. A private counter selects the mode, and the student cannot track it because
  backpropagation is truncated at 32 rows.
- **Under-training.** The fixed 1,440-update clock may be too short for the larger corpus.
- **Something else,** such as tanh saturation of the trained encoder or readout. The recurrent weights
  are frozen (`train_rnn_weights=False`), so only those two parts are trained.

An independent review noted the following, and the protocol takes it on board. Mode averaging alone
predicts a turn output that still tracks the goal bearing, but seeds 11 and 12 had turn std ≤ 0.003.
A0 therefore makes **no causal claim**, and the v4 S2 per-seed action means were known before A0 was
frozen. Which explanation, if any, a fix addresses is decided empirically by the v5-S1 screen.

## Stages

One attempt per stage. Every stage runs under `scripts/run_research_stage.py`:

- systemd unit and cgroup census;
- ledger `/home/utkarsh/.local/state/palimpsest/research-ledger.jsonl`;
- k = 1;
- worst case = RuntimeMaxSec + 5;
- stage names prefixed `v5-`.

The first fault, refusal or kill is an operational failure. It ends v5 and leaves later stages
`not_started`.

| Stage | Content | Kill / worst CPU-s | Continue only if |
| --- | --- | --- | --- |
| v5-A0 | `scripts/analyze_male_navigation_v5_a0.py`. A descriptive label census, the R1 fragment pin, and G1 calibration on the six v4 checkpoints (eval only); no training, no simulator. | 300 / 305 | units gate, then G1 calibration |
| v5-S1 | `scripts/train_male_navigation_v5.py`. A five-arm screen × seeds 10/11/12 on the v4 clock and remainder domain (details below). | 4,000 / 4,005 | the screen selects an arm |
| v5-P6 | Probe of the v5 binding (S1 shas hard-coded) plus one `engine.py` allow-list line, under v4 Amendment 2's invariants. | 120 / 125 | the probe passes |
| v5-S2 | Fresh development scenes **3180–3183**, 24 owners: the old arm (reference) and the selected arm (gated). | 4,430 / 4,435 | **≥ 3/4 goals per selected-arm seed** |
| v5-S3 | Fresh held-out scenes **3190–3197**, 48 owners. Needs a **separate owner GO**; the scenes are not minted until then. | 8,750 / 8,755 | **≥ 6/8 goals per selected-arm seed** |

The five v5-S1 arms are:

| Arm | Corpus | Updates |
| --- | --- | ---: |
| `old-corpus` | v4 old corpus | 1,440 |
| `augmented-v4` | v4 augmented corpus (the control) | 1,440 |
| `augmented-r1` | old prefix + R1 fragments | 1,440 |
| `augmented-4x` | v4 augmented corpus | 5,760 |
| `augmented-r1-4x` | old prefix + R1 fragments | 5,760 |

R1 fragments are the maximal runs of planner-labelled advice rows pinned by A0. Each is its own source,
and the hidden state resets at its start.

**G1 (per model, recorded-dev 1008–1011, teacher rows only).** G1 gates on heading only. Every
recorded-dev teacher target has forward exactly 0.7, because those runs had no contacts, so a velocity
spread check is undefined there. A model passes G1 when both hold:

- its heading circular std is ≥ 0.5 × the target's;
- its correlation with the target heading is > 0 and finite.

Velocity MAE and spread are reported only. G1 is an open-loop proxy: the closed-loop goals in v5-S2 are
the only capability test.

**G1 calibration in A0.** Before S1 runs, A0 applies the frozen G1 to the six retained v4 S1 checkpoints.
G1 is usable only if v4's old-corpus arm passes and v4's augmented arm fails on every seed. If it does
not, v5 stops (`g1-uncalibrated-stop`), because G1 would not detect the collapse it exists to catch.

**Screen rule (`select`).**

- The screen is void if `old-corpus` fails G1 on any seed (positive control).
- The screen is void if `augmented-v4` passes on any seed (negative control). Both arms reproduce v4's
  schedules exactly.
- Otherwise the selected arm is the first of `augmented-r1`, `augmented-4x`, `augmented-r1-4x` that
  passes on every seed.
- If none does, v5 stops, and the screen is published as the finding.

No scene is minted before selection. Selection uses only training and recorded-dev rows, so fresh
scenes stay untouched. Testing three candidates is disclosed.

**Reported, not gating:** eval-mode loss by row type, the A0 census, and the v4 S2 collapse summary.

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

**Worst case through v5-S2** = 305 + 4,005 + 125 + 4,435 = **8,870**, which fits.

**v5-S3 is admitted only if the measured v5 charge through v5-S2 is ≤ 4,394.164773.**

- Expected charge through v5-S2 is ≈ 1,500 (screen ≈ 1,000).
- Basis: v4 S1 measured 173.589 CPU-s and v4 S2 measured 413.050 CPU-s.
- Before each stage, the runner admits it against the lane total.

## Not claimed

- A0 makes no causal claim.
- No claim about topology, biology or physical behaviour.
- No generality beyond these seeds, scenes and budget.
- A0 is descriptive.
- A pass or fail is about this fixed procedure only.
- `qualification_claims` is empty until a held-out pass is independently audited.
