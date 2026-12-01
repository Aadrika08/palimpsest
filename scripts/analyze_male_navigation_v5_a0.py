"""Navigation v5 stage A0: descriptive label census of the frozen v4 corpus, and the R1 fragment pin.

No training, no simulator, no causal claim. A0 answers three narrow questions and pins one input:

* Units gate: are every old and advice target a planner ([0.7, steer]) or recovery ([-0.35, +-0.1])
  label with |turn| <= pi? If not, the arms do not share a target space and v5 stops (outcome b).
* Census (reported only): recovery fraction of advice vs old rows, label means (linear forward,
  circular turn -- the optimum of ``loss_for``'s 1-cos term), planner-turn spread, turn-vs-goal-bearing
  correlation of the labels, and how predictable recovery is from contact edges in 32 vs 45 rows.
* v4 S2 collapse, described (reported only): per-seed mean/std of the augmented policy's actions and
  whether its turn still tracks the goal bearing. The S2 per-seed means were known before this script
  was frozen; nothing here is gated on them.
* Pin: ``r1_fragments``, maximal runs of planner-labelled rows per advice source, consumed by v5-S1.
* G1 calibration gate: the v5-S1 collapse detector G1 (frozen in ``train_male_navigation_v5.gate_g1``
  before this runs) is applied to the six retained v4 S1 checkpoints on recorded-dev 1008-1011. It is
  usable only if v4's old-corpus arm passes and v4's augmented arm fails on every seed.

Which fix (if any) rescues the augmented arm is decided by the v5-S1 screen, not here.

Inputs, each re-verified before use: the S0f data manifest (sha pinned); old arrays (each source's
``feature_target_sha256``); the 12 S0e advice recordings (features recomputed with ``male_model.features``,
byte-identical to the T-f port, then hashed against the manifest); the v4 S2 ``report.json`` (sha pinned)
and its 12 augmented recordings (run name, tick count and every file sha checked against the report); the
six v4 S1 checkpoints (sha pinned) and the v4 S1 report (sha pinned), whose recorded-dev metrics each
reloaded checkpoint must reproduce before its G1 result counts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys

import numpy as np

DATA_MANIFEST_SHA256 = '4a1be0920f01a3d36df4f9a48b7906fefbd4efd128e1ffaa1ff2759a010e2fa3'
V4_S2_REPORT_SHA256 = 'c96534b7657630d8babea1d89a827009611009fca277d0b3a937111a335feae3'
PLANNER_FORWARD, RECOVERY_FORWARD = 0.7, -0.35
SEEDS = (10, 11, 12)
DEV_SCENES = (3160, 3161, 3162, 3163)


def _finite(x):
    return None if x is None or not math.isfinite(x) else float(x)


def fts(features, targets):
    return hashlib.sha256(np.ascontiguousarray(features).tobytes() + np.ascontiguousarray(targets).tobytes()).hexdigest()


def mode_of(targets):
    """Label branch from the label itself: recovery labels have forward -0.35, planner labels 0.7."""
    forward = np.asarray(targets)[:, 0]
    return np.isclose(forward, RECOVERY_FORWARD, atol=1e-6), np.isclose(forward, PLANNER_FORWARD, atol=1e-6)


def circular_mean(angles):
    return float(np.arctan2(np.mean(np.sin(angles)), np.mean(np.cos(angles))))


def corr(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or a.std() == 0 or b.std() == 0:
        return None
    return _finite(np.corrcoef(a, b)[0, 1])


def rising_edge_within(contact, k):
    """Per row: did a contact rising edge occur in the last k rows (inclusive)? A student-side mode predictor."""
    contact = np.asarray(contact, bool)
    edge = contact & ~np.concatenate([[False], contact[:-1]])
    out, last = np.zeros(len(contact), bool), -10**9
    for i, e in enumerate(edge):
        if e:
            last = i
        out[i] = i - last < k
    return out


def r1_fragments(targets):
    """Maximal runs [start, stop) of planner-labelled rows; v5-S1 trains each run as its own source
    (hidden-state reset at its start). Equals 'drop recovery rows' only when every row is classified."""
    _, planner = mode_of(targets)
    runs, start = [], None
    for i, keep in enumerate(planner.tolist() + [False]):
        if keep and start is None:
            start = i
        elif not keep and start is not None:
            runs.append([start, i]); start = None
    return runs


def label_metrics(old_targets, advice):
    a_t = np.concatenate([x['targets'] for x in advice])
    rec, plan = mode_of(a_t)
    o_rec, o_plan = mode_of(old_targets)
    aug = np.concatenate([old_targets, a_t])
    state_rec = np.concatenate([x['before_count'] > 0 for x in advice])
    bearing = np.concatenate([x['bearing'] for x in advice])
    pred = {str(k): float(np.mean(np.concatenate([rising_edge_within(x['contact'], k) for x in advice]) == rec)) for k in (32, 45)}

    def means(t):
        return {'forward': float(t[:, 0].mean()), 'turn_circular': circular_mean(t[:, 1]), 'turn_linear': float(t[:, 1].mean())}

    return {
        'advice_rows': int(len(a_t)), 'old_train_rows': int(len(old_targets)),
        'advice_recovery_fraction': float(rec.mean()), 'old_recovery_fraction': float(o_rec.mean()),
        'advice_unclassified_rows': int((~rec & ~plan).sum()), 'old_unclassified_rows': int((~o_rec & ~o_plan).sum()),
        'turn_abs_max': {'old': float(np.abs(old_targets[:, 1]).max()), 'advice': float(np.abs(a_t[:, 1]).max())},
        'recovery_rows_with_counter_before': _finite(state_rec[rec].mean()) if rec.any() else None,
        'counter_rows_labelled_recovery': _finite(rec[state_rec].mean()) if state_rec.any() else None,
        'label_means': {'old': means(old_targets), 'advice': means(a_t), 'augmented': means(aug)},
        'planner_turn_std': {'old': float(old_targets[o_plan, 1].std()) if o_plan.any() else None,
                             'advice': float(a_t[plan, 1].std()) if plan.any() else None},
        'planner_turn_vs_goal_bearing_corr_advice': corr(a_t[plan, 1], bearing[plan]),
        'recovery_predicted_by_contact_edge_within_k': pred,
    }


def units_gate(m, calibration=None):
    """A0 gates: one shared, bounded target space; then G1 separates v4's arms on every seed."""
    ok = (m['old_unclassified_rows'] == 0 and m['advice_unclassified_rows'] == 0 and
          m['turn_abs_max']['old'] <= math.pi + 1e-6 and m['turn_abs_max']['advice'] <= math.pi + 1e-6)
    calibrated = bool(calibration and calibration['calibrated'])
    outcome = ('b-target-space-mismatch' if not ok else
               'g1-uncalibrated-stop' if not calibrated else 'proceed-to-S1-screen')
    return {'outcome': outcome, 'units_consistent': bool(ok), 'g1_calibrated': calibrated}


