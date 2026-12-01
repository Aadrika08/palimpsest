# M7 navigation v6: locate the heading collapse, then screen fixes aimed at it

> **Status:** prospective protocol (2 December 2026). This is a new study, not an amendment of v5. v5 stopped
> after its S1 screen (`no-candidate-passed-G1`; `docs/reports/male-v5-s1/RESULT.md`). Stage decisions are taken by
> Claude under the owner's delegation of 2026-12-01. Each stage still has a manifest, an independent AI review
> and one attempt. The JSON [protocol](m7-navigation-v6-collapse-diagnosis-protocol.json) is authoritative.

## Why v6, and the honest odds

In v5-S1, filtering recovery labels lowered velocity error, but heading stayed collapsed on seeds 11 and 12 in every
augmented arm, often exactly constant over 1,228 varied inputs. An exactly constant output suggests that no input
signal reaches the output at all. Candidate places it could be lost:

- the trained encoder (`Linear(388→136)` then tanh);
- the two output-node states feeding the readout;
- the readout head (`Linear(2→128)`, ReLU, `Linear(128→64)`, ReLU, `Linear(64→2)`), whose ReLUs can all die;
- a saturated pre-tanh heading output.

v6 first **measures** which of these holds (D0), then screens only fixes aimed at the flagged place.

**Odds.** In v4 S2, even the uncollapsed original-corpus models reached only 1, 2 and 1 of 4 goals. G1 is an
open-loop proxy, so passing it does not predict ≥ 3/4 closed-loop goals. The realistic best case by 10 December is a
cleaner negative: the model is no longer collapsed but still cannot navigate. A capability pass is possible but not
expected.

## Stages (navigation lane; 12,623.96 CPU-s left after v5)

| Stage | Content | Kill / worst CPU-s | Continue only if |
| --- | --- | --- | --- |
| v6-D0 | `scripts/diagnose_male_navigation_v6_d0.py`. Eval-only diagnostic over the 21 retained checkpoints (rule below). | 300 / 305 | outcome `flagged` |
| v6-S1 | Fix screen over the frozen v5 trainer machinery. Controls: `old-corpus` and `augmented-v4`. Candidates are chosen from the flags by the fixed mapping below, at most 4. Selection by the v5 G1 and `select` rules, unchanged. | 4,000 / 4,005 | an arm is selected |
| v6-P | Binding plus engine probe (the v5 S2 port, re-pointed to v6 S1 and v6 scenes) | 120 / 125 | probe passes |
| v6-S2 | Fresh development, 24 owners, ≥ 3/4 goals per gated seed | 4,430 / 4,435 | gate |
| v6-S3 | Fresh held-out, 48 owners, ≥ 6/8 goals per gated seed, separate GO | 8,750 / 8,755 | gate |

Worst case through v6-S2: 305 + 4,005 + 125 + 4,435 = 8,870 ≤ 12,623.96. **v6-S3 is admitted only if the
navigation ledger total stays ≤ 14,400 − 8,755 = 5,645.** Expected total through v6-S2 is about 1,776 + 1,000 = 2,776.

**Time box.** If v6-S1 has not run by 6 December 2026, v6 stops and the closing status report is written instead.

## D0 rule (frozen in the script)

**Sets.**

- Collapsed set C: retained models whose recorded G1 heading circular-std ratio is < 0.1.
- Healthy set H: the old-corpus models.

**Flags** (comparing medians over C with medians over H):

| Flag | Condition |
| --- | --- |
| `output_saturation` | median fraction of rows with \|pre-tanh heading\| > atanh(0.99) ≥ 0.9 |
| `encoder_constant` | median fraction of encoder units with std < 1e-3 is ≥ 0.5 and ≥ 2 × median(H) + 0.05 |
| `readout_dead` | median fraction of dead readout ReLUs (layer 1 or layer 2) ≥ 0.9, while H's medians are < 0.5 |
| `readout_input_constant` | median std of the readout input ≤ 0.1 × median(H) |

If nothing is flagged, v6 stops and no fix is guessed.

## Flag-to-candidate mapping (fixed now, before D0 runs)

All candidates use the R1 corpus and the 1× clock (1,440 updates × 32 rows). Each changes exactly one training
setting.

| Flag | Candidates, in screen order |
| --- | --- |
| `readout_dead`, `readout_input_constant` or `encoder_constant` | `r1-lr1e-4` (Adam learning rate 1e-4 instead of 1e-3); `r1-clip0.1` (gradient-norm cap 0.1 instead of 1) |
| `output_saturation` | `r1-turnclip` (advice heading targets clipped to ±π/2); `r1-turndrop` (advice rows with \|heading target\| > π/2 dropped, splitting fragments) |

The candidate set is the union over raised flags, in the order above, with at most 4 candidates. Screen arms = the
two controls plus the candidates.

## Multiplicity and forking paths

- **Earlier candidates:** v5 screened 3 candidates (R1, 4×, R1+4×). v6 adds up to 4, which makes up to 7 in total.
  All were selected on training and recorded-dev rows only.
- **D0 timing:** D0's thresholds and the mapping were written after seeing v5-S1's G1 values, but before any D0
  measurement.
- **Fresh scenes:** none has been used by v5 or v6. They are the only capability test.

## Scenes

v6-S2 and v6-S3 use new IDs, chosen by a roster screen over all refs, worktrees and retained roots before minting.
They must exclude 3160–3163, 3170–3177 (v4) and 3180–3183, 3190–3197 (reserved by v5, never generated). The IDs and
the screen go in the v6-S2 manifest.

## Not claimed

- No causal claim beyond the D0 measurements.
- No capability claim unless a held-out pass is independently audited.
- No topology, biology or physical claims.
