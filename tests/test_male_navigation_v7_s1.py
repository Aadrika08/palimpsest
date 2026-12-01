import ast
import json
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
import train_male_navigation_v7 as v7  # noqa: E402
import train_male_navigation_v4 as v4  # noqa: E402
from palimpsest import male_matched_budget_v4 as budget  # noqa: E402

MANIFEST = Path('/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v4-data/S0f/data/data-manifest.json')
A0 = Path('/home/utkarsh/Work/shraddha/palimpsest-authored-test-evidence/male-v5-a0/report.json')
SHA = '4a1be0920f01a3d36df4f9a48b7906fefbd4efd128e1ffaa1ff2759a010e2fa3'


def _body(path, name):
    tree = ast.parse(Path(path).read_text())
    return next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)


def test_capped_runner_differs_from_v4_only_in_the_cap():
    a, b = _body(v4.__file__, 'run_update_units'), _body(v7.__file__, 'run_update_units')
    assert [x.arg for x in b.args.args] == [x.arg for x in a.args.args] + ['gradient_norm_cap']
    dump = lambda f: ast.dump(ast.Module(f.body, []))
    assert dump(b).replace("Name(id='gradient_norm_cap', ctx=Load())", 'Constant(value=1.0)') == dump(a)
    fa, fb = _body(v4.__file__, 'fit_terminal'), _body(v7.__file__, 'fit_terminal')
    patched = ast.dump(ast.Module(fb.body, [])).replace(
        ", Subscript(value=Name(id='settings', ctx=Load()), slice=Constant(value='gradient_norm_cap'), ctx=Load())", '')
    assert patched == ast.dump(ast.Module(fa.body, []))


def test_settings_change_exactly_one_knob():
    study = v4.protocol()
    base = {arm: v7.settings_for(10, arm, study) for arm in v7.ARMS}
    ref = base['augmented-v4']
    for arm, knob in (('r1-lr1e-4', 'learning_rate'), ('r1-clip0.1', 'gradient_norm_cap')):
        diff = {k for k in ref if ref[k] != base[arm][k]} - {'arm'}
        assert diff == {knob}
    assert base['r1-lr1e-4']['learning_rate'] == 1e-4 and base['r1-clip0.1']['gradient_norm_cap'] == 0.1
    assert base['old-corpus']['gradient_norm_cap'] == 1.0 and base['old-corpus']['learning_rate'] == 0.001


@pytest.mark.skipif(not (MANIFEST.is_file() and A0.is_file()), reason='retained evidence not present')
def test_control_schedules_equal_v4_and_candidates_use_r1():
    raw = MANIFEST.read_bytes()
    d7 = v7.derive(raw, SHA, A0.read_bytes())
    d4 = budget.derive(raw, SHA)
    for seed in budget.SEEDS:
        assert d7['schedules'][seed, 'old-corpus'].sha256 == d4['schedules'][seed, 'old-corpus'].sha256
        assert d7['schedules'][seed, 'augmented-v4'].sha256 == d4['schedules'][seed, 'augmented'].sha256
    assert d7['rosters']['r1-lr1e-4'] == d7['rosters']['r1-clip0.1'] and len(d7['rosters']['r1-lr1e-4']) == 37
    assert all(a['optimizer_updates'] == 1440 for a in d7['document']['arms'].values())


def test_select_rules_v7():
    m = lambda arm, ps: [{'arm': arm, 'gate_G1': {'passed': bool(p)}} for p in ps]
    base = m('old-corpus', [1, 1, 1]) + m('augmented-v4', [0, 0, 0])
    assert v7.select(base + m('r1-lr1e-4', [1, 1, 1]) + m('r1-clip0.1', [1, 1, 1]))['selected_arm'] == 'r1-lr1e-4'
    assert v7.select(base + m('r1-lr1e-4', [1, 0, 1]) + m('r1-clip0.1', [1, 1, 1]))['selected_arm'] == 'r1-clip0.1'
    assert v7.select(base + m('r1-lr1e-4', [0, 0, 1]) + m('r1-clip0.1', [1, 1, 0]))['verdict'] == 'no-candidate-passed-G1'


def test_end_to_end_synthetic_v7(tmp_path, monkeypatch):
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
        a0.write_bytes(json.dumps({'schema': 'm7-navigation-v5-a0-v3', 'decision': {'outcome': v7.A0_OUTCOME, 'g1_calibrated': True},
                                   'r1_fragments': [{'run_id': s['run_id'], 'feature_target_sha256': s['feature_target_sha256'],
                                                     'rows': s['ticks'], 'fragments': [[0, s['ticks'] - 1]]}
                                                    for s in manifest['arms']['augmented']['train'][10:]]}).encode())
        derivation = v7.derive(manifest_raw, record['data_manifest']['sha256'], a0.read_bytes())
        go = tmp_path / 'go.json'
        go.write_text(json.dumps({'decision': 'GO', 'lane': 'navigation', 'stage': 'v7-S1', 'protocol_sha256': v7.protocol_sha256(),
                                  'a0_report_sha256': hashlib.sha256(a0.read_bytes()).hexdigest(),
                                  'corpus_pin_sha256': hashlib.sha256(pin.read_bytes()).hexdigest(),
                                  'schedule_derivation_sha256': derivation['sha256'], 'granted_by': 'fixture', 'granted_at': '2026-12-02'}))
        monkeypatch.setattr(v7, 'require_planner', lambda targets, numpy: None)

        class Hooks(t4.TinyHooks):
            def evaluate(self, model, episodes, deadline, training):
                return t4.trainer.Hooks.evaluate(self, model, episodes, deadline, training)

        hooks = Hooks(types.SimpleNamespace(output=tmp_path / 's1'))
        hooks.test.root = tmp_path
        out = tmp_path / 's1'
        with contextlib.redirect_stdout(io.StringIO()):
            code = v7.main(['--go', str(go), '--corpus-pin', str(pin), '--a0-report', str(a0), '--output', str(out)], hooks=hooks)
        assert code == 0
        report = json.loads((out / 'report.json').read_text())
        assert [(m['seed'], m['arm']) for m in report['models']] == list(v7.planned_models()) and len(report['models']) == 12
        assert report['id'] == 'male-navigation-v7-s1-report-v1' and 'verdict' in report['screen']
        assert len(list(out.glob('seed-*.pt'))) == 12 and not (out / 'failure.json').exists()
    finally:
        torch.use_deterministic_algorithms(det)
        torch.set_num_threads(threads)