REPRODUCE_RTOL = 1e-4


def reproduces(observed, recorded):
    """Reloaded checkpoint's recorded-dev metrics equal the v4 S1 report's (relative tolerance)."""
    return all(abs(observed[k] - recorded[k]) <= REPRODUCE_RTOL * max(abs(recorded[k]), 1e-12)
               for k in ('loss', 'velocity_mae', 'wrapped_heading_mae_radians')) and observed['ticks'] == recorded['ticks']


def calibration_verdict(results, reproduced=None):
    """results: {(seed, arm): gate_g1 dict}. Usable only if every checkpoint reproduced v4's recorded-dev
    metrics, old passes and augmented fails on every seed."""
    reproduced = {key: True for key in results} if reproduced is None else reproduced
    ok = all(reproduced.values())
    old = all(results[s, 'old-corpus']['passed'] for s in SEEDS)
    aug = all(not results[s, 'augmented']['passed'] for s in SEEDS)
    return {'checkpoints_reproduce_v4_recorded_dev': ok, 'old_corpus_passed_every_seed': old,
            'augmented_failed_every_seed': aug, 'calibrated': ok and old and aug,
            'models': {f'{s}:{a}': {**results[s, a], 'reproduces_v4': reproduced[s, a]} for s, a in sorted(results)}}


def calibrate_g1(root, hist, manifest):
    """Apply the frozen G1 to the six pinned v4 S1 checkpoints on recorded-dev (eval mode, no training)."""
    import io
    import types
    import torch
    repo = Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(repo / 'scripts')]
    import train_male_navigation_v4 as v4
    import train_male_navigation_v5 as v5
    from palimpsest import male_model, male_navigation_research_v4 as v4bind
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    dev = []
    for i, src in enumerate(manifest['arms']['old']['dev'], start=len(manifest['arms']['old']['train'])):
        f, t = hist[f'source{i:03d}_features'], hist[f'source{i:03d}_targets']
        if len(t) != src['ticks'] or fts(f, t) != src['feature_target_sha256']:
            raise SystemExit(f'dev source {i} differs from its manifest hash')
        dev.append({'features': np.ascontiguousarray(f), 'targets': np.ascontiguousarray(t)})
    targets = np.concatenate([ep['targets'] for ep in dev])
    args = types.SimpleNamespace(graph=repo / 'data/assets/flynn/male-reduced-v1/source-graph.json',
                                 graph_manifest=repo / 'data/manifests/malecns-reduced-neighborhood-v1.json',
                                 cell_source=repo / 'upstream/fly-gym/models/connectome_rnn_model.py')
    hooks = v4.Hooks(args)
    graph, _ = hooks.admit_model_inputs(v4.protocol())
    s1_report = root / 'male-v4-data/S1/train/report.json'
    if _sha(s1_report) != v4bind.REPORT_SHA256:
        raise SystemExit('v4 S1 report differs from its pin')
    recorded = {(m['seed'], m['arm']): m['recorded_development'] for m in json.loads(s1_report.read_text())['models']}
    results, reproduced = {}, {}
    for (seed, arm), digest in v4bind.CHECKPOINT_SHA256.items():
        raw = (root / 'male-v4-data/S1/train' / f'seed-{seed}-{arm}.pt').read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise SystemExit(f'v4 checkpoint {seed}/{arm} differs from its pin')
        state = torch.load(io.BytesIO(raw), map_location='cpu', weights_only=True)['state_dict']
        model = male_model.make_model(graph, args.cell_source, seed)
        model.load_state_dict(state)
        outputs = np.concatenate(v5.predict(model, dev, torch))
        results[seed, arm] = v5.gate_g1(outputs, targets, np)
        observed = hooks.evaluate(model, dev, math.inf, {'window': 32, 'training_seed': seed})
        reproduced[seed, arm] = reproduces(observed, recorded[seed, arm])
    return calibration_verdict(results, reproduced)


