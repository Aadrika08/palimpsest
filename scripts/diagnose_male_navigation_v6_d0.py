"""Navigation v6 stage D0: where does the collapsed heading lose its input? Eval-only, no training, no simulator.

Pre-specified before any run. Over the 15 distinct v5-S1 checkpoints (the v4 S1 checkpoints are tensor-equal
to v5's control arms and are not counted twice), each evaluated in eval mode on recorded-dev 1008-1011
(1,228 teacher rows), D0 measures, per model:

* ``raw_heading_saturated``: fraction of rows with |pre-tanh heading| > atanh(0.99) (output saturation);
* ``encoder_constant_units``: fraction of encoder units (Linear->tanh) whose output std over rows < 1e-3;
* ``readout_input_std``: mean std over rows of the two output-node states feeding the readout head;
* ``dead_relu_l1`` / ``dead_relu_l2``: fraction of readout ReLU units (128 / 64) that are zero on every row.

Collapsed set C: models whose recorded G1 heading circular-std ratio is < 0.1 or undefined. Healthy set H: the
old-corpus models. Each collapsed model gets per-model flags against H's medians:

* ``output_saturation``: raw_heading_saturated >= 0.9;
* ``encoder_constant``: encoder_constant_units >= 0.5 and >= 2 x median(H) + 0.05;
* ``readout_dead``: on layer 1 or layer 2, dead fraction >= 0.9 and >= median(H, same layer) + 0.3;
* ``readout_input_constant``: median(H) > 0 and readout_input_std <= 0.1 x median(H).

A mechanism is raised when at least ``MIN_MODELS`` (3) distinct collapsed models carry its flag (different collapsed
models may lose the signal in different places). Outcome: ``flagged`` with the raised list, or ``none-flagged``
(v6 stops; no guessed fix). The flag-to-fix mapping is fixed in the v6 protocol. No causal claim.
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
RAW_SAT = math.atanh(0.99)
COLLAPSED_RATIO = 0.1
MIN_MODELS = 3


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


def model_flags(m, h):
    """Pure: per-model mechanism flags for one collapsed model ``m`` against healthy medians ``h``."""
    return {'output_saturation': m['raw_heading_saturated'] >= 0.9,
            'encoder_constant': m['encoder_constant_units'] >= 0.5 and m['encoder_constant_units'] >= 2 * h['encoder_constant_units'] + 0.05,
            'readout_dead': any(m[k] >= 0.9 and m[k] >= h[k] + 0.3 for k in ('dead_relu_l1', 'dead_relu_l2')),
            'readout_input_constant': h['readout_input_std'] > 0 and m['readout_input_std'] <= 0.1 * h['readout_input_std']}


def flags(collapsed, healthy):
    """Pure: raise a mechanism when >= MIN_MODELS distinct collapsed models carry its per-model flag.
    ``collapsed``: {label: metrics}; ``healthy``: list of metrics."""
    if not collapsed or not healthy:
        return {'outcome': 'none-flagged', 'flags': [], 'reason': 'empty collapsed or healthy set'}
    h = {key: float(np.median([r[key] for r in healthy])) for key in healthy[0]}
    per_model = {label: model_flags(m, h) for label, m in sorted(collapsed.items())}
    counts = {name: sum(f[name] for f in per_model.values()) for name in
              ('output_saturation', 'encoder_constant', 'readout_dead', 'readout_input_constant')}
    raised = [name for name, n in counts.items() if n >= MIN_MODELS]
    return {'outcome': 'flagged' if raised else 'none-flagged', 'flags': raised, 'counts': counts,
            'min_models': MIN_MODELS, 'per_model': per_model, 'healthy_medians': h}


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
    from palimpsest import male_model
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    root = Path(args.evidence_root)
    if _sha(root / 'male-v4-data/S0f/data/data-manifest.json') != DATA_MANIFEST_SHA256:
        raise SystemExit('data manifest differs from its pin')
    if _sha(root / 'male-v5-s1/train/report.json') != V5_S1_REPORT_SHA256:
        raise SystemExit('v5-S1 report differs from its pin')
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
    entries = []  # (label, path, sha, seed, arm, heading_ratio); v4 checkpoints equal v5's controls, so v5 only
    for m in s1['models']:
        entries.append((f"v5:{m['seed']}:{m['arm']}", root / 'male-v5-s1/train' / m['checkpoint']['path'], m['checkpoint']['sha256'],
                        m['seed'], m['arm'], m['gate_G1']['heading_circular_std_ratio']))
    results = {}
    for label, path, digest, seed, arm, ratio in entries:
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise SystemExit(f'{label}: checkpoint differs from its pin')
        model = male_model.make_model(graph, args_ns.cell_source, seed)
        model.load_state_dict(torch.load(io.BytesIO(raw), map_location='cpu', weights_only=True)['state_dict'])
        results[label] = {**run_model(model, dev, torch), 'heading_ratio': ratio, 'arm': arm, 'seed': seed}
    strip = lambda r: {k: v for k, v in r.items() if k not in ('heading_ratio', 'arm', 'seed')}
    collapsed = {k: strip(r) for k, r in results.items() if r['heading_ratio'] is None or r['heading_ratio'] < COLLAPSED_RATIO}
    healthy = {k: strip(r) for k, r in results.items() if r['arm'] == 'old-corpus'}
    report = {'schema': 'm7-navigation-v6-d0-v2', 'script_sha256': _sha(__file__), 'models': results,
              'collapsed_set': sorted(collapsed), 'healthy_set': sorted(healthy),
              'decision': flags(collapsed, list(healthy.values())),
              'causal_claims': [], 'qualification_claims': []}
    data = (json.dumps(report, indent=1, sort_keys=True, allow_nan=False) + '\n').encode()
    with open(args.output, 'xb') as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
    print(json.dumps({'status': 'completed', 'outcome': report['decision']['outcome'], 'flags': report['decision'].get('flags'),
                      'report_sha256': hashlib.sha256(data).hexdigest()}))


if __name__ == '__main__':
    main()
