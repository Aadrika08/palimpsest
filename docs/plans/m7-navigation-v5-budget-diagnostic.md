# M7 navigation v5: is the augmented arm under-trained, or is its target unlearnable?

> **Status:** prospective, documentation-only draft (1 December 2026, base `63d06ef`). Nothing here
> authorizes source work, training, simulation, scene generation or held-out access. Every stage
> needs a reviewed execution manifest and an explicit owner GO naming its digest. The
> machine-readable [protocol](m7-navigation-v5-budget-diagnostic-protocol.json) is authoritative
> once frozen; until then both files are drafts.

## Relationship to v4 (supersedes nothing)

V4 stands as recorded: S2 ran once on 2026-11-20 and **failed its gate** (augmented 0/4 on every
seed; old-corpus 1/2/1), and S3 is `locked-permanently`
([result](../reports/male-v4-s2/RESULT.md)). V5 does not retry, amend or reinterpret v4. Scenes
3160–3163 (read) and 3170–3177 (locked) are never used by v5.

V5 **reuses the frozen v4 corpus** (S0z data manifest `4a1be092…`, retained under
`palimpsest-authored-test-evidence/male-v4-data`) instead of regenerating it. Every v5 stage that opens it
first re-hashes the retained files against the S0z pins; any mismatch blocks v5.

## Two explanations for the v4 failure

The retained evidence fits two explanations, which call for different next steps:

- **H-under (under-training).** The augmented corpus (7,197 rows) is larger and more varied than
  the old one (2,117), and 1,440 updates were not enough. Augmented terminal train loss was about
  12× the old arm's ([underfit note](../reports/male-v4-s2/UNDERFIT-NOTE.md)). If so, more updates
  should lower the loss and restore action variation.
- **H-label (unlearnable target).** The advice teacher is history-dependent: a private recovery
  counter advances with every query, and the student never sees it (v4 protocol, Related work).
  If advice labels depend on that hidden state, part of the advice-row loss cannot be reduced,
  and longer training converges to an average action. That matches the near-constant actions
  S2 recorded. Evidence for this reading: the augmented arm's train loss (~0.24) sits far
  above its recorded-dev loss (~0.06–0.07), and recorded-dev (sources 1008–1011) holds teacher
  rows only, so most of the train loss comes from advice or recovery rows.

Spending fresh scenes on a longer budget makes sense only under H-under. V5 therefore separates the
two on training and recorded-dev data alone, and **stops before any new scene ID is generated** if
H-under is not supported.

## Stages

One attempt per stage. The first fault ends v5 and leaves later stages `not_started`. Every stage
runs in a transient systemd unit charged from `cpu.stat usage_usec`, with `CPUQuota=100%` (k=1),
`TimeoutStopSec` ≤ 5 s and worst CPU = kill target + 5.

