# Memory stage memory-M1-smoke: result (infrastructure validated; M1 caps unchanged)

memory-M1-smoke ran once on 2026-12-02. Claude granted the GO under the owner's delegation of 2026-12-01
(`go-M1-smoke.json`: protocol `1c76a58c…`, manifest `1d20b3b2…`, tree `b306279`). It is an infrastructure smoke on
row 12, not a feasibility result, and it reports no contrast.

**Receipt and charge.** The receipt is `complete` and `drained`, returncode 0, no survivors. It charged **97.804
CPU-s** over 138.6 s of wall time, which brings the memory lane to 162.762 of 43,200.

| Owner | Status | Raw audit | Cgroup CPU-s (rusage) | Notes |
| --- | --- | --- | --- | --- |
| change acquisition | acquired | pass | 48.343 (48.379) | 727 ticks, 72.1 s owner wall |
| change, no-U condition | scored, goal | pass | 41.403 (41.440) | 535 continuation ticks, 58.5 s owner wall, 0.0699 s/tick |

Both owner cgroup leaves were drained and removed.

**Timing rule.** The condition's projected 900-tick wall is 84.1 s, against a limit of 135 s. The acquisition took
72.1 s and 727 ticks, against limits of 135 s and 1,080 ticks. Nothing exceeded its limit, so `raise_m1_caps: false`
and the M1 caps stay as written.

**What this retires.** Before this run, three things had never been exercised. All three now work:

- the copied `audit_run` and `audit_prefix_failure` on real v3 recordings;
- the real cgroup-v2 owner leaves, including CPU measurement and drain proof;
- per-owner timing on family geometry.

Row 12 differs from row 4 in `route_first_side` and `subject_first_side`, so these timings are indicative for row 4,
not exact.
