import json
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
import train_male_navigation_v8 as v8  # noqa: E402
import train_male_navigation_v4 as v4  # noqa: E402
from palimpsest import male_matched_budget_v4 as budget  # noqa: E402

MANIFEST = Path('/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v4-data/S0f/data/data-manifest.json')
A0 = Path('/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-a0/report.json')
SHA = '4a1be0920f01a3d36df4f9a48b7906fefbd4efd128e1ffaa1ff2759a010e2fa3'


def test_settings_only_activation_differs():
    study = v4.protocol()
    s = {arm: v8.settings_for(10, arm, study) for arm in v8.ARMS}
    for arm in v8.ARMS:
        assert (s[arm]['learning_rate'], s[arm]['gradient_norm_cap'], s[arm]['optimizer_updates']) == (0.001, 1.0, 1440)
        assert s[arm]['readout_activation'] == ('leaky0.01' if arm.endswith('leaky') else 'relu')


@pytest.mark.skipif(not (MANIFEST.is_file() and A0.is_file()), reason='retained evidence not present')
def test_dose_rosters_and_control_schedules():
    raw = MANIFEST.read_bytes()
    d8 = v8.derive(raw, SHA, A0.read_bytes())
    d4 = budget.derive(raw, SHA)
    for seed in budget.SEEDS:
        assert d8['schedules'][seed, 'old-corpus'].sha256 == d4['schedules'][seed, 'old-corpus'].sha256
        assert d8['schedules'][seed, 'augmented-v4'].sha256 == d4['schedules'][seed, 'augmented'].sha256
        assert d8['schedules'][seed, 'd12-leaky'].sha256 == d4['schedules'][seed, 'augmented'].sha256
        assert d8['schedules'][seed, 'd0-leaky'].sha256 == d4['schedules'][seed, 'old-corpus'].sha256
    assert [len(d8['rosters'][a]) for a in ('old-corpus', 'd3-relu', 'd6-relu', 'augmented-v4')] == [10, 13, 16, 22]
    assert d8['rosters']['d3-relu'] == d8['rosters']['d3-leaky']


def test_apply_activation_and_readout_metric():
    torch = pytest.importorskip('torch')
    import types
    head = torch.nn.Sequential(torch.nn.Linear(2, 4), torch.nn.ReLU(), torch.nn.Linear(4, 3), torch.nn.ReLU(), torch.nn.Linear(3, 2))
    model = types.SimpleNamespace(cell=types.SimpleNamespace(readout_head=head))
    v8.apply_activation(model, 'leaky0.01', torch)
    assert isinstance(head[1], torch.nn.LeakyReLU) and head[1].negative_slope == 0.01 and isinstance(head[3], torch.nn.LeakyReLU)
    with pytest.raises(ValueError):
        v8.apply_activation(model, 'relu', torch)  # already leaky: layout check refuses a second swap
    with pytest.raises(ValueError):
        v8.apply_activation(types.SimpleNamespace(cell=types.SimpleNamespace(readout_head=torch.nn.Sequential(
            torch.nn.Linear(2, 4), torch.nn.ReLU(), torch.nn.Linear(4, 3), torch.nn.ReLU(), torch.nn.Linear(3, 2)))), 'gelu', torch)


def test_existing_policy_loader_refuses_leaky_format():
    import inspect
    from palimpsest import male_policy
    assert "'palimpsest-male-reduced-v1'" in inspect.getsource(male_policy._load_checked_policy)
    assert v8.LEAKY_FORMAT != 'palimpsest-male-reduced-v1'


def test_select_primary_only():
    m = lambda arm, ps: [{'arm': arm, 'gate_G1': {'passed': bool(p)}} for p in ps]
    rest = sum((m(a, [0, 0, 0]) for a in v8.ARMS if a not in ('old-corpus', 'augmented-v4', 'd12-leaky')), [])
    base = m('old-corpus', [1, 1, 1]) + m('augmented-v4', [0, 0, 0]) + rest
    assert v8.select(base + m('d12-leaky', [1, 1, 1]))['selected_arm'] == 'd12-leaky'
    assert v8.select(base + m('d12-leaky', [1, 0, 1]))['verdict'] == 'no-candidate-passed-G1'


def test_end_to_end_synthetic_v8(tmp_path, monkeypatch):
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
        a0.write_bytes(json.dumps({'schema': 'm7-navigation-v5-a0-v3', 'decision': {'outcome': v8.A0_OUTCOME, 'g1_calibrated': True},
                                   'r1_fragments': [{'run_id': s['run_id'], 'feature_target_sha256': s['feature_target_sha256'],
                                                     'rows': s['ticks'], 'fragments': [[0, s['ticks'] - 1]]}
                                                    for s in manifest['arms']['augmented']['train'][10:]]}).encode())
        derivation = v8.derive(manifest_raw, record['data_manifest']['sha256'], a0.read_bytes())
        go = tmp_path / 'go.json'
        go.write_text(json.dumps({'decision': 'GO', 'lane': 'navigation', 'stage': 'v8-S1', 'protocol_sha256': v8.protocol_sha256(),
                                  'a0_report_sha256': hashlib.sha256(a0.read_bytes()).hexdigest(),
                                  'corpus_pin_sha256': hashlib.sha256(pin.read_bytes()).hexdigest(),
                                  'schedule_derivation_sha256': derivation['sha256'], 'granted_by': 'fixture', 'granted_at': '2026-12-02'}))
        monkeypatch.setattr(v8, 'require_planner', lambda targets, numpy: None)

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
            code = v8.main(['--go', str(go), '--corpus-pin', str(pin), '--a0-report', str(a0), '--output', str(out)], hooks=hooks)
        assert code == 0
        report = json.loads((out / 'report.json').read_text())
        assert len(report['models']) == 24 and all('readout_never_positive' in m for m in report['models'])
        leaky = [m for m in report['models'] if m['arm'].endswith('leaky')]
        formats = {m['arm']: torch.load(out / m['checkpoint']['path'], weights_only=True)['format'] for m in report['models'] if m['seed'] == 10}
        assert formats['d12-leaky'] == v8.LEAKY_FORMAT and formats['old-corpus'] == 'palimpsest-male-reduced-v1'
        assert all(m['readout_activation'] == 'leaky0.01' for m in leaky)
    finally:
        torch.use_deterministic_algorithms(det)
        torch.set_num_threads(threads)


def test_real_architecture_activation_and_metric_smoke():
    import types
    args = types.SimpleNamespace(graph=ROOT / 'data/assets/flynn/male-reduced-v1/source-graph.json',
                                 graph_manifest=ROOT / 'data/manifests/malecns-reduced-neighborhood-v1.json',
                                 cell_source=ROOT / 'upstream/fly-gym/models/connectome_rnn_model.py')
    if not all(Path(p).is_file() for p in vars(args).values()):
        pytest.skip('model assets not present')
    torch = pytest.importorskip('torch')
    from palimpsest import male_model
    graph, _ = v4.Hooks(args).admit_model_inputs(v4.protocol())
    rng = np.random.default_rng(0)
    dev = [{'features': rng.random((45, 388), dtype=np.float32), 'targets': np.zeros((45, 2), np.float32)}]
    for act in ('relu', 'leaky0.01'):
        model = v8.apply_activation(male_model.make_model(graph, args.cell_source, 10), act, torch)
        m = v8.readout_negative_fractions(model, dev, torch)
        assert 0.0 <= m['layer1_never_positive'] <= 1.0 and 0.0 <= m['layer2_never_positive'] <= 1.0
        assert np.concatenate(v8.predict(model, dev, torch)).shape == (45, 2)
