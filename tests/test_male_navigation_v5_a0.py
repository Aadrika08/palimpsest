import importlib.util
import json
import math
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location('a0', Path(__file__).resolve().parents[1] / 'scripts/analyze_male_navigation_v5_a0.py')
a0 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a0)


def _advice(targets, counts=None, contact=None):
    n = len(targets)
    return {'targets': np.asarray(targets, np.float32),
            'before_count': np.asarray(counts if counts is not None else [0] * n, float),
            'contact': np.asarray(contact if contact is not None else [False] * n),
            'bearing': np.linspace(-1, 1, n)}


def test_census_and_units_gate_proceed():
    plan = [[0.7, s] for s in np.linspace(-0.5, 0.5, 80)]
    old = np.asarray(plan[::2] + [[-0.35, -0.1]] * 2, np.float32)
    m = a0.label_metrics(old, [_advice(plan + [[-0.35, 0.1]] * 20, counts=[0] * 80 + [1] * 20)])
    assert abs(m['advice_recovery_fraction'] - 0.2) < 1e-9
    assert m['recovery_rows_with_counter_before'] == 1.0
    assert m['planner_turn_vs_goal_bearing_corr_advice'] > 0.99
    assert a0.units_gate(m, {'calibrated': True})['outcome'] == 'proceed-to-S1-screen'
    json.dumps(m, allow_nan=False)


def test_unclassified_or_unbounded_targets_stop():
    old = np.asarray([[0.5, 0.0]] * 10, np.float32)
    m = a0.label_metrics(old, [_advice([[0.7, 0.1]] * 10)])
    assert a0.units_gate(m)['outcome'] == 'b-target-space-mismatch'
    m = a0.label_metrics(np.asarray([[0.7, 0.1]] * 5, np.float32), [_advice([[0.7, 4.0]] * 5)])
    assert a0.units_gate(m)['outcome'] == 'b-target-space-mismatch'


def test_zero_spread_is_not_a_units_failure_and_json_safe():
    m = a0.label_metrics(np.asarray([[0.7, 0.0]] * 5, np.float32), [_advice([[0.7, 0.0]] * 5)])
    assert m['planner_turn_vs_goal_bearing_corr_advice'] is None
    assert a0.units_gate(m, {'calibrated': True})['outcome'] == 'proceed-to-S1-screen'
    json.dumps(m, allow_nan=False)


def test_circular_mean_is_loss_optimum_not_linear_mean():
    angles = np.asarray([3.0, -3.0])
    assert abs(abs(a0.circular_mean(angles)) - math.pi) < 1e-9
    assert abs(float(angles.mean())) < 1e-9


def test_collapse_summary_detects_input_independence():
    bearings = np.linspace(-1, 1, 200)
    constant = np.stack([np.full(200, 0.5), np.full(200, -0.27)], 1)
    assert a0.collapse_summary(constant, bearings)['turn_vs_goal_bearing_corr'] is None
    tracking = np.stack([np.full(200, 0.7), 0.5 * bearings], 1)
    assert a0.collapse_summary(tracking, bearings)['turn_vs_goal_bearing_corr'] > 0.99


def test_rising_edge_window():
    contact = [0, 1, 1, 0, 0, 0]
    assert a0.rising_edge_within(contact, 2).tolist() == [False, True, True, False, False, False]
    assert a0.rising_edge_within(contact, 4).tolist() == [False, True, True, True, True, False]


def test_r1_fragments_split_on_recovery_rows():
    t = np.asarray([[0.7, 0], [0.7, .1], [-0.35, .1], [-0.35, .1], [0.7, 0], [-0.35, -.1], [0.7, .2], [0.7, .3]], np.float32)
    assert a0.r1_fragments(t) == [[0, 2], [4, 5], [6, 8]]
    assert a0.r1_fragments(np.asarray([[-0.35, .1]] * 3, np.float32)) == []


def test_calibration_gate():
    ok = {(s, a): {'passed': a == 'old-corpus'} for s in a0.SEEDS for a in ('old-corpus', 'augmented')}
    assert a0.calibration_verdict(ok)['calibrated']
    bad = dict(ok); bad[11, 'augmented'] = {'passed': True}
    v = a0.calibration_verdict(bad)
    assert not v['calibrated'] and v['old_corpus_passed_every_seed']
    m = a0.label_metrics(np.asarray([[0.7, 0.1]] * 5, np.float32), [_advice([[0.7, 0.2]] * 5)])
    assert a0.units_gate(m, v)['outcome'] == 'g1-uncalibrated-stop'
    assert a0.units_gate(m, None)['outcome'] == 'g1-uncalibrated-stop'


def test_real_model_path_smoke_no_evidence():
    """Real graph + cell + v5.predict/gate_g1 on zero inputs: the A0 calibration plumbing (no checkpoints, no data)."""
    import sys
    import types
    import pytest
    repo = Path(__file__).resolve().parents[1]
    args = types.SimpleNamespace(graph=repo / 'data/assets/flynn/male-reduced-v1/source-graph.json',
                                 graph_manifest=repo / 'data/manifests/malecns-reduced-neighborhood-v1.json',
                                 cell_source=repo / 'upstream/fly-gym/models/connectome_rnn_model.py')
    if not all(Path(p).is_file() for p in vars(args).values()):
        pytest.skip('model assets not present')
    torch = pytest.importorskip('torch')
    sys.path[:0] = [str(repo / 'scripts'), str(repo / 'src')]
    import train_male_navigation_v4 as v4
    import train_male_navigation_v5 as v5
    from palimpsest import male_model
    graph, _ = v4.Hooks(args).admit_model_inputs(v4.protocol())
    model = male_model.make_model(graph, args.cell_source, 10)
    state = {k: v.clone() for k, v in model.state_dict().items()}
    model.load_state_dict(state)
    episode = {'features': np.zeros((40, 388), np.float32), 'targets': np.tile(np.float32([0.7, 0.1]), (40, 1))}
    out = np.concatenate(v5.predict(model, [episode], torch))
    assert out.shape == (40, 2)
    json.dumps(v5.gate_g1(out, episode['targets'], np), allow_nan=False)


def test_reproduction_required_for_calibration():
    rec = {'loss': 0.0183, 'velocity_mae': 0.0183, 'wrapped_heading_mae_radians': 0.1177, 'ticks': 1228}
    assert a0.reproduces(dict(rec), rec)
    assert not a0.reproduces({**rec, 'loss': 0.0190}, rec)
    ok = {(s, a): {'passed': a == 'old-corpus'} for s in a0.SEEDS for a in ('old-corpus', 'augmented')}
    rep = {k: True for k in ok}; rep[12, 'augmented'] = False
    v = a0.calibration_verdict(ok, rep)
    assert not v['calibrated'] and not v['checkpoints_reproduce_v4_recorded_dev']
