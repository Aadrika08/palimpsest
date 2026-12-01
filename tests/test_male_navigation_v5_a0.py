import importlib.util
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


def _collapsed(mean):
    return {str(s): {'mean': list(mean), 'std': [0.01, 0.01], 'ticks': 100} for s in a0.SEEDS}


def test_bimodal_labels_mode_averaging_outcome():
    plan = [[0.7, s] for s in np.linspace(-0.5, 0.5, 80)]
    rec = [[-0.35, 0.1]] * 20
    old = np.asarray(plan[::2] + [[-0.35, -0.1]] * 2, np.float32)
    m = a0.label_metrics(old, [_advice(plan + rec, counts=[0] * 80 + [1] * 20)])
    assert abs(m['advice_recovery_fraction'] - 0.2) < 1e-9
    assert m['advice_between_mode_forward_share'] > 0.99  # forward varies only between modes
    d = a0.decide(m, _collapsed(m['label_mean']['augmented']))
    assert d['outcome'] == 'a-mode-averaging-apply-R1'


def test_collapse_not_explained_gives_neither():
    plan = [[0.7, s] for s in np.linspace(-0.5, 0.5, 80)]
    m = a0.label_metrics(np.asarray(plan[::2], np.float32), [_advice(plan + [[-0.35, 0.1]] * 20)])
    d = a0.decide(m, _collapsed([m['label_mean']['augmented'][0], -0.27]))
    assert d['outcome'] == 'c-neither-stop-v5'


def test_low_recovery_fraction_gives_neither():
    plan = [[0.7, s] for s in np.linspace(-0.5, 0.5, 99)]
    m = a0.label_metrics(np.asarray(plan[::2], np.float32), [_advice(plan + [[-0.35, 0.1]])])
    assert a0.decide(m, _collapsed(m['label_mean']['augmented']))['outcome'] == 'c-neither-stop-v5'


def test_unit_mismatch_gives_b():
    plan_deg = [[0.7, s] for s in np.linspace(-30, 30, 80)]  # advice turn in degrees
    old = np.asarray([[0.7, s] for s in np.linspace(-0.5, 0.5, 40)], np.float32)
    m = a0.label_metrics(old, [_advice(plan_deg + [[-0.35, 0.1]] * 20)])
    assert a0.decide(m, _collapsed(m['label_mean']['augmented']))['outcome'] == 'b-target-space-mismatch'


def test_unclassified_forward_value_is_unit_mismatch():
    old = np.asarray([[0.5, 0.0]] * 10, np.float32)  # neither planner nor recovery forward
    m = a0.label_metrics(old, [_advice([[0.7, 0.1]] * 10 + [[-0.35, 0.1]] * 5)])
    assert a0.decide(m, _collapsed(m['label_mean']['augmented']))['outcome'] == 'b-target-space-mismatch'


def test_rising_edge_window():
    contact = [0, 1, 1, 0, 0, 0]
    assert a0.rising_edge_within(contact, 2).tolist() == [False, True, True, False, False, False]
    assert a0.rising_edge_within(contact, 4).tolist() == [False, True, True, True, True, False]


def test_between_share_zero_variance():
    assert a0.between_share(np.ones(5), np.array([True, False, True, False, True])) == 0.0


def test_r1_fragments_split_on_recovery_rows():
    t = np.asarray([[0.7, 0], [0.7, .1], [-0.35, .1], [-0.35, .1], [0.7, 0], [-0.35, -.1], [0.7, .2], [0.7, .3]], np.float32)
    assert a0.r1_fragments(t) == [[0, 2], [4, 5], [6, 8]]
    assert a0.r1_fragments(np.asarray([[-0.35, .1]] * 3, np.float32)) == []
