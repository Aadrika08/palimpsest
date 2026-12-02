# Memory stage memory-M0: result (both E/U history bundles regenerated; fitted U non-empty)

memory-M0 ran once on 2026-12-02. Claude granted the GO under the owner's delegation of 2026-12-01 (`go-M0.json`:
protocol `040f5543…`, batch protocol `97015fef…`, tree `aa9eeac`).

- **Receipt:** `complete`, `drained`, returncode 0, no survivors.
- **Cost:** **64.958 CPU-s** charged, 224.5 s wall. The memory lane now stands at **64.958** of 43,200.
- **Batch:** `complete`, with `source_unchanged: true`.

| Bundle | sha256 | Fitted U |
| --- | --- | --- |
| `local_cue-history.json` | `055b32ef3e355423…` | rules `[{trigger: cue_changed, relation: local_cue}]` |
| `paired_cue-history.json` | `c7d85452157d7bec…` | rules `[{trigger: cue_changed, relation: paired_cue}]` |

Both bundles are kept in this directory. They are **new** bytes, regenerated in place of the lost 2026-10-02 bundles
and never presented as them; they are not copied into `runs/m5-acquisition-batch-20261002/`. The batch protocol
differs only in `case_protocol_sha256`, and every consumer must re-pin the bundles explicitly.

The independent audit found that the fitted U payloads are **byte-identical** to the lost bundles: `e4c8283a…` for
local and `b742a935…` for paired, the values recorded in `docs/reports/m5-recorded-history.json` and in the pilot-v2
audits. Only the E hash and the U envelope differ, because the run IDs are new. Behaviour is therefore comparable with
pilot-v2.

An independent read-only audit confirmed the stage:

- **Integrity:** the receipt, the ledger (64.958272 = work + supervisor time) and the GO pins all check out.
- **Runs:** all 8 completed, each with 410 ticks, gate closed and exactly one cue trigger.
- **Histories:** re-collecting the retained runs gives byte-identical bundles.
- **Writes:** nothing was written outside the evidence directory.

It is AI review, not human acceptance.
