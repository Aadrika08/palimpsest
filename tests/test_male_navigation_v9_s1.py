import json
import math
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
import train_male_navigation_v9 as v9  # noqa: E402
import train_male_navigation_v4 as v4  # noqa: E402
from palimpsest import male_matched_budget_v4 as budget  # noqa: E402

MANIFEST = Path('/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v4-data/S0f/data/data-manifest.json')
A0 = Path('/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-a0/report.json')
SHA = '4a1be0920f01a3d36df4f9a48b7906fefbd4efd128e1ffaa1ff2759a010e2fa3'


def test_clip_only_touches_advice_heading():
    old = [{'run_id': 'o', 'episode': 0, 'features': np.zeros((3, 2), np.float32), 'targets': np.array([[0.7, 3.0]] * 3, np.float32)}]
    adv = [{'run_id': 'a', 'episode': 0, 'features': np.ones((4, 2), np.float32),
            'targets': np.array([[0.7, 3.0], [0.7, -2.0], [-0.35, 0.1], [0.7, 0.2]], np.float32)}]
    arm = {'train': old + adv, 'dev': ['d'], 'held_out': []}
    out = v9.clip_advice_heading(arm, 1, math.pi / 2, np)
    assert out['train'][0] is old[0]                       # old rows untouched
    t = out['train'][1]['targets']
    assert np.allclose(t[:, 1], [math.pi / 2, -math.pi / 2, 0.1, 0.2], atol=1e-6) and np.allclose(t[:, 0], [0.7, 0.7, -0.35, 0.7])
    assert np.array_equal(adv[0]['targets'][:, 1], np.array([3.0, -2.0, 0.1, 0.2], np.float32))  # source arrays not mutated
    assert out['train'][1]['features'] is adv[0]['features'] and out['dev'] == ['d']


def test_settings_identical_across_arms():
    study = v4.protocol()
    s = {arm: v9.settings_for(10, arm, study) for arm in v9.ARMS}
    for arm in v9.ARMS:
        assert (s[arm]['learning_rate'], s[arm]['gradient_norm_cap'], s[arm]['optimizer_updates'], s[arm]['readout_activation']) == (0.001, 1.0, 1440, 'relu')


@pytest.mark.skipif(not (MANIFEST.is_file() and A0.is_file()), reason='retained evidence not present')
def test_clip_arm_schedules_equal_v4_augmented():
    raw = MANIFEST.read_bytes()
    d9, d4 = v9.derive(raw, SHA, A0.read_bytes()), budget.derive(raw, SHA)
    for seed in budget.SEEDS:
        assert d9['schedules'][seed, 'old-corpus'].sha256 == d4['schedules'][seed, 'old-corpus'].sha256
        for arm in ('augmented-v4', 'clip-pi2', 'clip-pi8'):
            assert d9['schedules'][seed, arm].sha256 == d4['schedules'][seed, 'augmented'].sha256


def test_select_order():
    m = lambda arm, ps: [{'arm': arm, 'gate_G1': {'passed': bool(p)}} for p in ps]
    base = m('old-corpus', [1, 1, 1]) + m('augmented-v4', [0, 0, 0])
    assert v9.select(base + m('clip-pi2', [1, 1, 1]) + m('clip-pi8', [1, 1, 1]))['selected_arm'] == 'clip-pi2'
    assert v9.select(base + m('clip-pi2', [1, 0, 1]) + m('clip-pi8', [1, 1, 1]))['selected_arm'] == 'clip-pi8'
    assert v9.select(base + m('clip-pi2', [0, 0, 0]) + m('clip-pi8', [1, 1, 0]))['verdict'] == 'no-candidate-passed-G1'


def test_end_to_end_synthetic_v9(tmp_path, monkeypatch):
    import contextlib
    import hashlib
    import io
    import types
    import torch
    import test_male_navigation_v4 as t4
    det, threads = torch.are_deterministic_algorithms_enabled(), torch.get_num_threads()
    try:
        pin, record, _ = t4.write_corpus(tmp_path)
        manifest_raw = Path(record['data_manifest']['path']).read_bytes()
        manifest = json.loads(manifest_raw)
        a0 = tmp_path / 'a0.json'
        a0.write_bytes(json.dumps({'schema': 'm7-navigation-v5-a0-v3', 'decision': {'outcome': v9.A0_OUTCOME, 'g1_calibrated': True},
                                   'r1_fragments': [{'run_id': s['run_id'], 'feature_target_sha256': s['feature_target_sha256'],
                                                     'rows': s['ticks'], 'fragments': [[0, s['ticks'] - 1]]}
                                                    for s in manifest['arms']['augmented']['train'][10:]]}).encode())
        derivation = v9.derive(manifest_raw, record['data_manifest']['sha256'], a0.read_bytes())
        go = tmp_path / 'go.json'
        go.write_text(json.dumps({'decision': 'GO', 'lane': 'navigation', 'stage': 'v9-S1', 'protocol_sha256': v9.protocol_sha256(),
                                  'a0_report_sha256': hashlib.sha256(a0.read_bytes()).hexdigest(),
                                  'corpus_pin_sha256': hashlib.sha256(pin.read_bytes()).hexdigest(),
                                  'schedule_derivation_sha256': derivation['sha256'], 'granted_by': 'fixture', 'granted_at': '2026-12-02'}))
        monkeypatch.setattr(v9, 'require_planner', lambda targets, numpy: None)

        class Head(torch.nn.Module):
            pass

        class Hooks(t4.TinyHooks):
            def make_model(self, graph, seed):
                model = super().make_model(graph, seed)
                torch.manual_seed(seed)
                head = torch.nn.Sequential(torch.nn.Linear(2, 4), torch.nn.ReLU(), torch.nn.Linear(4, 3), torch.nn.ReLU(), torch.nn.Linear(3, 2))
                model.cell = types.SimpleNamespace(invalidate_caches=lambda: None, readout_head=head)
                model.head = head  # registered so its parameters train and are saved
                base_forward = model.forward

                def forward(inputs, hidden, base=base_forward, head=head):
                    h, actions = base(inputs, hidden)
                    head(actions[-1:])            # last-step call
                    return h, head(actions) * 0 + actions  # sequence call (same shape), outputs unchanged
                model.forward = forward
                return model

            def evaluate(self, model, episodes, deadline, training):
                return t4.trainer.Hooks.evaluate(self, model, episodes, deadline, training)

        hooks = Hooks(types.SimpleNamespace(output=tmp_path / 's1'))
        hooks.test.root = tmp_path
        out = tmp_path / 's1'
        with contextlib.redirect_stdout(io.StringIO()):
            code = v9.main(['--go', str(go), '--corpus-pin', str(pin), '--a0-report', str(a0), '--output', str(out)], hooks=hooks)
        assert code == 0
        report = json.loads((out / 'report.json').read_text())
        assert len(report['models']) == 12 and all('readout_never_positive' in m for m in report['models'])
        formats = {m['arm']: torch.load(out / m['checkpoint']['path'], weights_only=True)['format'] for m in report['models'] if m['seed'] == 10}
        assert set(formats.values()) == {'palimpsest-male-reduced-v1'} and report['id'] == 'male-navigation-v9-s1-report-v1'
    finally:
        torch.use_deterministic_algorithms(det)
        torch.set_num_threads(threads)