| Stage | Content | Opens | Simulator |
| --- | --- | --- | --- |
| P5 | Import probe for the changed trainer and the v5 evaluator/binding | nothing | no |
| D1 | Diagnostic training: both arms × seeds 10/11/12 on the matched clock to 11,520 updates, checkpoints and metrics at 1,440 / 2,880 / 5,760 / 11,520 | v4 corpus (re-hashed), recorded-dev 1008–1011 | no |
| R | Apply rule R to D1 metrics (a pure function of the D1 report; part of D1's unit) | D1 report | no |
| S1 | Matched-clock training of both arms × 3 seeds, fresh, to the selected budget B* | v4 corpus | no |
| S2 | Fresh development: 4 new scenes × 3 seeds × 2 arms = 24 owners | S1 checkpoints | yes |
| S3 | Fresh held-out: 8 new scenes, 48 owners, **separate owner GO** | S1 checkpoints | yes |

**D1 metrics** (all fixed before D1 runs; computed for each arm, seed and candidate budget):

- training loss **by row type**: teacher-prefix rows (sources 1000–1007), recovery rows
  (2100/2101), advice rows (augmented only; 3100–3103 × learners 10/11/12);
- recorded-dev loss on 1008–1011;
- action spread on recorded-dev inputs: standard deviation over rows of the forward and turn outputs.

D1 is a descriptive training diagnostic. It does not use any simulator scene and makes no capability
claim.

## Rule R (fixed in advance; selection uses only training and recorded-dev rows)

For an augmented seed s and a candidate budget B > 1,440, H-under is **supported at (s, B)** when
all three of these hold:

1. advice-row training loss at B ≤ **0.5 ×** its value at 1,440;
2. recorded-dev action spread at B, for both forward and turn, is ≥ **0.5 ×** the old arm's spread at 1,440 for
   the same seed;
3. recorded-dev loss at B ≤ its value at 1,440.

**B\*** is the smallest candidate at which all three augmented seeds are supported. If no candidate
qualifies, v5 **stops after D1**: the D1 report is published as a finding ("under-training is not
supported up to 8× the v4 budget"), no scene IDs are generated, and any redesign (for example a
student that can observe the recovery counter, or advice labels without hidden state) is a new owner
decision. The 0.5 factors are owner decision V3.

The old arm is trained to the same B\* so the clock stays matched; at large B it may overfit its
2,117 rows. This is disclosed and does not affect the gate, which is on the augmented arm only.

## Thresholds (unchanged; no relaxation)

- **Development (S2):** all 24 owners admitted and normal, and **each augmented seed independently
  ≥ 3/4 goals** (`last_outcome.reason == "goal"` within 600 ticks).
- **Held-out (S3):** only after an S2 pass **and a separate explicit owner GO**; all 48 owners normal,
  **≥ 6/8 per augmented seed**.
- No pooling, winning seed, retry, replacement, rescue, threshold or budget change. A kill or timeout
  is an operational failure that ends v5, never a non-goal.

## Fresh scene IDs

Candidates: **development 3180–3183, held-out 3190–3197** (owner decision V5). Before generation,
S2/S3 preparation repeats the v4 roster screen over all refs, worktrees and retained roots, and after
generation rejects canonical-scene, scientific-initial and payload duplicates against every prior
scene, as v4 did. The screen is not proof; the lost `brain` registries cannot be scanned.

## CPU lane and admission

Navigation lane: 14,400 CPU-s; charged by v4: **1,250.835**; remaining **13,149.165**.

Measured basis: v4 S1 trained six models × 1,440 updates in **173.589 CPU-s** (≈ 29 CPU-s per model
per 1,440 updates); v4 S2 used **413.050 CPU-s** (wall 541.7 s).

| Stage | Expected CPU s (basis) | Kill target s | Worst CPU s |
| --- | ---: | ---: | ---: |
| P5 | ≤ 30 | 120 | 125 |
| D1 | ≈ 1,400 (6 × 8 × 29) + metrics | 4,000 | 4,005 |
| S1 | ≤ 1,400 (B\* ≤ 11,520) | 4,000 | 4,005 |
| S2 | ≈ 413 (v4 measured) | 4,430 | 4,435 |
| S3 | ≈ 830 (2× S2) | 8,750 | 8,755 |
| **Through S2** | **≈ 3,250** | | **12,570** |

- Worst case through S2 is 12,570 ≤ 13,149.165 (slack 579.165), so P5–S2 are admissible even if every
  stage hits its kill target.
- S2 plus S3 at worst case (13,190) exceeds the remaining lane on its own, so worst-case admission
  through S3 is impossible. **S3 is admitted only if the measured v5 charge through S2 is ≤
  4,394.165 CPU-s** (13,149.165 − 8,755). Expected charge through S2 is about 3,250 (owner decision V6).
- Before each stage: remaining = 13,149.165 − Σ measured v5 charges, including failures and audits.
  Admit only if the stage's worst CPU ≤ remaining; otherwise stop, **blocked on budget**.

## Source changes (each needs diff-restricted review and tests before freeze)

1. **Trainer.** `scripts/train_male_navigation_v4.py` and `src/palimpsest/male_matched_budget_v4.py`
   fix the clock at 1,440 updates (`OPTIMIZER_UPDATES`). A v5 trainer takes the update count only
   from the declared candidate list {1,440, 2,880, 5,760, 11,520}, saves checkpoints at the declared
   budgets, and emits the D1 metrics. At B = 1,440 it must reproduce v4's S1 schedule derivation
   exactly (a regression test against `docs/reports/male-v4-s1/schedule-derivation.json`).
2. **Binding and evaluator.** v4's `NavigationBindingV4` hard-codes the v4 S1 index. V5 needs a
   v5 binding and a one-line `engine.py` allow-list entry under the same invariants as v4 Amendment 2
   (exact `type(...) is`, fresh roots only, lazy import). `engine.py` is shared source, so this needs
   independent review and owner approval (V7).
3. **Rule R** as a pure function with tests, including a fixture where advice loss plateaus (must stop)
   and one where it falls (must select).

## What v5 does not claim

No claim about topology, biology or physical behavior; no claim of generality beyond these seeds,
scenes and budgets; no attribution of v4's failure beyond what D1 measures. The D1 result is
descriptive whichever way rule R goes. `qualification_claims` is empty.

## Open owner decisions (recommended defaults)

- **V1. Corpus.** Reuse the frozen v4 corpus after re-hashing (recommended), rather than regenerate.
- **V2. Candidate budgets.** {1,440, 2,880, 5,760, 11,520} updates (recommended).
- **V3. Rule R factors.** 0.5 for advice loss and 0.5 for action spread (recommended).
- **V4. Stop rule.** Stop after D1 if rule R selects no budget, before any scene generation (recommended).
- **V5. Scene IDs.** Development 3180–3183, held-out 3190–3197, subject to the roster screen.
- **V6. S3 admission.** Keep generous kill targets; admit S3 only if measured charge through S2 is
  ≤ 4,394.165 CPU-s (recommended), rather than shrinking kill targets.
- **V7. Engine allow-list.** Approve a one-line `engine.py` entry for the v5 binding under v4
  Amendment 2's invariants.
- **V8. Matched clock.** Train the old arm to the same B\* (recommended), disclosing likely overfit.
