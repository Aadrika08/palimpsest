"""Navigation v6 stage D0: where does the collapsed heading lose its input? Eval-only, no training, no simulator.

Pre-specified before any run. Over the 21 retained checkpoints (v4 S1: 6; v5-S1: 15), each evaluated in eval
mode on recorded-dev 1008-1011 (1,228 teacher rows), D0 measures, per model:

* ``raw_heading_saturated``: fraction of rows with |pre-tanh heading| > atanh(0.99) (output saturation);
* ``encoder_constant_units``: fraction of encoder units (Linear->tanh) whose output std over rows < 1e-3;
* ``readout_input_std``: mean std over rows of the two output-node states feeding the readout head;
* ``dead_relu_l1`` / ``dead_relu_l2``: fraction of readout ReLU units (128 / 64) that are zero on every row.

Collapsed set C: models whose recorded G1 heading circular-std ratio is < 0.1 (v5-S1 report; v5-A0 calibration
for v4). Healthy set H: the old-corpus models. Mechanism flags (medians over C vs H), all reported:

* ``output_saturation``: median raw_heading_saturated(C) >= 0.9;
* ``encoder_constant``: median encoder_constant_units(C) >= 0.5 and >= 2 x median(H) + 0.05;
* ``readout_dead``: median dead_relu_l2(C) >= 0.9 or median dead_relu_l1(C) >= 0.9, while both medians(H) < 0.5;
* ``readout_input_constant``: median readout_input_std(C) <= 0.1 x median(H).

Outcome: ``flagged`` with the flag list, or ``none-flagged`` (v6 stops; no guessed fix). The mapping from flags to
candidate v6 fixes is fixed in the v6 protocol, not here. No causal claim beyond these measurements.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path
import sys
import types

import numpy as np

REPO = Path(__file__).resolve().parents[1]
DATA_MANIFEST_SHA256 = '4a1be0920f01a3d36df4f9a48b7906fefbd4efd128e1ffaa1ff2759a010e2fa3'
V5_S1_REPORT_SHA256 = 'ba3bd9ed1b1b4453609313f9dbe6bfa9bb79ef45c1186e39e00a54f7e0a84deb'
V5_A0_REPORT_SHA256 = '56af6aaa56f6e5a51de03c3647f3a805ce0bdb4cfc0c4e3778b9f4c8e4441438'
RAW_SAT = math.atanh(0.99)
COLLAPSED_RATIO = 0.1


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def model_metrics(enc, raw_heading, readout_in, relu1, relu2):
    """Pure per-model metrics from stacked eval-mode activations (rows first)."""
    enc, raw_heading, readout_in = (np.asarray(x, np.float64) for x in (enc, raw_heading, readout_in))
    relu1, relu2 = np.asarray(relu1, np.float64), np.asarray(relu2, np.float64)
    return {'raw_heading_saturated': float(np.mean(np.abs(raw_heading) > RAW_SAT)),
            'raw_heading_abs_median': float(np.median(np.abs(raw_heading))),
            'encoder_constant_units': float(np.mean(enc.std(axis=0) < 1e-3)),
            'encoder_saturated_units': float(np.mean(np.all(np.abs(enc) > 0.99, axis=0))),
            'readout_input_std': float(readout_in.std(axis=0).mean()),
            'dead_relu_l1': float(np.mean(np.all(relu1 <= 0, axis=0))),
            'dead_relu_l2': float(np.mean(np.all(relu2 <= 0, axis=0)))}


def flags(collapsed, healthy):
    """Pure: mechanism flags from per-model metric dicts of the collapsed and healthy sets."""
    if not collapsed or not healthy:
        return {'outcome': 'none-flagged', 'flags': [], 'reason': 'empty collapsed or healthy set'}
    med = lambda rows, key: float(np.median([r[key] for r in rows]))
    f = {'output_saturation': med(collapsed, 'raw_heading_saturated') >= 0.9,
         'encoder_constant': (med(collapsed, 'encoder_constant_units') >= 0.5 and
                              med(collapsed, 'encoder_constant_units') >= 2 * med(healthy, 'encoder_constant_units') + 0.05),
         'readout_dead': ((med(collapsed, 'dead_relu_l2') >= 0.9 or med(collapsed, 'dead_relu_l1') >= 0.9) and
                          med(healthy, 'dead_relu_l2') < 0.5 and med(healthy, 'dead_relu_l1') < 0.5),
         'readout_input_constant': med(collapsed, 'readout_input_std') <= 0.1 * med(healthy, 'readout_input_std')}
    flagged = [k for k, v in f.items() if v]
    return {'outcome': 'flagged' if flagged else 'none-flagged', 'flags': flagged, 'tests': f,
            'medians': {name: {key: med(rows, key) for key in rows[0]} for name, rows in (('collapsed', collapsed), ('healthy', healthy))}}


def run_model(model, dev, torch):
    """Eval-mode pass over recorded-dev with hooks on the readout head; returns stacked activations."""
    head = model.cell.readout_head
    captured = {'in': [], 'r1': [], 'r2': []}
    hooks = [head[0].register_forward_pre_hook(lambda m, a: captured['in'].append(a[0].detach().reshape(-1, a[0].shape[-1]))),
             head[1].register_forward_hook(lambda m, a, o: captured['r1'].append(o.detach().reshape(-1, o.shape[-1]))),
             head[3].register_forward_hook(lambda m, a, o: captured['r2'].append(o.detach().reshape(-1, o.shape[-1])))]
    enc, raw = [], []
    model.eval()
    model.cell.invalidate_caches()
    try:
        with torch.no_grad():
            for episode in dev:
                hidden = model.reset()
                for start in range(0, len(episode['features']), 32):
                    inputs = torch.from_numpy(episode['features'][start:start + 32]).unsqueeze(1)
                    marks = {k: len(v) for k, v in captured.items()}
                    hidden, _, diag = model(inputs, hidden, diagnostics=True)
                    # The cell calls the readout twice per window (last step, then the whole sequence);
                    # keep only the sequence call, which comes last.
                    for k in captured:
                        calls = captured[k][marks[k]:]
                        if len(calls) != 2 or len(calls[-1]) != inputs.shape[0]:
                            raise SystemExit('unexpected readout call pattern')
                        del captured[k][marks[k]:-1]
                    enc.append(diag['encoded_input'].reshape(-1, diag['encoded_input'].shape[-1]).numpy())
                    raw.append(diag['raw_output'].reshape(-1, 2).numpy())
    finally:
        for h in hooks:
            h.remove()
    raw = np.concatenate(raw)
    cat = lambda xs: np.concatenate([x.numpy() for x in xs])
    rows = len(raw)
    act = {k: cat(v) for k, v in captured.items()}
    if any(len(v) != rows for v in act.values()):
        raise SystemExit('readout hooks did not see one activation per row')
    return model_metrics(np.concatenate(enc), raw[:, 1], act['in'], act['r1'], act['r2'])


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--evidence-root', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args(argv)
    import torch
    sys.path[:0] = [str(REPO / 'scripts'), str(REPO / 'src')]
    import train_male_navigation_v4 as v4
    from palimpsest import male_model, male_navigation_research_v4 as v4bind
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    root = Path(args.evidence_root)
    if _sha(root / 'male-v4-data/S0f/data/data-manifest.json') != DATA_MANIFEST_SHA256:
        raise SystemExit('data manifest differs from its pin')
    if _sha(root / 'male-v5-s1/train/report.json') != V5_S1_REPORT_SHA256 or _sha(root / 'male-v5-a0/report.json') != V5_A0_REPORT_SHA256:
        raise SystemExit('v5 report differs from its pin')
    manifest = json.loads((root / 'male-v4-data/S0f/data/data-manifest.json').read_text())
    hist = np.load(root / 'male-v4-data/S0f/data/historical-arrays.npz')
    dev = []
    for i, src in enumerate(manifest['arms']['old']['dev'], start=len(manifest['arms']['old']['train'])):
        f, t = hist[f'source{i:03d}_features'], hist[f'source{i:03d}_targets']
        if hashlib.sha256(f.tobytes() + t.tobytes()).hexdigest() != src['feature_target_sha256']:
            raise SystemExit(f'dev source {i} differs from its manifest hash')
        dev.append({'features': np.ascontiguousarray(f), 'targets': np.ascontiguousarray(t)})
    args_ns = types.SimpleNamespace(graph=REPO / 'data/assets/flynn/male-reduced-v1/source-graph.json',
                                    graph_manifest=REPO / 'data/manifests/malecns-reduced-neighborhood-v1.json',
                                    cell_source=REPO / 'upstream/fly-gym/models/connectome_rnn_model.py')
    graph, _ = v4.Hooks(args_ns).admit_model_inputs(v4.protocol())
    s1 = json.loads((root / 'male-v5-s1/train/report.json').read_text())
    a0 = json.loads((root / 'male-v5-a0/report.json').read_text())
    entries = []  # (label, path, sha, seed, arm, heading_ratio)
    for m in s1['models']:
        entries.append((f"v5:{m['seed']}:{m['arm']}", root / 'male-v5-s1/train' / m['checkpoint']['path'], m['checkpoint']['sha256'],
                        m['seed'], m['arm'], m['gate_G1']['heading_circular_std_ratio']))
    for key, digest in v4bind.CHECKPOINT_SHA256.items():
        seed, arm = key
        g = a0['g1_calibration_on_v4_checkpoints']['models'][f'{seed}:{arm}']
        entries.append((f'v4:{seed}:{arm}', root / f'male-v4-data/S1/train/seed-{seed}-{arm}.pt', digest, seed, arm,
                        g['heading_circular_std_ratio']))
    results = {}
    for label, path, digest, seed, arm, ratio in entries:
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise SystemExit(f'{label}: checkpoint differs from its pin')
        model = male_model.make_model(graph, args_ns.cell_source, seed)
        model.load_state_dict(torch.load(io.BytesIO(raw), map_location='cpu', weights_only=True)['state_dict'])
        results[label] = {**run_model(model, dev, torch), 'heading_ratio': ratio, 'arm': arm, 'seed': seed}
    collapsed = [r for r in results.values() if r['heading_ratio'] is None or r['heading_ratio'] < COLLAPSED_RATIO]
    healthy = [r for r in results.values() if r['arm'] == 'old-corpus']
    strip = lambda r: {k: v for k, v in r.items() if k not in ('heading_ratio', 'arm', 'seed')}
    report = {'schema': 'm7-navigation-v6-d0-v1', 'script_sha256': _sha(__file__), 'models': results,
              'collapsed_set': sorted(k for k, r in results.items() if r in collapsed),
              'healthy_set': sorted(k for k, r in results.items() if r in healthy),
              'decision': flags([strip(r) for r in collapsed], [strip(r) for r in healthy]),
              'causal_claims': [], 'qualification_claims': []}
    data = (json.dumps(report, indent=1, sort_keys=True, allow_nan=False) + '\n').encode()
    with open(args.output, 'xb') as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
    print(json.dumps({'status': 'completed', 'outcome': report['decision']['outcome'], 'flags': report['decision'].get('flags'),
                      'report_sha256': hashlib.sha256(data).hexdigest()}))


if __name__ == '__main__':
    main()
