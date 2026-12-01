import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
import train_male_navigation_v5 as v5  # noqa: E402
from palimpsest import male_matched_budget_v4 as budget  # noqa: E402

MANIFEST = Path('/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v4-data/S0f/data/data-manifest.json')
SHA = '4a1be0920f01a3d36df4f9a48b7906fefbd4efd128e1ffaa1ff2759a010e2fa3'
needs_manifest = pytest.mark.skipif(not MANIFEST.is_file(), reason='retained v4 manifest not present')


def _a0(manifest, keep=lambda rows: [[0, rows // 2], [rows // 2 + 3, rows]], outcome=v5.A0_OUTCOME):
    return json.dumps({'decision': {'outcome': outcome}, 'r1_fragments': [
        {'run_id': s['run_id'], 'feature_target_sha256': s['feature_target_sha256'], 'rows': s['ticks'],
         'fragments': keep(s['ticks'])} for s in manifest['arms']['augmented']['train'][10:]]}).encode()


@needs_manifest
def test_old_arm_schedules_equal_v4_and_augmented_uses_fragments():
    raw = MANIFEST.read_bytes()
    manifest = json.loads(raw)
    d5 = v5.derive(raw, SHA, _a0(manifest))
    d4 = budget.derive(raw, SHA)
    for seed in budget.SEEDS:
        assert d5['schedules'][seed, 'old-corpus'].sha256 == d4['schedules'][seed, 'old-corpus'].sha256
    advice = manifest['counts']['augmented_train_rows'] - manifest['counts']['old_train_rows']
    assert d5['document']['advice_rows_total'] == advice
    assert d5['document']['advice_rows_kept'] == advice - 3 * 12
    assert len(d5['rosters']['augmented']) == 10 + 24
    assert d5['document']['optimizer_updates'] == 1440
    assert v5.derive(raw, SHA, _a0(manifest))['sha256'] == d5['sha256']  # replay-identical


@needs_manifest
def test_refuses_wrong_outcome_overlap_and_order():
    raw = MANIFEST.read_bytes()
    manifest = json.loads(raw)
    with pytest.raises(v5.Refusal):
        v5.derive(raw, SHA, _a0(manifest, outcome='c-neither-stop-v5'))
    with pytest.raises(v5.Refusal):
        v5.derive(raw, SHA, _a0(manifest, keep=lambda rows: [[0, 5], [3, 8]]))
    bad = json.loads(_a0(manifest)); bad['r1_fragments'].reverse()
    with pytest.raises(v5.Refusal):
        v5.derive(raw, SHA, json.dumps(bad).encode())


def test_build_data_slices_and_refuses_recovery_rows():
    run = 'a' * 32
    fts = 'b' * 64
    targets = np.asarray([[0.7, 0.1], [0.7, 0.2], [-0.35, 0.1], [0.7, 0.3]], np.float32)
    feats = np.arange(16, dtype=np.float32).reshape(4, 4)
    parent = budget.SourceIdentity(run, 0, fts, 4)
    old = {'train': [{'run_id': 'o'}], 'dev': ['d'], 'held_out': []}
    v4_data = {'old-corpus': old, 'augmented': {'train': [{'run_id': 'o'}, {'run_id': run, 'features': feats, 'targets': targets}]}}
    good = {'pairs': ((parent, budget.SourceIdentity(run, 0, fts, 2)), (parent, budget.SourceIdentity(run, 3, fts, 1)))}
    data = v5.build_data(v4_data, good, np)
    frags = data['augmented']['train'][1:]
    assert [f['episode'] for f in frags] == [0, 3] and frags[1]['targets'].tolist() == [[pytest.approx(0.7), pytest.approx(0.3)]]
    bad = {'pairs': ((parent, budget.SourceIdentity(run, 1, fts, 2)),)}
    with pytest.raises(v5.Refusal):
        v5.build_data(v4_data, bad, np)


def test_gate_g1():
    rng = np.random.default_rng(0)
    tgt = np.stack([rng.choice([0.7, -0.35], 500), rng.uniform(-1, 1, 500)], 1)
    good = tgt + rng.normal(0, 0.05, tgt.shape)
    assert v5.gate_g1(good, tgt, np)['passed']
    collapsed = np.tile([0.5, 0.0], (500, 1)) + rng.normal(0, 0.01, (500, 2))
    res = v5.gate_g1(collapsed, tgt, np)
    assert not res['passed'] and res['velocity_std_ratio'] < 0.1
    anti = np.stack([tgt[:, 0], -tgt[:, 1]], 1)
    assert not v5.gate_g1(anti, tgt, np)['passed']  # negative heading correlation fails


def test_circular_std_matches_linear_for_small_spread():
    x = np.random.default_rng(1).normal(0, 0.1, 10000)
    assert abs(v5.circular_std(x, np) - x.std()) < 0.005
