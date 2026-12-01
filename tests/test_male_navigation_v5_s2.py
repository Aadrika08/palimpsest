import hashlib
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
import evaluate_male_navigation_v5 as ev  # noqa: E402
from palimpsest import male_navigation_research_v5 as nav5  # noqa: E402


def test_cases_and_protocol():
    assert [c['scene_seed'] for c in ev.CASES][::6] == [3180, 3181, 3182, 3183]
    assert len(ev.CASES) == 24 and len(ev.HELD_OUT_CASES) == 48
    assert not {c['scene_seed'] for c in ev.ALL_CASES} & set(ev.V4_SCENES)
    used = ev.check_protocol(ev.load_protocol(), ev.trainer.protocol())
    assert not used & (set(ev.DEVELOPMENT_SCENES) | set(ev.HELD_OUT_SCENES))


def test_held_out_needs_admission_object():
    with pytest.raises(ev.Refusal):
        ev.held_out(lambda case: None, {}, object())


def _write(path, value):
    path.write_text(json.dumps(value)); return path


def test_admit_held_out_refusals(tmp_path):
    dev = _write(tmp_path / 'dev.json', {'id': ev.REPORT_ID, 'route': 'development', 'status': 'completed',
                                         'protocol_sha256': ev.PROTOCOL_SHA256,
                                         'admission': {'status': 'passed-gate', 'held_out_status': 'eligible-pending-separate-owner-go'}})
    dev_sha = hashlib.sha256(dev.read_bytes()).hexdigest()
    dev_go = _write(tmp_path / 'go-s2.json', {'stage': 'v5-S2'})
    ledger = tmp_path / 'ledger.jsonl'
    ledger.write_text(json.dumps({'lane': 'navigation', 'stage': 'x', 'event': 'charged', 'cpu_seconds': 2000.0}) + '\n')
    good = {'decision': 'GO', 'lane': 'navigation', 'stage': 'v5-S3', 'protocol_sha256': ev.PROTOCOL_SHA256,
            'development_report_sha256': dev_sha, 'granted_by': 'x', 'granted_at': 'y'}
    admission = ev.admit_held_out(dev, _write(tmp_path / 'go-s3.json', good), ledger, dev_go)
    assert [c['scene_seed'] for c in admission.cases][::6] == list(range(3190, 3198))
    with pytest.raises(ev.Refusal):  # S2-stage GO cannot open held-out
        ev.admit_held_out(dev, _write(tmp_path / 'bad1.json', {**good, 'stage': 'v5-S2'}), ledger, dev_go)
    with pytest.raises(ev.Refusal):  # lane ceiling
        ledger.write_text(json.dumps({'lane': 'navigation', 'stage': 'x', 'event': 'charged', 'cpu_seconds': 6000.0}) + '\n')
        ev.admit_held_out(dev, _write(tmp_path / 'go-s3b.json', good), ledger, dev_go)
    failed = _write(tmp_path / 'dev-failed.json', {**json.loads(dev.read_text()), 'admission': {'status': 'failed-gate'}})
    with pytest.raises(ev.Refusal):
        ev.admit_held_out(failed, _write(tmp_path / 'go-s3c.json', good), ledger, dev_go)


def test_reduce_gates_on_augmented_only():
    rows = {}
    for c in ev.CASES:
        rows[c['id']] = {'status': 'completed-recording'}
    goal = {c['id']: (c['arm'] == 'augmented' and c['scene_seed'] != 3183) for c in ev.CASES}
    import unittest.mock as m
    with m.patch.object(ev, '_admit_row', side_effect=lambda row, case: goal[case['id']]), \
            m.patch.object(ev, 'scientific_initials', return_value={}), m.patch.object(ev, 'disjointness', return_value=True):
        value = ev.reduce_development(rows, {})
    assert value['status'] == 'passed-gate' and value['goals_by_seed_arm']['10:augmented'] == 3
    assert value['held_out_status'] == 'eligible-pending-separate-owner-go'


def _report(selected='augmented-r1', verdict='selected'):
    models = [{'seed': s, 'arm': a, 'status': 'completed', 'optimizer_updates': nav5.UPDATES[a],
               'selected_optimizer_update': nav5.UPDATES[a], 'real_row_presentations': 32 * nav5.UPDATES[a],
               'selection': 'terminal-only-before-recorded-development'} for s in nav5.PAIR_SEEDS for a in nav5.SCREEN_ARMS]
    return {'id': nav5.REPORT_ID, 'status': 'completed-navigation-v5-training', 'training_completed': True,
            'protocol_sha256': nav5.BASE_PROTOCOL_SHA256, 'corpus_pin_sha256': nav5.CORPUS_PIN_SHA256,
            'held_out_status': 'locked_unopened', 'qualification_claims': [], 'models': models,
            'screen': {'verdict': verdict, 'selected_arm': selected}}


def test_binding_completed_and_arm_mapping(monkeypatch):
    monkeypatch.setattr(nav5, 'SELECTED_ARM', 'augmented-r1')
    assert nav5._completed(_report())
    assert nav5.file_arm('augmented') == 'augmented-r1' and nav5.file_arm('old-corpus') == 'old-corpus'
    assert not nav5._completed(_report(selected='augmented-4x'))
    assert not nav5._completed(_report(verdict='no-candidate-passed-G1'))
    monkeypatch.setattr(nav5, 'SELECTED_ARM', 'augmented-v4')  # control can never be the gated arm
    assert not nav5._completed(_report(selected='augmented-v4'))


def test_binding_refuses_while_pending():
    if nav5.REPORT_SHA256 != 'PENDING':
        pytest.skip('constants filled')
    with pytest.raises((ValueError, OSError, KeyError)):
        nav5._admit_s1()
