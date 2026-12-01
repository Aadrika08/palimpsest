import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
import train_male_navigation_v10 as v10  # noqa: E402
import train_male_navigation_v4 as v4  # noqa: E402
from palimpsest import male_matched_budget_v4 as budget  # noqa: E402

MANIFEST = Path('/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v4-data/S0f/data/data-manifest.json')
A0 = Path('/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-a0/report.json')
SHA = '4a1be0920f01a3d36df4f9a48b7906fefbd4efd128e1ffaa1ff2759a010e2fa3'


def test_arm_roster():
    assert len(v10.ARMS) == 32 and len(set(v10.ARMS)) == 32
    aug = [a for a in v10.ARMS if v10.DOSE[a] == 12]
    assert len(aug) == 9 + 10
    assert {v10.SEEDMAP[a] for a in aug} >= {(i, j) for i in (10, 11, 12) for j in (10, 11, 12)}
    assert sorted(v10.SEEDMAP[a][0] for a in v10.ARMS if v10.DOSE[a] == 0) == list(range(10, 23))


def test_settings_carry_init_and_schedule_seed():
    study = v4.protocol()
    s = v10.settings_for(0, 'aug-i11-s12', study)
    assert (s['training_seed'], s['init_seed'], s['schedule_seed']) == (11, 11, 12)
    assert (s['learning_rate'], s['gradient_norm_cap'], s['optimizer_updates'], s['readout_activation']) == (0.001, 1.0, 1440, 'relu')


@pytest.mark.skipif(not (MANIFEST.is_file() and A0.is_file()), reason='retained evidence not present')
def test_diagonal_replays_v4_and_offdiagonal_uses_schedule_seed():
    raw = MANIFEST.read_bytes()
    d, d4 = v10.derive(raw, SHA, A0.read_bytes()), budget.derive(raw, SHA)
    sch = lambda arm: d['schedules'][0, arm].sha256
    assert sch('old-corpus') == d4['schedules'][10, 'old-corpus'].sha256
    assert sch('augmented-v4') == d4['schedules'][10, 'augmented'].sha256
    for k in (11, 12):
        assert sch(f'aug-i{k}-s{k}') == d4['schedules'][k, 'augmented'].sha256
        assert sch(f'old-i{k}-s{k}') == d4['schedules'][k, 'old-corpus'].sha256
    assert sch('aug-i11-s10') == d4['schedules'][10, 'augmented'].sha256   # schedule follows sched seed
    assert sch('aug-i10-s11') == d4['schedules'][11, 'augmented'].sha256


def test_end_to_end_synthetic_v10(tmp_path, monkeypatch):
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
        a0.write_bytes(json.dumps({'schema': 'm7-navigation-v5-a0-v3', 'decision': {'outcome': v10.A0_OUTCOME, 'g1_calibrated': True},
                                   'r1_fragments': [{'run_id': s['run_id'], 'feature_target_sha256': s['feature_target_sha256'],
                                                     'rows': s['ticks'], 'fragments': [[0, s['ticks'] - 1]]}
                                                    for s in manifest['arms']['augmented']['train'][10:]]}).encode())
        derivation = v10.derive(manifest_raw, record['data_manifest']['sha256'], a0.read_bytes())
        go = tmp_path / 'go.json'
        go.write_text(json.dumps({'decision': 'GO', 'lane': 'navigation', 'stage': 'v10-S1', 'protocol_sha256': v10.protocol_sha256(),
                                  'a0_report_sha256': hashlib.sha256(a0.read_bytes()).hexdigest(),
                                  'corpus_pin_sha256': hashlib.sha256(pin.read_bytes()).hexdigest(),
                                  'schedule_derivation_sha256': derivation['sha256'], 'granted_by': 'fixture', 'granted_at': '2026-12-02'}))
        monkeypatch.setattr(v10, 'require_planner', lambda targets, numpy: None)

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
            code = v10.main(['--go', str(go), '--corpus-pin', str(pin), '--a0-report', str(a0), '--output', str(out)], hooks=hooks)
        assert code == 0
        report = json.loads((out / 'report.json').read_text())
        assert len(report['models']) == 32 and all('readout_never_positive' in m for m in report['models'])
        formats = {m['arm']: torch.load(out / m['checkpoint']['path'], weights_only=True)['format'] for m in report['models']}
        assert set(formats.values()) == {'palimpsest-male-reduced-v1'} and report['id'] == 'male-navigation-v10-s1-report-v1' and all('init_seed' in m for m in report['models'])
    finally:
        torch.use_deterministic_algorithms(det)
        torch.set_num_threads(threads)


