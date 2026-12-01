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

Both bundles are kept in this directory, which replaces the lost copies under `runs/m5-acquisition-batch-20261002/`.
They are **new** bytes, not the 2026-10-02 bundles: the batch protocol differs only in `case_protocol_sha256`. Every
consumer must re-pin them explicitly.

An independent audit is pending. It is AI review, not human acceptance.