def collapse_summary(actions, bearings):
    a = np.asarray(actions, float)
    return {'ticks': int(len(a)), 'mean_forward': float(a[:, 0].mean()), 'mean_turn_circular': circular_mean(a[:, 1]),
            'std': [float(a[:, 0].std()), float(a[:, 1].std())], 'turn_vs_goal_bearing_corr': corr(a[:, 1], bearings)}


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
    old_targets = []
    for i, src in enumerate(manifest['arms']['old']['train']):
        f, t = hist[f'source{i:03d}_features'], hist[f'source{i:03d}_targets']
        if len(t) != src['ticks'] or fts(f, t) != src['feature_target_sha256']:
            raise SystemExit(f'old source {i} differs from its manifest hash')
        old_targets.append(t)
    advice = []
    for src in manifest['new_sources']:  # absolute paths, as pinned in the manifest
        rows = list(records.iter_ticks(Path(src['path']) / 'recording'))
        feats = np.stack([male_model.features(r) for r in rows])
        targs = np.stack([np.asarray(r['nav_advice_action']) for r in rows])
        if len(rows) != src['ticks'] or fts(feats, targs) != src['feature_target_sha256']:
            raise SystemExit(f'advice source {src["run_id"]} differs from its manifest hash')
        sensors = np.stack([np.asarray(r['sensors'], np.float64) for r in rows])
        advice.append({'run_id': src['run_id'], 'feature_target_sha256': src['feature_target_sha256'], 'targets': targs,
                       'before_count': np.array([r['nav_teacher_before'][0] for r in rows]),
                       'contact': sensors[:, 0] > 0.5, 'bearing': np.arctan2(sensors[:, 3], sensors[:, 2])})
    s2 = root / 'male-v4-s2/eval'
    if _sha(s2 / 'report.json') != V4_S2_REPORT_SHA256:
        raise SystemExit('v4 S2 report differs from its pin')
    cases = json.loads((s2 / 'report.json').read_text())['cases']
    collapsed = {}
    for seed in SEEDS:
        acts, bears = [], []
        for scene in DEV_SCENES:
            name = f'dev-{scene}-seed-{seed}-augmented'
            runs = [p for p in (s2 / name).iterdir() if (p / 'recording').is_dir()]
            rows = list(records.iter_ticks(runs[0] / 'recording')) if len(runs) == 1 else []
            if len(runs) != 1 or runs[0].name != Path(cases[name]['run']).name or len(rows) != cases[name]['ticks']:
                raise SystemExit(f'{name}: recording differs from the pinned S2 report')
            for item in cases[name]['files']:  # every recorded file the pinned report names
                if _sha(runs[0] / item['path']) != item['sha256']:
                    raise SystemExit(f'{name}: {item["path"]} differs from the pinned S2 report')
            acts += [np.asarray(r['action'], np.float64) for r in rows]
            bears += [math.atan2(float(r['sensors'][3]), float(r['sensors'][2])) for r in rows]
        collapsed[str(seed)] = collapse_summary(acts, bears)
    return np.concatenate(old_targets), advice, collapsed, calibrate_g1(root, hist, manifest)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--evidence-root', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args(argv)
    head = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=Path(__file__).resolve().parents[1],
                          capture_output=True, text=True).stdout.strip()
    old_targets, advice, collapsed, calibration = load(args.evidence_root)
    metrics = label_metrics(old_targets, advice)
    report = {'schema': 'm7-navigation-v5-a0-v3', 'script_sha256': _sha(__file__), 'git_head': head,
              'g1_source_sha256': _sha(Path(__file__).resolve().parent / 'train_male_navigation_v5.py'),
              'metrics': metrics, 'v4_s2_augmented_collapse': collapsed, 'g1_calibration_on_v4_checkpoints': calibration,
              'decision': units_gate(metrics, calibration),
              'causal_claims': [], 'qualification_claims': [],
              'r1_fragments': [{'run_id': x['run_id'], 'feature_target_sha256': x['feature_target_sha256'],
                                'rows': int(len(x['targets'])), 'fragments': r1_fragments(x['targets'])} for x in advice]}
    data = (json.dumps(report, indent=1, sort_keys=True, allow_nan=False) + '\n').encode()
    with open(args.output, 'xb') as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
    print(json.dumps({'status': 'completed', 'outcome': report['decision']['outcome'],
                      'report_sha256': hashlib.sha256(data).hexdigest()}))


if __name__ == '__main__':
    main()
