import importlib.util
import json
from pathlib import Path
import sys
import types

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('d0', ROOT / 'scripts/diagnose_male_navigation_v6_d0.py')
d0 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d0)


def _m(**kw):
    base = {'raw_heading_saturated': 0.0, 'raw_heading_abs_median': 0.1, 'encoder_constant_units': 0.0,
            'encoder_saturated_units': 0.0, 'readout_input_std': 0.5, 'dead_relu_l1': 0.1, 'dead_relu_l2': 0.1}
    return {**base, **kw}


def _c(n, **kw):
    return {f'm{i}': _m(**kw) for i in range(n)}


def test_flags_each_mechanism_and_none():
    healthy = [_m()] * 3
    assert d0.flags(_c(3, dead_relu_l2=1.0), healthy)['flags'] == ['readout_dead']
    assert d0.flags(_c(3, raw_heading_saturated=0.95), healthy)['flags'] == ['output_saturation']
    assert d0.flags(_c(3, encoder_constant_units=0.8), healthy)['flags'] == ['encoder_constant']
    assert d0.flags(_c(3, readout_input_std=0.01), healthy)['flags'] == ['readout_input_constant']
    assert d0.flags(_c(3), healthy)['outcome'] == 'none-flagged'
    assert d0.flags({}, healthy)['outcome'] == 'none-flagged'
    json.dumps(d0.flags(_c(3, dead_relu_l2=1.0), healthy), allow_nan=False)


def test_flags_need_min_models_and_margin_over_healthy():
    healthy = [_m(dead_relu_l1=0.55, dead_relu_l2=0.55)] * 3   # untrained readouts sit near 0.5 dead
    assert d0.flags(_c(3, dead_relu_l2=1.0), healthy)['flags'] == ['readout_dead']   # margin 0.45 >= 0.3
    assert d0.flags(_c(3, dead_relu_l2=0.8), healthy)['outcome'] == 'none-flagged'   # below 0.9
    assert d0.flags(_c(3, dead_relu_l2=1.0), [_m(dead_relu_l2=0.8)] * 3)['outcome'] == 'none-flagged'  # margin 0.2
    mixed = {**_c(2, dead_relu_l2=1.0), 'x': _m(raw_heading_saturated=1.0), 'y': _m(), 'z': _m()}
    assert d0.flags(mixed, healthy)['outcome'] == 'none-flagged'   # only 2 models dead
    four = {**{f'd{i}': _m(dead_relu_l2=1.0) for i in range(4)}, **{f's{i}': _m(raw_heading_saturated=1.0) for i in range(7)}}
    assert d0.flags(four, healthy)['flags'] == ['output_saturation', 'readout_dead']
    assert d0.flags(_c(3, readout_input_std=0.0), [_m(readout_input_std=0.0)] * 3)['outcome'] == 'none-flagged'


def test_model_metrics():
    rows = 100
    enc = np.concatenate([np.ones((rows, 2)), np.random.default_rng(0).normal(size=(rows, 2))], 1)
    raw_h = np.full(rows, 5.0)
    r1 = np.zeros((rows, 4)); r1[:, 0] = 1.0
    r2 = np.zeros((rows, 2))
    m = d0.model_metrics(enc, raw_h, np.ones((rows, 2)), r1, r2)
    assert m['raw_heading_saturated'] == 1.0 and m['encoder_constant_units'] == 0.5
    assert m['dead_relu_l1'] == 0.75 and m['dead_relu_l2'] == 1.0 and m['readout_input_std'] == 0.0


def test_run_model_smoke_real_architecture():
    repo = ROOT
    args = types.SimpleNamespace(graph=repo / 'data/assets/flynn/male-reduced-v1/source-graph.json',
                                 graph_manifest=repo / 'data/manifests/malecns-reduced-neighborhood-v1.json',
                                 cell_source=repo / 'upstream/fly-gym/models/connectome_rnn_model.py')
    if not all(Path(p).is_file() for p in vars(args).values()):
        pytest.skip('model assets not present')
    torch = pytest.importorskip('torch')
    sys.path[:0] = [str(repo / 'scripts'), str(repo / 'src')]
    import train_male_navigation_v4 as v4
    from palimpsest import male_model
    graph, _ = v4.Hooks(args).admit_model_inputs(v4.protocol())
    model = male_model.make_model(graph, args.cell_source, 10)
    rng = np.random.default_rng(1)
    dev = [{'features': rng.random((70, 388), dtype=np.float32), 'targets': np.zeros((70, 2), np.float32)},
           {'features': rng.random((33, 388), dtype=np.float32), 'targets': np.zeros((33, 2), np.float32)}]
    m = d0.run_model(model, dev, torch)
    assert set(m) >= {'dead_relu_l1', 'dead_relu_l2', 'readout_input_std', 'encoder_constant_units'}
    json.dumps(m, allow_nan=False)
