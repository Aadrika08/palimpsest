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
    return json.dumps({'schema': 'm7-navigation-v5-a0-v3', 'decision': {'outcome': outcome, 'g1_calibrated': True}, 'r1_fragments': [
        {'run_id': s['run_id'], 'feature_target_sha256': s['feature_target_sha256'], 'rows': s['ticks'],
         'fragments': keep(s['ticks'])} for s in manifest['arms']['augmented']['train'][10:]]}).encode()


@needs_manifest
def test_screen_arms_old_and_control_equal_v4_schedules():
    raw = MANIFEST.read_bytes()
    manifest = json.loads(raw)
    d5 = v5.derive(raw, SHA, _a0(manifest))
    d4 = budget.derive(raw, SHA)
    for seed in budget.SEEDS:
        assert d5['schedules'][seed, 'old-corpus'].sha256 == d4['schedules'][seed, 'old-corpus'].sha256
        assert d5['schedules'][seed, 'augmented-v4'].sha256 == d4['schedules'][seed, 'augmented'].sha256
        assert d5['schedules'][seed, 'augmented-4x'].presentations == 4 * budget.DEFAULT_PRESENTATIONS
    advice = manifest['counts']['augmented_train_rows'] - manifest['counts']['old_train_rows']
    assert d5['document']['advice_rows_total'] == advice
    assert d5['document']['advice_rows_kept'] == advice - 3 * 12
    assert len(d5['rosters']['augmented-r1']) == 10 + 24 and d5['rosters']['augmented-r1-4x'] == d5['rosters']['augmented-r1']
    assert d5['document']['arms']['augmented-r1-4x']['optimizer_updates'] == 4 * 1440
    assert v5.derive(raw, SHA, _a0(manifest))['sha256'] == d5['sha256']  # replay-identical


def _m(arm, passed):
    return [{'arm': arm, 'gate_G1': {'passed': p}} for p in passed]


def test_select_rules():
    base = _m('old-corpus', [1, 1, 1]) + _m('augmented-v4', [0, 0, 0])
    assert v5.select(base + _m('augmented-r1', [1, 1, 1]) + _m('augmented-4x', [1, 1, 1]) + _m('augmented-r1-4x', [0, 0, 0]))['selected_arm'] == 'augmented-r1'
    assert v5.select(base + _m('augmented-r1', [1, 0, 1]) + _m('augmented-4x', [1, 1, 1]) + _m('augmented-r1-4x', [1, 1, 1]))['selected_arm'] == 'augmented-4x'
    none = v5.select(base + _m('augmented-r1', [0, 1, 1]) + _m('augmented-4x', [0, 0, 0]) + _m('augmented-r1-4x', [1, 1, 0]))
    assert none['verdict'] == 'no-candidate-passed-G1' and none['selected_arm'] is None
    rest = _m('augmented-r1', [1, 1, 1]) + _m('augmented-4x', [1, 1, 1]) + _m('augmented-r1-4x', [1, 1, 1])
    void = v5.select(_m('old-corpus', [1, 1, 1]) + _m('augmented-v4', [0, 1, 0]) + rest)
    assert void['verdict'] == 'void-control-passed-G1' and void['selected_arm'] is None
    void = v5.select(_m('old-corpus', [1, 0, 1]) + _m('augmented-v4', [0, 0, 0]) + rest)
    assert void['verdict'] == 'void-old-corpus-failed-G1' and void['selected_arm'] is None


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
    frags = data['augmented-r1']['train'][1:]
    assert [f['episode'] for f in frags] == [0, 3] and frags[1]['targets'].tolist() == [[pytest.approx(0.7), pytest.approx(0.3)]]
    assert data['augmented-4x'] is v4_data['augmented'] and data['augmented-r1-4x'] is data['augmented-r1']
    bad = {'pairs': ((parent, budget.SourceIdentity(run, 1, fts, 2)),)}
    with pytest.raises(v5.Refusal):
        v5.build_data(v4_data, bad, np)


