# W23 draft: provenance of numbers typed in prose (not macros)

Generated macros cover results. These prose-only constants trace to retained evidence (checked 2026-11-21):

| Draft text | Source |
| --- | --- |
| 10 continuation pairs, 5 replay trajectories, 10 overhead seeds | `paper/evidence/authority-replay-v1` summary (`ContinuationDeclared`, `ReplayDeclared`, `OverheadDeclaredSeeds`) |
| 69/111 first campaign | `initial-attempt/retention.json` (`completed: 69`) |
| 92 matched ticks, 30-event digest, tick-0/revision-1 receipt | `authority-replay-v1/worked-chain/chain.json` (`continuation_ticks: 92`) |
| 8-tick prefix, 100-tick comparison, 20 warm-up / 200 measured | frozen protocol under `authority-replay-v1` |
| 158 CPU-s, 55-s offline check | `paper/ARTIFACT.md:144` |
| 17 axiom reports, nine Lean modules | `formal/change-audit/evidence/parent-independent-axioms.log` |
| 16 conditions x 64 ticks = 1,024 | `docs/progress.md:33` (sixteen completed 64-tick conditions, zero input-contact ticks); `condition-manifest.json` only records `condition_count: 16` |
| 44/48 cells, 120 correction pairs | `docs/progress.md:110-117`, `m5-development-readout-44.md:11` |
| Recovery-navigation held-out did not qualify | `docs/progress.md:315-320` (48-owner held-out stage completed, no capability) |
| Puck v4: scene-ID admission only | `docs/reports/puck-v4-s1-2026-11-08/README.md` (attempt 1 refused) and `docs/reports/puck-v4-s1-attempt-2/README.md` (attempt 2 admitted); no later puck v4 stage exists |
| Augmented near-constant actions | `docs/reports/male-v4-s2/RESULT.md:58-60` (cause not established) |
| Loss ~11-12x (11.4, 12.2, 11.2), 7,197 vs 2,117 rows | `docs/reports/male-v4-s2/UNDERFIT-NOTE.md` (S1 report sha `6ca8af5f...`); descriptive, not a controlled test |
| 12 episodes, 4 scenes | now macros `\MaleVfourEpisodes`, `\MaleVfourScenes` |

| 1,214.4 CPU-s pilot tree vs 1,222.455 aggregate | `docs/reports/change-audit-runtime-pilot-v1-2026-11-05.md:24,26`: parent CLI tree 1214.384515; aggregate charged (incl. audit) 1222.455497 |
| No retries in the pilot | same report, line 3 ("no retries or replacement roots") |
| Puck attempt 2 ran under Amendment 1 | `puck-v4-s1-attempt-2/README.md:3` (approved by owner 2026-11-09); attempt 1 protocol allowed no retry |

Not re-derived from raw data: the 8/100/20/200-tick protocol constants and the puck statement beyond the progress notes.

## Component-wise restore ablation (added 2026-11-23)

| Claim in prose | Source |
| --- | --- |
| Component ablation numbers (\Comp* macros: arms, seeds, ticks, counts, CPU-s) | `paper/generated/component-ablation.tex`, built by `paper/scripts/build_component_ablation.py` from `paper/evidence/authority-component-v1/` (re-derives each seed's analysis and refuses on disagreement) |
| "one attempt", "pre-specified" (committed before the run; not third-party registered), owner GO | `paper/studies/authority_component_v1/protocol.json` (sha256 b6e6e956...), `go.json`; run commit tag `authority-component-v1-run` (afb50cc) |
| "We had predicted that no single component would repair the first action" | `protocol.json` `prediction_from_code`, committed before the run |
| "Hybrids pass per-component validation but need not be reachable states" | `protocol.json` `hybrid_coherence`; AI review 2 in `paper/studies/authority_component_v1/REVIEWS.md` |
| "localizes the first-action change to stale recurrent hidden state" (abstract, conclusion) | same evidence: leave-one-out hidden changes tick-0 action 6/6, add hidden alone repairs 6/6, no other component changes tick-0 action |
| "first action changed only when recurrent controller state was stale" | generator asserts, over all 90 non-reference rows, first-action change iff hidden came from the donor |
| wrapper unchanged / application only revision | generator `clean()` requires both scientific and revision agreement; `revision_only()` requires non-revision agreement and a revision-first divergence (AI review 3 caught the earlier overclaim) |

## Review-fix pass (added 2026-12-01)

| Claim in prose | Source |
| --- | --- |
| "input reaches the action nodes one recurrent update later, so the first action depends only on the prior hidden state" | `upstream/fly-gym/models/connectome_rnn_model.py` step/forward: one update `h' = lerp(h, phi(W h + b + x@input_nodes))`, action read from `h'[output_nodes]`; premise: input nodes (visual, bristle, JO) and descending output nodes are disjoint in the pinned graph (verified in re-review 2026-12-01); data: leave-one-out observation changes hidden at tick 0 but not the action (independent evidence review, 2026-11-25) |
| `\CompHybridArms` (hybrids excluding the all-snapshot reference) | `build_component_ablation.py`: `arms_per_seed - 1`, asserts exactly one `full` arm |
| `\CompHiddenOnlyLater`, `\CompHiddenOnlyTick` ("action still diverged from tick ... on .../... seeds") | `build_component_ablation.py`: `first_action_divergence_tick` of arm `add:controller_hidden`; refuses if any is tick 0 or none diverge |
| `\FaultCases`, `\FaultFalseAcceptCases` ("41 units (15 of 18 cases)") | `build_authority_evidence.py`: number of protocol fault cases; cases with at least one weak-predicate false acceptance |
| quoted weak predicates | `paper/evidence/authority-replay-v1/protocol.json` `naive_predicate` (cases A1 and R2), verbatim |
| "first divergence ... first disagreeing field in sorted name order" | `fault_matrix.first_divergence` and `src/palimpsest/replay.py` scan fields in `sorted()` order |
| "affordable counts round down, required counts and radii round up" | `build_audit_affordability.py` (`int(value // per_scenario)` for affordable counts) |
