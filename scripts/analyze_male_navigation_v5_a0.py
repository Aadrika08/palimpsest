"""Navigation v5 stage A0: offline label diagnosis of the frozen v4 corpus. No training, no simulator.

Question: did the v4 augmented students collapse because squared-error training averaged the analytic
teacher's two label modes (planner [0.7, steer] vs recovery [-0.35, +-0.1], switched by a private
counter), because old and advice targets live in different spaces, or neither?

Reads (all retained, all re-verified before use):
* the S0f data manifest (sha256 pinned below);
* old arm arrays from S0f ``historical-arrays.npz`` -- every source must hash (features+targets bytes) to
  its manifest ``feature_target_sha256``;
* the 12 S0e advice recordings -- features recomputed with ``male_model.features`` (byte-identical to the
  T-f port) and every source must hash to its manifest ``feature_target_sha256``;
* the 12 v4 S2 augmented-arm evaluation recordings (recorded policy actions only).

Writes one JSON report to ``--output`` (exclusive create). The decision rule and thresholds are
``THRESHOLDS`` and ``decide`` below, frozen before the run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import sys

import numpy as np

DATA_MANIFEST_SHA256 = '4a1be0920f01a3d36df4f9a48b7906fefbd4efd128e1ffaa1ff2759a010e2fa3'
PLANNER_FORWARD, RECOVERY_FORWARD = 0.7, -0.35
THRESHOLDS = {
    'min_recovery_fraction': 0.1,         # p: share of advice rows labelled by the recovery branch
    'min_between_mode_share': 0.5,        # share of advice forward-label variance between the two modes
    'collapse_tolerance': 0.1,            # |collapsed mean - augmented-arm label mean| per component
    'turn_std_ratio_range': (0.5, 2.0),   # planner-mode turn-label std, advice vs old
}
SEEDS = (10, 11, 12)
DEV_SCENES = (3160, 3161, 3162, 3163)


def fts(features, targets):
    return hashlib.sha256(np.ascontiguousarray(features).tobytes() + np.ascontiguousarray(targets).tobytes()).hexdigest()


def mode_of(targets):
    """Label branch from the label itself: recovery labels have forward -0.35, planner labels 0.7."""
    forward = targets[:, 0]
    recovery = np.isclose(forward, RECOVERY_FORWARD, atol=1e-6)
    planner = np.isclose(forward, PLANNER_FORWARD, atol=1e-6)
    return recovery, planner


def between_share(values, groups):
    """Fraction of the variance of ``values`` explained by the boolean ``groups`` split."""
    total = float(np.var(values))
    if total == 0.0:
        return 0.0
    mean = float(np.mean(values))
    between = sum(float(np.mean(g)) * (float(np.mean(values[g])) - mean) ** 2 for g in (groups, ~groups) if g.any())
    return between / total


def rising_edge_within(contact, k):
    """Per row: did a contact rising edge occur in the last k rows (inclusive)? A student-side mode predictor."""
    contact = np.asarray(contact, bool)
    edge = contact & ~np.concatenate([[False], contact[:-1]])
    out = np.zeros(len(contact), bool)
    last = -10**9
    for i, e in enumerate(edge):
        if e:
            last = i
        out[i] = i - last < k
    return out


def label_metrics(old_targets, advice):
    """old_targets: (n,2) old-arm train targets. advice: list of dicts with targets, before_count, contact, bearing."""
    a_t = np.concatenate([x['targets'] for x in advice])
    rec, plan = mode_of(a_t)
    o_rec, o_plan = mode_of(old_targets)
    aug = np.concatenate([old_targets, a_t])
    state_rec = np.concatenate([x['before_count'] > 0 for x in advice])
    pred = {k: float(np.mean(np.concatenate([rising_edge_within(x['contact'], k) for x in advice]) == rec)) for k in (32, 45)}
    bearing = np.concatenate([x['bearing'] for x in advice])
    turn_corr = float(np.corrcoef(a_t[plan, 1], bearing[plan])[0, 1]) if plan.sum() > 2 else None
    return {
        'advice_rows': int(len(a_t)), 'old_train_rows': int(len(old_targets)),
        'advice_recovery_fraction': float(rec.mean()), 'advice_planner_fraction': float(plan.mean()),
        'advice_unclassified_rows': int((~rec & ~plan).sum()),
        'old_recovery_fraction': float(o_rec.mean()), 'old_planner_fraction': float(o_plan.mean()),
        'old_unclassified_rows': int((~o_rec & ~o_plan).sum()),
        # Consistency of the label-derived mode with the recorded private teacher counter.
        'recovery_rows_with_counter_before': float(state_rec[rec].mean()) if rec.any() else None,
        'counter_rows_labelled_recovery': float(rec[state_rec].mean()) if state_rec.any() else None,
        'advice_between_mode_forward_share': between_share(a_t[:, 0], rec),
        'label_mean': {'old': old_targets.mean(axis=0).tolist(), 'advice': a_t.mean(axis=0).tolist(), 'augmented': aug.mean(axis=0).tolist()},
        'planner_turn_std': {'old': float(old_targets[o_plan, 1].std()) if o_plan.any() else None,
                             'advice': float(a_t[plan, 1].std()) if plan.any() else None},
        'turn_abs_max': {'old': float(np.abs(old_targets[:, 1]).max()), 'advice': float(np.abs(a_t[:, 1]).max())},
        'reported_only': {'planner_turn_vs_goal_bearing_corr': turn_corr,
                          'mode_predicted_by_contact_edge_within_k': pred},
    }


def r1_fragments(targets):
    """Filter R1 as data: maximal runs [start, stop) of planner-labelled rows; recovery rows are dropped.
    Each run becomes its own training fragment (hidden-state reset at its start) in v5-S1."""
    _, planner = mode_of(np.asarray(targets))
    runs, start = [], None
    for i, keep in enumerate(planner.tolist() + [False]):
        if keep and start is None:
            start = i
        elif not keep and start is not None:
            runs.append([start, i]); start = None
    return runs


def decide(m, collapsed, t=THRESHOLDS):
    """Outcome (a) mode averaging -> R1 filter; (b) target-space mismatch; (c) neither. Pure."""
    lo, hi = t['turn_std_ratio_range']
    ps = m['planner_turn_std']
    units_ok = (m['old_unclassified_rows'] == 0 and m['advice_unclassified_rows'] == 0 and
                m['turn_abs_max']['old'] <= math.pi + 1e-6 and m['turn_abs_max']['advice'] <= math.pi + 1e-6 and
                ps['old'] and ps['advice'] and lo <= ps['advice'] / ps['old'] <= hi)
    mean = m['label_mean']['augmented']
    explained = {str(s): all(abs(collapsed[str(s)]['mean'][i] - mean[i]) <= t['collapse_tolerance'] for i in (0, 1)) for s in SEEDS}
    checks = {'units_consistent': bool(units_ok),
              'recovery_fraction': m['advice_recovery_fraction'] >= t['min_recovery_fraction'],
              'between_mode_share': m['advice_between_mode_forward_share'] >= t['min_between_mode_share'],
              'collapse_explained_every_seed': all(explained.values())}
    if not checks['units_consistent']:
        outcome = 'b-target-space-mismatch'
    elif all(checks.values()):
        outcome = 'a-mode-averaging-apply-R1'
    else:
        outcome = 'c-neither-stop-v5'
    return {'outcome': outcome, 'checks': checks, 'collapse_explained_by_seed': explained, 'thresholds': t}


def _sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def load(evidence_root):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
    from palimpsest import male_model, records
    root = Path(evidence_root)
    mpath = root / 'male-v4-data/S0f/data/data-manifest.json'
    if _sha(mpath) != DATA_MANIFEST_SHA256:
        raise SystemExit('data manifest differs from the S0z pin')
    manifest = json.loads(mpath.read_text())
    if male_model.digest(male_model.FEATURE_PROTOCOL) != manifest['feature_protocol_sha256']:
        raise SystemExit('feature protocol differs from S0f')
    hist = np.load(root / 'male-v4-data/S0f/data/historical-arrays.npz')
    old_train = manifest['arms']['old']['train']
    old_targets = []
    for i, src in enumerate(old_train):
        f, t = hist[f'source{i:03d}_features'], hist[f'source{i:03d}_targets']
        if len(t) != src['ticks'] or fts(f, t) != src['feature_target_sha256']:
            raise SystemExit(f'old source {i} differs from its manifest hash')
        old_targets.append(t)
    advice = []
    for src in manifest['new_sources']:
        rows = list(records.iter_ticks(Path(src['path']) / 'recording'))
        feats = np.stack([male_model.features(r) for r in rows])
        targs = np.stack([np.asarray(r['nav_advice_action']) for r in rows])
        if len(rows) != src['ticks'] or fts(feats, targs) != src['feature_target_sha256']:
            raise SystemExit(f'advice source {src["run_id"]} differs from its manifest hash')
        sensors = np.stack([np.asarray(r['sensors'], np.float64) for r in rows])
        advice.append({'run_id': src['run_id'], 'feature_target_sha256': src['feature_target_sha256'],
                       'targets': targs, 'before_count': np.array([r['nav_teacher_before'][0] for r in rows]),
                       'contact': sensors[:, 0] > 0.5, 'bearing': np.arctan2(sensors[:, 3], sensors[:, 2])})
    collapsed = {}
    for seed in SEEDS:
        acts = []
        for scene in DEV_SCENES:
            case = root / f'male-v4-s2/eval/dev-{scene}-seed-{seed}-augmented'
            runs = [p for p in case.iterdir() if (p / 'recording').is_dir()]
            if len(runs) != 1:
                raise SystemExit(f'{case.name}: expected one recording')
            acts += [np.asarray(r['action'], np.float64) for r in records.iter_ticks(runs[0] / 'recording')]
        a = np.stack(acts)
        collapsed[str(seed)] = {'ticks': int(len(a)), 'mean': a.mean(axis=0).tolist(), 'std': a.std(axis=0).tolist()}
    return np.concatenate(old_targets), advice, collapsed


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--evidence-root', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args(argv)
    old_targets, advice, collapsed = load(args.evidence_root)
    metrics = label_metrics(old_targets, advice)
    report = {'schema': 'm7-navigation-v5-a0-v1', 'metrics': metrics, 'collapsed_v4_s2_augmented': collapsed,
              'decision': decide(metrics, collapsed), 'qualification_claims': [],
              # Consumed by v5-S1 only when the outcome is (a); pure function of the pinned advice targets.
              'r1_fragments': [{'run_id': x['run_id'], 'feature_target_sha256': x['feature_target_sha256'],
                                'rows': int(len(x['targets'])), 'fragments': r1_fragments(x['targets'])} for x in advice]}
    data = (json.dumps(report, indent=1, sort_keys=True) + '\n').encode()
    with open(args.output, 'xb') as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
    print(json.dumps({'status': 'completed', 'outcome': report['decision']['outcome'],
                      'report_sha256': hashlib.sha256(data).hexdigest()}))


if __name__ == '__main__':
    main()