def test_gate_g1_heading_only_constant_velocity_targets():
    rng = np.random.default_rng(0)
    tgt = np.stack([np.full(500, 0.7, np.float32), rng.uniform(-1, 1, 500)], 1)  # real dev: forward always 0.7
    good = np.stack([np.full(500, 0.69), tgt[:, 1] + rng.normal(0, 0.05, 500)], 1)
    res = v5.gate_g1(good, tgt, np)
    assert res['passed'] and res['correlation_velocity'] is None and res['velocity_target_std'] == 0.0
    collapsed = np.tile([0.5, -0.27], (500, 1)) + rng.normal(0, 0.001, (500, 2))
    res = v5.gate_g1(collapsed, tgt, np)
    assert not res['passed'] and res['heading_circular_std_ratio'] < 0.1
    exact_constant = np.tile([0.5, -0.27], (500, 1))
    res = v5.gate_g1(exact_constant, tgt, np)
    assert not res['passed'] and res['correlation_heading'] is None
    anti = np.stack([tgt[:, 0], -tgt[:, 1]], 1)
    assert not v5.gate_g1(anti, tgt, np)['passed']  # negative heading correlation fails
    json.dumps(res, allow_nan=False)


def test_circular_std_matches_linear_for_small_spread():
    x = np.random.default_rng(1).normal(0, 0.1, 10000)
    assert abs(v5.circular_std(x, np) - x.std()) < 0.005


def test_end_to_end_synthetic_screen(tmp_path, monkeypatch):
    """Whole v5-S1 path on v4's synthetic corpus and tiny model: 15 models, publication, screen verdict."""
    import contextlib
    import io
    import torch
    import test_male_navigation_v4 as t4
    det, threads = torch.are_deterministic_algorithms_enabled(), torch.get_num_threads()
    try:
        pin, record, _ = t4.write_corpus(tmp_path)
        manifest_raw = Path(record['data_manifest']['path']).read_bytes()
        manifest = json.loads(manifest_raw)
        a0 = tmp_path / 'a0.json'
        a0.write_bytes(_a0(manifest, keep=lambda rows: [[0, rows - 1]]))
        derivation = v5.derive(manifest_raw, record['data_manifest']['sha256'], a0.read_bytes())
        go = tmp_path / 'go.json'
        go.write_text(json.dumps({'decision': 'GO', 'lane': 'navigation', 'stage': 'v5-S1',
                                  'protocol_sha256': v5.protocol_sha256(), 'a0_report_sha256': hashlib.sha256(a0.read_bytes()).hexdigest(),
                                  'corpus_pin_sha256': hashlib.sha256(pin.read_bytes()).hexdigest(),
                                  'schedule_derivation_sha256': derivation['sha256'],
                                  'granted_by': 'fixture', 'granted_at': '2026-12-02'}))
        monkeypatch.setattr(v5, 'require_planner', lambda targets, numpy: None)  # synthetic targets are not teacher labels

        class Hooks(t4.TinyHooks):
            def evaluate(self, model, episodes, deadline, training):
                return t4.trainer.Hooks.evaluate(self, model, episodes, deadline, training)

        hooks = Hooks(types_ns(output=tmp_path / 's1'))
        hooks.test.root = tmp_path
        out = tmp_path / 's1'
        with contextlib.redirect_stdout(io.StringIO()):
            code = v5.main(['--go', str(go), '--corpus-pin', str(pin), '--a0-report', str(a0), '--output', str(out)], hooks=hooks)
        assert code == 0
        report = json.loads((out / 'report.json').read_text())
        assert [(m['seed'], m['arm']) for m in report['models']] == list(v5.planned_models())
        assert all(m['status'] == 'completed' for m in report['models'])
        updates = {m['arm']: m['optimizer_updates'] for m in report['models']}
        assert updates['augmented-4x'] == 4 * 1440 and updates['old-corpus'] == 1440
        assert report['screen']['verdict'] in ('selected', 'no-candidate-passed-G1', 'void-control-passed-G1', 'void-old-corpus-failed-G1')
        assert (out / 'publication.json').exists() and json.loads((out / 'publication.json').read_text())['report_sha256'] == hashlib.sha256((out / 'report.json').read_bytes()).hexdigest()
        assert not (out / 'failure.json').exists() and (out / 'publication.json').exists()
        assert len(list(out.glob('seed-*.pt'))) == 15
    finally:
        torch.use_deterministic_algorithms(det)
        torch.set_num_threads(threads)


def types_ns(**kw):
    import types
    return types.SimpleNamespace(**kw)


def test_circular_std_never_raises_on_constant_float32():
    for value in np.linspace(-3.1, 3.1, 2000, dtype=np.float32):
        angles = np.full(1228, value, np.float32)
        assert v5.circular_std(angles, np) >= 0.0
