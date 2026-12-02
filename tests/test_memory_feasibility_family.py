"""memory-M1 feasibility family: worker, engine, parent and CPU contracts without FLYNN.

No model, MuJoCo or native Engine on real assets runs here. Workers are either a
FakeEngine in-process, a real Engine on the synthetic SmallEnv, or a stub subprocess.
"""
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import textwrap
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from scripts import memory_feasibility_family as m
from scripts import memory_decision_pilot as pilot
from palimpsest import memory, memory_decision as decision, memory_decision_world as world, snapshots

REPO = Path(__file__).resolve().parents[1]


# Fixtures ------------------------------------------------------------------------------

def fake_cgroup(tmp_path, monkeypatch, usage=2_000_000):
    root = tmp_path/'cg'
    work = root/'user.slice/run-test.service/work'
    work.mkdir(parents=True)
    (work/'cgroup.procs').write_text('')
    (work/'cpu.stat').write_text('usage_usec 1\nuser_usec 1\nsystem_usec 0\n')
    monkeypatch.setattr(m, 'CGROUP_ROOT', root)
    def make_leaf(path):
        path.mkdir()
        (path/'cgroup.procs').write_text('')
        (path/'cpu.stat').write_text(f'usage_usec {usage}\nuser_usec {usage*3//4}\nsystem_usec {usage//4}\n'
                                     'nr_periods 0\n')
    monkeypatch.setattr(m, '_make_leaf', make_leaf)
    monkeypatch.setattr(m, '_leaf_pids', lambda path: [])  # Kernel lists only live members.
    monkeypatch.setattr(m, '_remove_leaf', shutil.rmtree)
    return m.OwnerCgroups.discover('0::/user.slice/run-test.service/work\n', root)


def plan_for(tmp_path, protocol_sha256=None):
    phase = tmp_path/'phase'
    phase.mkdir(exist_ok=True)
    return {'protocol_sha256': protocol_sha256 or m.PROTOCOL_SHA256, 'repo': str(REPO), 'assets': str(tmp_path/'assets'), 'history_root': str(REPO/m.HISTORY_DIR),
            'output': str(phase/'family'), 'phase_root': str(phase), 'source_identity': {}}


def job_for(tmp_path, monkeypatch, kind='change', operation='prefix', condition=None, source=None,
            protocol_sha256=None, row=m.ROW):
    cgroups = fake_cgroup(tmp_path, monkeypatch)
    leaf = cgroups.create(0)
    spec = next(s for s in m.family_specs(row) if s['kind'] == kind)
    plan = plan_for(tmp_path, protocol_sha256)
    return m.make_job(spec, plan, operation, condition, source, cgroup_leaf=leaf), leaf


# Protocol, specs, histories, schedule -------------------------------------------------

def test_protocol_is_feasibility_scoped_with_its_own_hash_and_fifteen_ordered_owners():
    assert m.PROTOCOL['scope'] == 'feasibility-family-not-v3-development'
    assert m.PROTOCOL_SHA256 == pilot.sha(m.PROTOCOL)
    assert m.PROTOCOL_SHA256 not in (pilot.PROTOCOL_SHA256, pilot.TRAVEL_PROTOCOL_SHA256,
                                     pilot.SELECTED_PILOT_PROTOCOL_SHA256, pilot.WAYPOINT_PROTOCOL_SHA256)
    assert len(m.OWNER_ORDER) == 15
    assert [o[0] for o in m.OWNER_ORDER[:3]] == ['prefix']*3
    assert [o[2] for o in m.OWNER_ORDER[3:12]] == ['own', 'no-U', 'swapped']*3
    assert [o[2] for o in m.OWNER_ORDER[12:]] == ['sham']*3
    assert m.owner_allocation('prefix') == (180, 190) and m.owner_allocation('condition') == (150, 160)
    with pytest.raises(ValueError):
        m.owner_allocation('full')


def test_history_loader_uses_regenerated_m0_pins_and_refuses_other_bytes(tmp_path):
    histories = m.load_histories(REPO)
    assert histories['own']['path'].endswith('local_cue-history.json')
    assert histories['own']['sha256'].startswith('055b32ef')
    assert histories['swapped']['sha256'].startswith('c7d85452')
    fake = tmp_path/'repo'
    (fake/m.HISTORY_DIR).mkdir(parents=True)
    for role, (relative, _) in m.HISTORY_INPUTS.items():
        shutil.copy(REPO/relative, fake/relative)
    assert m.load_histories(fake)['own']['sha256'] == histories['own']['sha256']
    target = fake/m.HISTORY_INPUTS['swapped'][0]
    target.write_bytes(target.read_bytes()+b'\n')
    with pytest.raises(ValueError, match='hash differs'):
        m.load_histories(fake)
    (fake/m.HISTORY_INPUTS['swapped'][0]).unlink()
    with pytest.raises(OSError):
        m.load_histories(fake)


def test_histories_are_keyed_on_case_regime_not_spec():
    local = world.make_family_case('development', 0, 4, 'change')
    paired = world.make_family_case('development', 0, 1, 'change')
    assert local['regime'] == 'local_cue' and paired['regime'] == 'paired_cue'
    assert m.case_histories(local, REPO)['own']['path'].endswith('local_cue-history.json')
    assert m.case_histories(paired, REPO)['own']['path'].endswith('paired_cue-history.json')
    assert m.case_histories(paired, REPO)['swapped']['path'].endswith('local_cue-history.json')


def test_selector_provenance_binds_m1_protocol_for_no_u_and_history_for_others():
    histories = m.case_histories(world.make_family_case('development', 0, 4, 'change'), REPO)
    assert m.selector_for('no-U', histories)['provenance_sha256'] == m.PROTOCOL_SHA256
    assert m.selector_for('own', histories)['provenance_sha256'] == histories['own']['sha256']
    assert m.selector_for('sham', histories)['provenance_sha256'] == histories['own']['sha256']
    assert m.selector_for('swapped', histories)['provenance_sha256'] == histories['swapped']['sha256']
    assert m.u_for('own', histories) == m.u_for('sham', histories) == histories['own']['u']
    assert m.u_for('swapped', histories) == histories['swapped']['u'] != histories['own']['u']


def test_arm_schedule_is_profile_derived_for_both_family_schedules():
    assert m.arm_schedule(world.make_family_case('development', 0, 4, 'change')) == {'event_offset': 1, 'decision_offset': 2}
    assert m.arm_schedule(world.make_family_case('development', 0, 0, 'change')) == {'event_offset': 2, 'decision_offset': 3}


def test_replay_audit_binds_profile_schedule_not_the_pilot_plus_one_plus_two():
    import test_memory_decision as decision_fixtures
    fixture = decision_fixtures.DecisionTests()
    fixture.setUp()
    fixture.case = world.make_family_case('development', 0, 0, 'change')  # Schedule +2/+3.
    fixture.position = fixture.case['start_pose'][:2]
    state = fixture.acquired()
    boundary = fixture.tick
    job = {'snapshot_path': '/x.snp', 'case': fixture.case, 'condition': 'own', 'repo': str(REPO)}
    snapshot = {'application': {'episode_step': boundary, 'memory': state}}
    armed = decision.arm(state, boundary)
    def data(decision_offset, event_offset):
        return {'events': [{'kind': 'memory_decision_armed', 'schedule': {'boundary_tick': boundary,
            'decision_tick': boundary+decision_offset, 'event_tick': boundary+event_offset}}]}
    m.replay_memory_audit(job, data(3, 2), snapshot, {'goal': False, 'final_memory': armed})
    with pytest.raises(ValueError, match='schedule'):
        m.replay_memory_audit(job, data(2, 1), snapshot, {'goal': False, 'final_memory': armed})


def test_validate_job_refuses_other_rows_held_out_v2_and_other_protocols(tmp_path, monkeypatch):
    job, leaf = job_for(tmp_path, monkeypatch)
    assert m.validate_job(job) == job
    assert job['case']['row'] == m.ROW and job['case']['split'] == 'development' and job['case']['version'] == 3
    other = copy.deepcopy(job)
    other['spec'] = {**job['spec'], 'row': 5}
    other['case'] = world.make_family_case('development', 0, 5, 'change')
    held = copy.deepcopy(job)
    held['spec'] = {**job['spec'], 'split': 'held-out'}
    held['case'] = world.make_family_case('held-out', 0, m.ROW, 'change')
    v2 = copy.deepcopy(job)
    v2['case'] = world.make_case(400, 'local_cue', 'change', profile_sha256=world.TRAVEL_PROFILE_HASHES[0])
    swapped_case = copy.deepcopy(job)
    swapped_case['case'] = world.make_family_case('development', 0, m.ROW, 'null')
    for bad, message in ((other, 'Unfrozen'), (held, 'Unfrozen'), (v2, 'case differs'),
                         (swapped_case, 'case differs')):
        with pytest.raises(ValueError, match=message):
            m.validate_job(bad)
    for field, value in (('protocol_sha256', pilot.SELECTED_PILOT_PROTOCOL_SHA256), ('version', 4),
                         ('operation', 'full'), ('stage', 'pilot-v2'), ('condition', 'own'),
                         ('history_root', str(REPO/'runs/m5-acquisition-batch-20261002')),
                         ('cgroup_leaf', str(leaf.parent/'owner-x')),
                         ('cgroup_leaf', str(tmp_path/'elsewhere/work/owner-00'))):
        bad = {**copy.deepcopy(job), field: value}
        with pytest.raises(ValueError):
            m.validate_job(bad)
    with pytest.raises(ValueError):
        m.validate_job({**job, 'extra': 1})


# CPU helper --------------------------------------------------------------------------

def test_cgroup_discovery_refuses_outside_the_research_stage_work_leaf(tmp_path, monkeypatch):
    cgroups = fake_cgroup(tmp_path, monkeypatch)
    assert cgroups.work.name == 'work'
    for text in ('0::/user.slice/run-test.service/sup\n', '0::/user.slice/kitty.scope\n',
                 '12:cpu:/x\n0::/user.slice/run-test.service/work\n', ''):
        with pytest.raises(m.CgroupUnavailable):
            m.OwnerCgroups.discover(text, m.CGROUP_ROOT)
    (cgroups.work/'cpu.stat').unlink()
    with pytest.raises(m.CgroupUnavailable):
        m.OwnerCgroups.discover('0::/user.slice/run-test.service/work\n', m.CGROUP_ROOT)


def test_cgroup_leaf_join_read_drain_and_remove(tmp_path, monkeypatch):
    cgroups = fake_cgroup(tmp_path, monkeypatch, usage=1_500_000)
    leaf = cgroups.create(7)
    assert leaf.name == 'owner-07' and leaf.parent == cgroups.work
    with pytest.raises(FileExistsError):
        cgroups.create(7)
    assert m.join_cgroup(str(leaf)) == leaf
    assert (leaf/'cgroup.procs').read_text() == str(os.getpid())
    assert m.cgroup_line(leaf, cgroups.root) == '0::/user.slice/run-test.service/work/owner-07'
    result = cgroups.collect(leaf)
    assert result['cpu_seconds'] == 1.5 and result['user_usec'] == 1_125_000 and result['system_usec'] == 375_000
    assert result['drained'] and result['removed'] and not result['killed']
    assert not leaf.exists()
    for bad in (str(tmp_path/'x/work/owner-01'), str(cgroups.work/'owner-1'), str(cgroups.work.parent/'sup/owner-01')):
        with pytest.raises(ValueError):
            m.check_leaf(bad)


def test_cgroup_collect_kills_survivors_and_reports_undrained(tmp_path, monkeypatch):
    cgroups = fake_cgroup(tmp_path, monkeypatch)
    leaf = cgroups.create(1)
    monkeypatch.setattr(m, '_leaf_pids', lambda path: [99999])
    def busy(path):
        raise OSError(16, 'Device or resource busy')
    monkeypatch.setattr(m, '_remove_leaf', busy)
    result = cgroups.collect(leaf, timeout=.1)
    assert result['killed'] and not result['drained'] and not result['removed'] and result['remove_attempts'] == 5
    assert (leaf/'cgroup.kill').read_text() == '1'


def test_tick_timing_reports_step_and_policy_latency_median_p95_sum():
    rows = [{'step_latency': .01*i, 'latency': .02} for i in range(1, 21)]
    timing = m.tick_timing(rows, owner_wall=4.)
    assert timing['step_latency_seconds']['count'] == 20
    assert timing['step_latency_seconds']['median'] == pytest.approx(.105)
    assert timing['step_latency_seconds']['p95'] == pytest.approx(.19)
    assert timing['step_latency_seconds']['sum'] == pytest.approx(2.1)
    assert timing['policy_latency_seconds']['sum'] == pytest.approx(.4)
    assert timing['owner_wall_seconds_per_tick'] == pytest.approx(.2)
    assert m.tick_timing([])['step_latency_seconds']['median'] is None


# Worker with FakeEngine ---------------------------------------------------------------

class FakeEngine:
    instances = []
    def __init__(self, restored=False, truncate_at=None, goal_after=1):
        self.controller, self.phase, self.episode = 'flynn', 'paused', 0
        self.episode_step = 7 if restored else 0
        self.policy = SimpleNamespace(act=lambda obs: None)
        self.env, self.observation, self.teacher = object(), {}, None
        self.writer = SimpleNamespace(manifest={})
        phase = 'await_decision' if restored else 'acquire'
        self.memory = {'version': 3, 'u': {}, 'selector': {}, 'supervisor': {'phase': phase}}
        self.world_task_state, self.last_outcome = {}, None
        self.closed = self.configured = self.armed = False
        self.commands, self.truncate_at, self.goal_after = [], truncate_at, goal_after
        FakeEngine.instances.append(self)
    def _event(self, *a, **kw):
        pass
    def submit(self, command):
        assert command['kind'] == 'step' and 'action' not in command
        self.commands.append(command)
        return {'status': 'queued'}
    def advance(self):
        self.episode_step += 1
        if not self.armed and self.episode_step == 7:
            self.memory['supervisor']['phase'] = 'await_decision'
        if self.armed:
            ticks = self.episode_step-self.boundary
            if self.truncate_at is not None and ticks >= self.truncate_at:
                self.phase, self.last_outcome = 'truncated', {'reason': 'time_limit'}
            elif self.truncate_at is None and ticks >= self.goal_after:
                self.memory['supervisor']['phase'], self.phase = 'goal', 'terminated'
        return {'phase': self.phase}
    def configure_memory_selector(self, config, u=None):
        assert self.memory['supervisor']['phase'] == 'await_decision' and not self.armed
        self.configured = True
        self.memory['u'], self.memory['selector'] = u, config
    def arm_memory_decision(self):
        assert self.configured
        self.armed, self.boundary = True, self.episode_step
    def close(self):
        self.closed = True


def patch_worker(monkeypatch, native, *, truncate_at=None):
    from palimpsest import engine as engine_module, replay
    FakeEngine.instances = []
    def open_engine(*args, **kwargs):
        assert kwargs['controller'] == 'flynn' and kwargs['device'] == 'cpu'
        assert kwargs['scenario'] == 'memory-decision-v2' and kwargs['memory_case']['version'] == 3
        assert kwargs['seed'] == kwargs['memory_case']['seed']
        return FakeEngine(restored='restore_snapshot' in kwargs, truncate_at=truncate_at)
    def capture(engine):
        return {'application': {'memory': copy.deepcopy(engine.memory), 'source_run_id': 'a'*32,
                                'event_prefix': {}, 'receipts': {}}, 'rng': [4]}
    def register(engine, run, budget):
        (run/'snapshots').mkdir()
        (run/'snapshots/initial.snp').write_bytes(b'synthetic snapshot')
        native.update(capture(engine))
    monkeypatch.setattr(m, 'source_identity', lambda *a: {})
    monkeypatch.setattr(m, 'case_histories', lambda case, repo: {'regime': case['regime']})
    monkeypatch.setattr(m, 'selector_for', lambda c, h, p=None: {'condition': c})
    monkeypatch.setattr(m, 'u_for', lambda c, h: {'u': c})
    monkeypatch.setattr(m, 'capture_engine', capture)
    monkeypatch.setattr(engine_module.Engine, 'open', open_engine)
    monkeypatch.setattr(replay, '_register_initial', register)
    monkeypatch.setattr(snapshots, 'read_snapshot', lambda path: copy.deepcopy(native))


def test_worker_acquisition_joins_leaf_first_and_registers_boundary(tmp_path, monkeypatch):
    native = {}
    patch_worker(monkeypatch, native)
    job, leaf = job_for(tmp_path, monkeypatch)
    order = []
    original_join, original_validate = m.join_cgroup, m.validate_job
    monkeypatch.setattr(m, 'join_cgroup', lambda l: (order.append('join'), original_join(l))[1])
    monkeypatch.setattr(m, 'validate_job', lambda raw: (order.append('validate'), original_validate(raw))[1])
    assert m.worker(job) == 0
    assert order == ['join', 'validate']
    assert (leaf/'cgroup.procs').read_text() == str(os.getpid())
    report = pilot.read_json(Path(job['output'])/'worker-report.json')
    assert report['acquired'] and report['status'] == 'recorded' and report['acquisition_ticks'] == 7
    assert 'capped_ticks' not in report and report['continuation_ticks'] == 0
    owner = pilot.read_json(Path(job['output'])/'owner.json')
    assert owner['run_id'] == job['run_id'] and owner['cgroup'] == Path('/proc/self/cgroup').read_text().strip()
    engine = FakeEngine.instances[0]
    assert engine.closed and not engine.configured and len(engine.commands) == 7
    assert engine.writer.manifest['historical_lineage'] == 'regenerated-memory-M0'
    assert engine.writer.manifest['memory_decision_pilot_protocol_sha256'] == m.PROTOCOL_SHA256


def condition_job(tmp_path, monkeypatch, native, condition):
    native.update({'application': {'memory': {'version': 3, 'u': {}, 'selector': {},
        'supervisor': {'phase': 'await_decision'}}, 'source_run_id': 'b'*32, 'event_prefix': {},
        'receipts': {}}, 'rng': [4]})
    stage = tmp_path/'phase/family'
    source = stage/'runs'/('c'*32)/'snapshots/initial.snp'
    source.parent.mkdir(parents=True)
    source.write_bytes(b'acquired')
    record = {'snapshot_path': str(source), 'snapshot_sha256': pilot.file_hash(source),
              'invariant': pilot.condition_digest(native)}
    return job_for(tmp_path, monkeypatch, operation='condition', condition=condition, source=record)


def test_worker_condition_restores_configures_arms_with_profile_event_tick(tmp_path, monkeypatch):
    native = {}
    patch_worker(monkeypatch, native)
    job, _ = condition_job(tmp_path, monkeypatch, native, 'swapped')
    assert m.worker(job) == 0
    report = pilot.read_json(Path(job['output'])/'worker-report.json')
    schedule = m.arm_schedule(job['case'])
    assert report['invariants_preserved'] and report['goal'] and report['continuation_ticks'] == 1
    assert report['event_tick'] == 7+schedule['event_offset'] and report['decision_tick'] == 7+schedule['decision_offset']
    assert report['capped_ticks'] == 1
    engine = FakeEngine.instances[0]
    assert engine.memory['selector'] == {'condition': 'swapped'} and engine.memory['u'] == {'u': 'swapped'}


def test_worker_natural_900_tick_truncation_is_recorded_and_scores_900(tmp_path, monkeypatch):
    native = {}
    patch_worker(monkeypatch, native, truncate_at=900)
    job, _ = condition_job(tmp_path, monkeypatch, native, 'no-U')
    assert m.worker(job) == 0
    report = pilot.read_json(Path(job['output'])/'worker-report.json')
    assert report['status'] == 'recorded' and report['goal'] is False
    assert report['continuation_ticks'] == 900 and report['capped_ticks'] == 900
    assert report['final_phase'] == 'truncated' and report['outcome'] == {'reason': 'time_limit'}
    assert len(FakeEngine.instances[0].commands) == 900


def test_null_kind_without_closure_still_has_scheduled_event_tick(tmp_path, monkeypatch):
    native = {}
    patch_worker(monkeypatch, native)
    native.update({'application': {'memory': {'version': 3, 'u': {}, 'selector': {},
        'supervisor': {'phase': 'await_decision'}}, 'source_run_id': 'b'*32, 'event_prefix': {},
        'receipts': {}}, 'rng': [4]})
    stage = tmp_path/'phase/family'
    source = stage/'runs'/('d'*32)/'snapshots/initial.snp'
    source.parent.mkdir(parents=True)
    source.write_bytes(b'acquired')
    record = {'snapshot_path': str(source), 'snapshot_sha256': pilot.file_hash(source),
              'invariant': pilot.condition_digest(native)}
    job, _ = job_for(tmp_path, monkeypatch, kind='no-event', operation='condition', condition='own', source=record)
    assert m.worker(job) == 0
    assert pilot.read_json(Path(job['output'])/'worker-report.json')['event_tick'] is None


# Real Engine on the synthetic environment ---------------------------------------------

@pytest.mark.parametrize('row', [m.ROW, 1])
def test_real_engine_restores_one_v3_snapshot_under_all_four_selector_configurations(row):
    import test_memory_decision as decision_fixtures
    import test_memory_decision_engine as engine_fixtures
    helpers = engine_fixtures.DecisionEngineTests()
    helpers.setUp()
    try:
        fixture = decision_fixtures.DecisionTests()
        fixture.setUp()
        fixture.case = world.make_family_case('development', 0, row, 'change')
        fixture.position = fixture.case['start_pose'][:2]
        state = fixture.acquired()
        helpers.case = fixture.case
        engine = helpers.engine()
        engine.memory = state
        engine.total_tick = engine.episode_step = fixture.tick
        engine.world_task_state['last_tick'] = fixture.tick-1
        engine.env.data.qpos[:] = [*fixture.position, fixture.yaw]
        source = helpers.snapshot(engine)
        invariant = pilot.condition_digest(source)
        histories = m.case_histories(fixture.case, REPO)
        schedule = m.arm_schedule(fixture.case)
        configured = {}
        for condition in pilot.CONDITIONS:
            with patch.object(snapshots, 'restore', side_effect=lambda saved, env, **kwargs:
                              (env._get_obs(), saved['application'])):
                branch = helpers.engine(restore_snapshot=source)
            assert pilot.condition_digest(helpers.snapshot(branch)) == invariant
            branch.configure_memory_selector(m.selector_for(condition, histories), u=m.u_for(condition, histories))
            assert pilot.condition_digest(helpers.snapshot(branch)) == invariant
            assert decision.invariant_hashes(source) == decision.invariant_hashes(helpers.snapshot(branch))
            branch.arm_memory_decision()
            assert branch.world_task_state['event_tick'] == fixture.tick+schedule['event_offset']
            assert branch.world_task_state['decision_tick'] == fixture.tick+schedule['decision_offset']
            configured[condition] = copy.deepcopy(branch.memory)
        assert configured['own']['u'] == configured['sham']['u'] == histories['own']['u']
        assert configured['swapped']['u'] == histories['swapped']['u'] != configured['own']['u']
        assert configured['no-U']['u'] == memory.artifact(method='empty-v1')
        assert {c: configured[c]['selector']['condition'] for c in configured} == {c: c for c in configured}
    finally:
        helpers.doCleanups()


def test_symbolic_probe_shows_own_differs_from_no_u_and_swapped_on_change_and_null():
    histories = m.load_histories(REPO)
    for spec in m.family_specs():
        case = m.family_case(spec)
        probe = m.symbolic_commitments(case, pilot.mapped_histories(case['regime'], histories))
        routes = {c: probe[c]['route_id'] for c in pilot.CONDITIONS}
        assert routes['own'] == routes['sham']
        if spec['kind'] == 'no-event':
            assert len(set(routes.values())) == 1
        else:
            assert routes['own'] != routes['no-U'] and routes['own'] != routes['swapped']
        if spec['kind'] == 'change':
            assert not probe['own']['commits_to_closure_subject'] and probe['no-U']['commits_to_closure_subject']


# Parent end to end with a stub worker subprocess --------------------------------------

STUB = textwrap.dedent('''
    import json, os, sys
    from pathlib import Path
    job = json.loads(sys.argv[1])
    leaf = Path(job['cgroup_leaf'])
    with open(leaf/'cgroup.procs', 'w') as stream:
        stream.write(str(os.getpid()))
    plan = json.loads(os.environ['STUB_PLAN'])
    label = job['spec']['kind']+'/'+(job['condition'] or 'acquisition')
    behaviour = plan.get(label, {})
    run = Path(job['output'])
    run.mkdir(parents=True)
    root = Path(os.environ['FAKE_CGROUP_ROOT'])
    line = '0::/'+str(leaf.relative_to(root))
    if behaviour.get('wrong_cgroup'):
        line = '0::/elsewhere'
    (run/'owner.json').write_text(json.dumps({'run_id': job['run_id'], 'pid': os.getpid(), 'cgroup': line}))
    report = {'status': 'recorded', 'run_id': job['run_id'], 'condition': job['condition'],
              'operation': job['operation'], 'acquired': True, 'goal': behaviour.get('goal', True),
              'continuation_ticks': behaviour.get('ticks', 0)}
    if job['operation'] == 'prefix':
        if behaviour.get('acquisition_fails'):
            report.update(status='failed', acquired=False, goal=False)
        else:
            (run/'snapshots').mkdir()
            (run/'snapshots/initial.snp').write_bytes(b'snapshot-'+job['spec']['kind'].encode())
    (run/'worker-report.json').write_text(json.dumps(report))
    sys.exit(0 if report['status'] == 'recorded' else 1)
''')


def run_stub_stage(tmp_path, monkeypatch, behaviours=None, *, seconds_per_owner=0., stage_seconds=None,
                   protocol_sha256=None, row=None):
    cgroups = fake_cgroup(tmp_path, monkeypatch)
    stub = tmp_path/'stub_worker.py'
    stub.write_text(STUB)
    monkeypatch.setenv('STUB_PLAN', json.dumps(behaviours or {}))
    monkeypatch.setenv('FAKE_CGROUP_ROOT', str(m.CGROUP_ROOT))
    monkeypatch.setattr(m, 'worker_command', lambda job: [sys.executable, '-I', str(stub), json.dumps(job)])
    monkeypatch.setattr(m, 'source_identity', lambda *a: {'fake': True})
    checked = []
    monkeypatch.setattr(m, 'check_plan_documents', lambda *args: checked.append(args))
    monkeypatch.setattr(m, 'input_ledger', lambda repo: [{'path': 'stub', 'sha256': '0'*64}])
    monkeypatch.setattr(m, 'START_FREE_BYTES', 0)
    if stage_seconds is not None:
        monkeypatch.setattr(m, 'STAGE_INTERNAL_SECONDS', stage_seconds)
    import time
    clock = {'offset': 0.}
    monkeypatch.setattr(m, '_now', lambda: time.monotonic()+clock['offset'])
    real_process = m._run_owner_process
    launched = []
    def process(command, output, outer, environment, storage):
        job = json.loads(command[-1])
        launched.append(m.owner_label(job['operation'], job['spec']['kind'], job['condition']))
        assert environment['PYTHONPATH'] == str(REPO/'src')+os.pathsep+str(REPO)
        result = real_process(command, output, outer, environment, storage)
        clock['offset'] += seconds_per_owner
        return result
    monkeypatch.setattr(m, '_run_owner_process', process)
    def audit_run(job, supervised, deadline=None):
        report = pilot.read_json(Path(job['output'])/'worker-report.json')
        label = job['spec']['kind']+'/'+(job['condition'] or 'acquisition')
        behaviour = (behaviours or {}).get(label, {})
        if behaviour.get('audit_fails'):
            raise ValueError('stub audit failure')
        if supervised['status'] != 'completed':
            raise ValueError('stub owner did not complete')
        if job['operation'] == 'prefix':
            path = Path(job['output'])/'snapshots/initial.snp'
            return {**report, 'raw_audit_pass': True, 'snapshot_path': str(path),
                    'snapshot_sha256': pilot.file_hash(path), 'invariant': 'e'*64, 'acquisition_ticks': 300}
        assert job['snapshot_path'].endswith('initial.snp') and job['expected_invariant'] == 'e'*64
        return {**report, 'raw_audit_pass': True, 'capped_ticks': pilot.capped_score(report),
                'trace_digest': behaviour.get('digest', job['spec']['kind']+('-own' if job['condition'] in ('own', 'sham') else job['condition'])),
                'path_length': 1., 'route_commits': [], 'post_event_samples': [],
                'continuation_wall_seconds': behaviour.get('per_tick', .05)*report['continuation_ticks'],
                'tick_timing': m.tick_timing([{'step_latency': .01, 'latency': .05}]*report['continuation_ticks'])}
    def audit_prefix_failure(job, supervised, deadline=None):
        assert supervised['status'] == 'failed'
        return {'status': 'failed', 'raw_audit_pass': True, 'retained_task_failure': True, 'acquired': False,
                'goal': False, 'continuation_ticks': 0, 'failure_reason': 'acquisition_timeout'}
    monkeypatch.setattr(m, 'audit_run', audit_run)
    monkeypatch.setattr(m, 'audit_prefix_failure', audit_prefix_failure)
    output = tmp_path/'phase/family'
    (tmp_path/'phase').mkdir(exist_ok=True)
    report = m.run_family(REPO, tmp_path/'assets', output, tmp_path/'phase', cgroups=cgroups,
                          protocol_sha256=protocol_sha256 or m.PROTOCOL_SHA256, row=row)
    assert checked and checked[0][1] == (protocol_sha256 or m.PROTOCOL_SHA256)
    assert pilot.read_json(output/'report.json', 16*pilot.MiB) == json.loads(json.dumps(report))
    assert not list(cgroups.work.glob('owner-*'))  # Every leaf drained and removed.
    return report, launched, output


SCORES = {'own': 300, 'no-U': 600, 'swapped': 450, 'sham': 300}


def scored_plan(**overrides):
    plan = {f'{k}/{c}': {'ticks': t} for k in m.KINDS for c, t in SCORES.items()}
    plan['no-event/no-U'] = {'ticks': 300}
    plan['no-event/swapped'] = {'ticks': 300}
    plan.update(overrides)
    return plan


def test_parent_runs_fifteen_owners_in_fixed_order_and_reports_contrasts(tmp_path, monkeypatch):
    report, launched, output = run_stub_stage(tmp_path, monkeypatch, scored_plan())
    expected = [m.owner_label(*item) for item in m.OWNER_ORDER]
    assert launched == expected and [row['label'] for row in report['owners']] == expected
    assert report['status'] == 'complete' and report['unattempted'] == [] and report['infrastructure_stop'] is None
    assert report['label'] == 'feasibility' and report['v3_development_phase'] is False
    assert report['r2_complete'] is False and report['retries'] == 0
    assert report['protocol_sha256'] == m.PROTOCOL_SHA256 and report['family']['row'] == m.ROW
    per = report['per_kind']
    assert per['change']['own_minus_no_u'] == -300 and per['change']['own_minus_swapped'] == -150
    assert per['no-event']['own_minus_no_u'] == 0
    family = report['family_contrasts']
    assert family['own_minus_no_u']['value'] == pytest.approx(-200) and family['own_minus_no_u']['complete']
    assert family['own_minus_swapped']['value'] == pytest.approx(-100)
    assert family['goal_own_minus_no_u']['value'] == 0
    assert all(g['passed'] for g in report['gates']) and report['failed_gates'] == []
    for row in report['owners']:
        assert row['cpu']['cpu_seconds'] == 2.0 and row['cpu']['removed'] and row['wall']['owner_seconds'] > 0
        assert row['wall']['parent_audit_seconds'] >= 0
        assert row['status'] in ('acquired', 'scored') and row['audit']['raw_audit_pass']
    assert report['cpu']['owner_cgroup_seconds'] == pytest.approx(30.)
    assert report['cpu']['owner_rusage_children_seconds'] > 0
    assert report['cpu']['owners_plus_parent_seconds'] > 30. and report['cpu']['work_cpu_seconds'] is None
    sham = next(r for r in report['owners'] if r['label'] == 'change/sham')
    assert sham['capped_ticks'] == 300 and sham['per_tick_wall']['step_latency_seconds']['count'] == 300
    assert len(list((output/'owners').glob('*.json'))) == 15
    assert len(report['owner_worker_report_sha256']) == 15
    with pytest.raises(ValueError, match='absent'):
        m.run_family(REPO, tmp_path/'assets', output, tmp_path/'phase', cgroups=m.OwnerCgroups(tmp_path))


def test_natural_task_failure_scores_900_and_own_sham_mismatch_is_a_failed_gate(tmp_path, monkeypatch):
    plan = scored_plan(**{'change/no-U': {'goal': False, 'ticks': 412}, 'null/sham': {'ticks': 300, 'digest': 'other'}})
    report, launched, _ = run_stub_stage(tmp_path, monkeypatch, plan)
    assert len(launched) == 15 and report['status'] == 'complete'
    no_u = next(r for r in report['owners'] if r['label'] == 'change/no-U')
    assert no_u['capped_ticks'] == 900 and no_u['goal'] is False and no_u['status'] == 'scored'
    assert report['per_kind']['change']['own_minus_no_u'] == -600
    assert report['per_kind']['change']['goal_own_minus_no_u'] == 1
    assert report['per_kind']['null']['own_sham_identical'] is False
    assert report['failed_gates'] == [{'kind': 'null', 'gate': 'own-sham-identical', 'passed': False}]


def test_acquisition_task_failure_cascades_to_its_four_conditions_only(tmp_path, monkeypatch):
    plan = scored_plan(**{'null/acquisition': {'acquisition_fails': True}})
    report, launched, _ = run_stub_stage(tmp_path, monkeypatch, plan)
    assert len(launched) == 11 and not any(label.startswith('null/') and label != 'null/acquisition' for label in launched)
    rows = {row['label']: row for row in report['owners']}
    assert rows['null/acquisition']['status'] == 'acquisition_task_failure'
    for condition in pilot.CONDITIONS:
        assert rows['null/'+condition]['status'] == 'unattempted'
        assert rows['null/'+condition]['unattempted_reason'] == 'acquisition-unavailable'
    assert rows['change/sham']['status'] == 'scored' and rows['no-event/own']['status'] == 'scored'
    assert report['per_kind']['change']['own_minus_no_u'] == -300
    for name in ('own_minus_no_u', 'own_minus_swapped'):
        contrast = report['family_contrasts'][name]
        assert contrast['value'] is None and contrast['incomplete'] and contrast['kinds_present'] == ['change', 'no-event']
    assert report['status'] == 'partial-unattempted' and report['infrastructure_stop'] is None


def test_time_admission_marks_owners_unattempted_and_still_publishes(tmp_path, monkeypatch):
    # 950 s budget, 200 s per owner: admits while remaining >= outer + 30 s (220 s / 190 s).
    report, launched, _ = run_stub_stage(tmp_path, monkeypatch, scored_plan(), seconds_per_owner=200.,
                                         stage_seconds=950)
    assert launched == [m.owner_label(*item) for item in m.OWNER_ORDER[:4]]
    rows = report['owners']
    assert [r['status'] for r in rows[:4]] == ['acquired']*3+['scored']
    assert all(r['status'] == 'unattempted' and r['unattempted_reason'] == 'time-admission' for r in rows[4:])
    assert report['status'] == 'partial-unattempted'
    assert report['family_contrasts']['own_minus_no_u']['value'] is None
    assert report['per_kind']['change']['own_sham_identical'] is None


def test_missing_sham_does_not_null_primary_contrasts(tmp_path, monkeypatch):
    # The shams run last; a budget that excludes only them leaves both primary contrasts complete.
    report, launched, _ = run_stub_stage(tmp_path, monkeypatch, scored_plan(), seconds_per_owner=100.,
                                         stage_seconds=1300)
    assert [r['status'] for r in report['owners'][12:]] == ['unattempted']*3
    assert report['family_contrasts']['own_minus_no_u']['complete']
    assert report['family_contrasts']['own_minus_swapped']['value'] == pytest.approx(-100)
    assert all(g['passed'] is None for g in report['gates'])


@pytest.mark.parametrize('failure', [{'audit_fails': True}, {'wrong_cgroup': True}])
def test_infrastructure_or_audit_failure_stops_all_remaining_owners(tmp_path, monkeypatch, failure):
    plan = scored_plan(**{'change/no-U': {'ticks': 600, **failure}})
    report, launched, _ = run_stub_stage(tmp_path, monkeypatch, plan)
    assert launched == [m.owner_label(*item) for item in m.OWNER_ORDER[:5]]
    rows = report['owners']
    assert rows[4]['status'] == 'infrastructure_failure' and rows[4]['audit']['error']
    assert all(r['unattempted_reason'].startswith('stopped-after-infrastructure-failure') for r in rows[5:])
    assert report['status'] == 'infrastructure-stop' and report['infrastructure_stop'] == 'change/no-U'
    assert report['family_contrasts']['own_minus_no_u']['value'] is None


def test_stage_refuses_without_research_stage_cgroup_and_creates_nothing(tmp_path, monkeypatch):
    def refuse(*args, **kwargs):
        raise m.CgroupUnavailable('no work leaf')
    monkeypatch.setattr(m.OwnerCgroups, 'discover', classmethod(lambda cls, *a, **k: refuse()))
    code = m.main(['--stage', 'family', '--repo', str(REPO), '--assets', str(tmp_path/'assets'),
                   '--output', str(tmp_path/'phase/family'), '--phase-root', str(tmp_path/'phase')])
    assert code == 2 and not (tmp_path/'phase').exists()


def test_publish_is_atomic_and_never_overwrites(tmp_path):
    m.publish_json(tmp_path/'report.json', {'a': 1})
    with pytest.raises(FileExistsError):
        m.publish_json(tmp_path/'report.json', {'a': 2})
    assert json.loads((tmp_path/'report.json').read_text()) == {'a': 1}
    assert [p.name for p in tmp_path.iterdir()] == ['report.json']


# Committed documents and the manifest environment -------------------------------------

def test_committed_protocol_and_row_screen_bind_this_code():
    m.check_plan_documents(REPO)
    m.check_plan_documents(REPO, m.SMOKE_PROTOCOL_SHA256, 12)
    smoke = json.loads((REPO/m.SMOKE_PLAN).read_text())
    assert smoke['code_protocol_sha256'] == m.SMOKE_PROTOCOL_SHA256 and smoke['base_protocol_sha256'] == m.PROTOCOL_SHA256
    assert smoke['timing_rule']['condition_wall_per_tick_max_seconds'] == m.SMOKE_TIMING_RULE['condition_wall_per_tick_max_seconds']
    assert smoke['timing_rule']['acquisition_wall_max_seconds'] == m.SMOKE_TIMING_RULE['acquisition_wall_max_seconds']
    assert smoke['budget']['runtime_max_sec'] == 475 and smoke['budget']['worst_case_cpu'] == 480
    assert smoke['timing_rule']['condition_projected_max_seconds'] == m.SMOKE_TIMING_RULE['condition_projected_max_seconds']
    plan = json.loads((REPO/m.PROTOCOL_PLAN).read_text())
    assert plan['code_protocol_sha256'] == m.PROTOCOL_SHA256
    assert set(plan['governance']) == {'smoke_precedence', 'caps_in_code_protocol', 'post_infrastructure_stop_rule'}
    assert plan['labels'] == {'label': 'feasibility', 'v3_development_phase': False, 'r2_complete': False, 'retries': 0}
    screen = json.loads((REPO/m.ROW_SCREEN).read_text())
    assert len(screen['rows']) == 48 and screen['native_work'] is False and m.ROW in screen['passing_rows']


def test_script_imports_and_refuses_under_the_manifest_environment(tmp_path):
    scratch = tmp_path/'cwd'
    scratch.mkdir()
    env = {'PATH': os.environ.get('PATH', ''), 'PYTHONDONTWRITEBYTECODE': '1', 'CUDA_VISIBLE_DEVICES': '',
           'MUJOCO_GL': 'egl', 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'MKL_NUM_THREADS': '1',
           'NUMEXPR_NUM_THREADS': '1', 'PYTHONPATH': f'{REPO}/src:{REPO}/scripts'}
    script = str(REPO/'scripts/memory_feasibility_family.py')
    probe = subprocess.run([sys.executable, '-B', '-c', textwrap.dedent(f'''
        import importlib.util, sys
        sys.argv = [{script!r}]
        spec = importlib.util.spec_from_file_location('m1', {script!r})
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        module.common_helpers(); module.load_histories(module.REPO); module.check_plan_documents(module.REPO)
        print(module.PROTOCOL_SHA256)
    ''')], cwd=scratch, env=env, capture_output=True, text=True, timeout=120)
    assert probe.returncode == 0, probe.stderr
    assert probe.stdout.strip() == m.PROTOCOL_SHA256
    refused = subprocess.run([sys.executable, '-B', script, '--stage', 'family', '--repo', str(REPO),
        '--assets', str(tmp_path/'assets'), '--output', str(tmp_path/'phase/family'),
        '--phase-root', str(tmp_path/'phase')], cwd=scratch, env=env, capture_output=True, text=True, timeout=120)
    assert refused.returncode == 2 and 'refused' in refused.stderr
    assert not (tmp_path/'phase').exists()


def test_refused_job_removes_its_empty_leaf_and_stops(tmp_path, monkeypatch):
    def broken(*args, **kwargs):
        raise ValueError('refused job')
    monkeypatch.setattr(m, 'validate_job', broken)
    report, launched, _ = run_stub_stage(tmp_path, monkeypatch, scored_plan())
    assert launched == [] and report['owners'][0]['status'] == 'infrastructure_failure'
    assert report['status'] == 'infrastructure-stop'
    assert all(r['status'] == 'unattempted' for r in report['owners'][1:])


def test_cgroup_remove_retries_a_transient_busy_leaf(tmp_path, monkeypatch):
    cgroups = fake_cgroup(tmp_path, monkeypatch)
    leaf = cgroups.create(2)
    calls = []
    def flaky(path):
        calls.append(path)
        if len(calls) < 3:
            raise OSError(16, 'Device or resource busy')
        shutil.rmtree(path)
    monkeypatch.setattr(m, '_remove_leaf', flaky)
    result = cgroups.collect(leaf)
    assert result['removed'] and result['remove_attempts'] == 3 and not leaf.exists()


def test_native_manifest_contract_uses_family_profile_and_m0_lineage(tmp_path, monkeypatch):
    from palimpsest.profiles import validate_decision
    job, _ = job_for(tmp_path, monkeypatch, operation='prefix')
    manifest = {'run_id': job['run_id'], 'controller': 'flynn', 'requested_device': 'cpu',
        'scenario': validate_decision('memory-decision-v2', 'checker', 'flynn', profile_sha256=world.FAMILY_PROFILE_HASHES[0]),
        'recording_max_bytes': 512*1024**2, 'memory_decision_pilot_job': job, 'memory_case': job['case'],
        'memory_decision_pilot_protocol_sha256': m.PROTOCOL_SHA256, 'historical_lineage': 'regenerated-memory-M0'}
    assert job['case']['profile_sha256'] == world.FAMILY_PROFILE_HASHES[0]
    assert m.native_manifest_matches(job, manifest)
    for field, value in (('scenario', validate_decision('memory-decision-v2', 'checker', 'flynn')),
                         ('historical_lineage', 'frozen-v1-historical-acquisition'),
                         ('memory_decision_pilot_protocol_sha256', pilot.SELECTED_PILOT_PROTOCOL_SHA256),
                         ('recording_max_bytes', 384*1024**2)):
        assert not m.native_manifest_matches(job, {**manifest, field: value})


# Smoke stage ---------------------------------------------------------------------------

def test_smoke_has_its_own_hash_and_leaves_the_m1_protocol_byte_identical():
    assert m.PROTOCOL_SHA256 == 'f6cd8624028196596d04bf5f93953de681490f58aa7d5cdb9ba44be83c34bfe2'
    assert m.SMOKE_PROTOCOL_SHA256 == pilot.sha(m.SMOKE_PROTOCOL) != m.PROTOCOL_SHA256
    assert m.SMOKE_PROTOCOL['base_protocol_sha256'] == m.PROTOCOL_SHA256
    assert m.MODE_HASHES == (m.PROTOCOL_SHA256, m.SMOKE_PROTOCOL_SHA256)
    assert m.SMOKE_ORDER == (('prefix', 'change', None), ('condition', 'change', 'no-U'))
    for operation in ('prefix', 'condition'):
        assert m.owner_allocation(operation, m.SMOKE_PROTOCOL_SHA256) == m.owner_allocation(operation)
    with pytest.raises(ValueError):
        m.owner_allocation('prefix', pilot.SELECTED_PILOT_PROTOCOL_SHA256)
    twelve = world.make_family_case('development', 0, 12, 'change')
    four = world.make_family_case('development', 0, 4, 'change')
    assert twelve['geometry'] == four['geometry'] and twelve['regime'] == 'local_cue'
    assert m.arm_schedule(twelve) == {'event_offset': 1, 'decision_offset': 2}


def test_smoke_refuses_the_m1_row_and_m1_refuses_other_rows(tmp_path, monkeypatch):
    with pytest.raises(ValueError, match='memory-M1 row'):
        m.protocol_specs(m.SMOKE_PROTOCOL_SHA256, 4)
    assert [s['kind'] for s in m.protocol_specs(m.SMOKE_PROTOCOL_SHA256, 12)] == ['change']
    with pytest.raises(ValueError):
        m.protocol_specs(m.PROTOCOL_SHA256, 12)
    with pytest.raises(ValueError):
        m.run_family(REPO, tmp_path/'assets', tmp_path/'phase/family', tmp_path,
                     cgroups=m.OwnerCgroups(tmp_path), protocol_sha256=m.SMOKE_PROTOCOL_SHA256, row=4)
    called = []
    monkeypatch.setattr(m.OwnerCgroups, 'discover', classmethod(lambda cls, *a, **k: called.append(1)))
    code = m.main(['--stage', 'smoke', '--row', '4', '--repo', str(REPO), '--assets', str(tmp_path/'a'),
                   '--output', str(tmp_path/'phase/family'), '--phase-root', str(tmp_path/'phase')])
    assert code == 2 and not called and not (tmp_path/'phase').exists()
    with pytest.raises(SystemExit):
        m.main(['--stage', 'family', '--row', '12', '--repo', str(REPO), '--assets', str(tmp_path/'a'),
                '--output', str(tmp_path/'phase/family'), '--phase-root', str(tmp_path/'phase')])


def test_smoke_jobs_take_the_same_validation_path(tmp_path, monkeypatch):
    job, _ = job_for(tmp_path, monkeypatch, protocol_sha256=m.SMOKE_PROTOCOL_SHA256, row=12)
    assert m.validate_job(job)['stage'] == 'memory-M1-smoke' and job['case']['row'] == 12
    assert job['protocol_sha256'] == m.SMOKE_PROTOCOL_SHA256
    row4 = copy.deepcopy(job)
    row4['spec'] = {**job['spec'], 'row': 4, 'id': 'family-d0-r4-change'}
    row4['case'] = world.make_family_case('development', 0, 4, 'change')
    null = copy.deepcopy(job)
    null['spec'] = {**job['spec'], 'kind': 'null', 'id': 'family-d0-r12-null'}
    null['case'] = world.make_family_case('development', 0, 12, 'null')
    m1_row = {**copy.deepcopy(job), 'protocol_sha256': m.PROTOCOL_SHA256, 'stage': 'memory-M1'}
    for bad in (row4, null, m1_row, {**job, 'stage': 'memory-M1'}):
        with pytest.raises(ValueError, match='Unfrozen|stage'):
            m.validate_job(bad)


def test_smoke_condition_must_be_no_u_and_binds_smoke_provenance(tmp_path, monkeypatch):
    native = {}
    patch_worker(monkeypatch, native)
    calls = []
    monkeypatch.setattr(m, 'selector_for', lambda c, h, p: calls.append(p) or {'condition': c})
    native.update({'application': {'memory': {'version': 3, 'u': {}, 'selector': {},
        'supervisor': {'phase': 'await_decision'}}, 'source_run_id': 'b'*32, 'event_prefix': {},
        'receipts': {}}, 'rng': [4]})
    source = tmp_path/'phase/family/runs'/('c'*32)/'snapshots/initial.snp'
    source.parent.mkdir(parents=True)
    source.write_bytes(b'acquired')
    record = {'snapshot_path': str(source), 'snapshot_sha256': pilot.file_hash(source),
              'invariant': pilot.condition_digest(native)}
    job, _ = job_for(tmp_path, monkeypatch, operation='condition', condition='no-U', source=record,
                     protocol_sha256=m.SMOKE_PROTOCOL_SHA256, row=12)
    with pytest.raises(ValueError, match='owner order'):
        m.validate_job({**job, 'condition': 'own'})
    assert m.worker(job) == 0 and calls == [m.SMOKE_PROTOCOL_SHA256]
    report = pilot.read_json(Path(job['output'])/'worker-report.json')
    assert report['continuation_wall_seconds'] >= 0 and report['capped_ticks'] == 1


def test_smoke_no_u_selector_replay_uses_the_smoke_hash():
    import test_memory_decision as decision_fixtures
    fixture = decision_fixtures.DecisionTests()
    fixture.setUp()
    fixture.case = world.make_family_case('development', 0, 12, 'change')
    fixture.position = fixture.case['start_pose'][:2]
    state = fixture.acquired()
    histories = m.case_histories(fixture.case, REPO)
    smoke = m.selector_for('no-U', histories, m.SMOKE_PROTOCOL_SHA256)
    assert smoke['provenance_sha256'] == m.SMOKE_PROTOCOL_SHA256
    u = m.u_for('no-U', histories)
    job = {'snapshot_path': '/x.snp', 'case': fixture.case, 'condition': 'no-U', 'repo': str(REPO),
           'protocol_sha256': m.SMOKE_PROTOCOL_SHA256}
    snapshot = {'application': {'episode_step': fixture.tick, 'memory': state}}
    final = decision.configure_selector(state, smoke, u)
    event = {'kind': 'memory_selector_configured', 'selector': smoke, 'u': u}
    m.replay_memory_audit(job, {'events': [event]}, snapshot, {'goal': False, 'final_memory': final})
    with pytest.raises(ValueError, match='selector'):
        m.replay_memory_audit({**job, 'protocol_sha256': m.PROTOCOL_SHA256}, {'events': [event]}, snapshot,
                              {'goal': False, 'final_memory': final})


def test_smoke_parent_runs_two_owners_end_to_end_and_evaluates_the_timing_rule(tmp_path, monkeypatch):
    plan = {'change/no-U': {'ticks': 700, 'per_tick': .05}}
    report, launched, output = run_stub_stage(tmp_path, monkeypatch, plan,
                                              protocol_sha256=m.SMOKE_PROTOCOL_SHA256)
    assert launched == ['change/acquisition', 'change/no-U']
    assert report['status'] == 'complete' and report['label'] == 'smoke' and report['stage'] == 'memory-M1-smoke'
    assert report['protocol_sha256'] == m.SMOKE_PROTOCOL_SHA256 and report['family']['row'] == 12
    assert len(report['owners']) == 2 and all(r['audit']['raw_audit_pass'] for r in report['owners'])
    condition = report['owners'][1]
    assert condition['cpu']['cpu_seconds'] == 2.0 and condition['wall']['owner_seconds'] > 0
    assert condition['per_tick_wall']['step_latency_seconds']['count'] == 700
    assert condition['per_tick_wall']['step_latency_seconds']['median'] == pytest.approx(.01)
    rule = report['timing_rule']
    assert rule['condition_wall_per_tick_seconds'] == pytest.approx(.05)
    assert rule['measured'] and rule['raise_m1_caps'] is False and rule['exceeded'] == []
    assert report['family_contrasts']['own_minus_no_u']['value'] is None


def test_smoke_timing_rule_triggers_on_slow_condition_ticks(tmp_path, monkeypatch):
    report, _, _ = run_stub_stage(tmp_path, monkeypatch, {'change/no-U': {'ticks': 100, 'per_tick': .13}},
                                  protocol_sha256=m.SMOKE_PROTOCOL_SHA256, row=13)
    assert report['family']['row'] == 13
    assert report['timing_rule']['exceeded'] == ['condition_wall_per_tick']
    assert report['timing_rule']['raise_m1_caps'] is True


# Launch robustness ----------------------------------------------------------------------

def test_collect_failure_keeps_supervision_and_stops(tmp_path, monkeypatch):
    real_collect = m.OwnerCgroups.collect
    calls = []
    def collect(self, leaf, timeout=5.):
        calls.append(leaf)
        if len(calls) == 1:
            real_collect(self, leaf, timeout)  # Clean up the leaf, then report a failure.
            raise OSError('cgroupfs vanished')
        return real_collect(self, leaf, timeout)
    monkeypatch.setattr(m.OwnerCgroups, 'collect', collect)
    report, launched, output = run_stub_stage(tmp_path, monkeypatch, scored_plan())
    first = report['owners'][0]
    assert launched == ['change/acquisition'] and first['status'] == 'infrastructure_failure'
    assert first['wall']['supervision_status'] == 'completed' and first['cpu']['collect_error']
    assert report['status'] == 'infrastructure-stop'
    saved = json.loads((output/'owners/00.json').read_text())
    assert saved['result']['supervision']['status'] == 'completed'


def test_process_launch_failure_removes_the_leaf(tmp_path, monkeypatch):
    def explode(*args, **kwargs):
        raise OSError('cannot spawn')
    cgroups = fake_cgroup(tmp_path, monkeypatch)
    monkeypatch.setattr(m, '_run_owner_process', explode)
    plan = {**plan_for(tmp_path), 'row': m.ROW}
    Path(plan['output']).mkdir()
    with pytest.raises(OSError, match='spawn'):
        m.launch_owner(m.family_specs()[0], plan, pilot.phase_budget(plan['phase_root']), m._now()+1000,
                       cgroups, 0, operation='prefix')
    assert not list(cgroups.work.glob('owner-*'))


def test_smoke_deadline_admits_the_condition_after_a_150_s_acquisition(tmp_path, monkeypatch):
    assert m.SMOKE_INTERNAL_SECONDS == 420 and m.SMOKE_PROTOCOL['stage_internal_seconds'] == 420
    report, launched, _ = run_stub_stage(tmp_path, monkeypatch, {'change/no-U': {'ticks': 300}},
                                         protocol_sha256=m.SMOKE_PROTOCOL_SHA256, seconds_per_owner=150.)
    assert launched == ['change/acquisition', 'change/no-U'] and report['status'] == 'complete'
    assert report['gates'] == [] and report['failed_gates'] == [] and 'gates_not_applicable' in report


def smoke_rows(acquisition_wall=100., acquisition_ticks=500, owner=60., loop=40., ticks=400):
    return [{'operation': 'prefix', 'status': 'acquired', 'acquisition_ticks': acquisition_ticks,
             'wall': {'owner_seconds': acquisition_wall}},
            {'operation': 'condition', 'status': 'scored', 'continuation_ticks': ticks,
             'wall': {'owner_seconds': owner, 'continuation_wall_seconds': loop}}]


def test_smoke_timing_rule_projects_a_900_tick_condition_and_checks_the_acquisition():
    ok = m.smoke_timing(smoke_rows())
    assert ok['condition_wall_per_tick_seconds'] == pytest.approx(.1)
    assert ok['condition_projected_900_tick_seconds'] == pytest.approx(110.)
    assert ok['exceeded'] == [] and ok['raise_m1_caps'] is False
    for rows, expected in ((smoke_rows(owner=100.), ['condition_projected']),
                           (smoke_rows(acquisition_wall=140.), ['acquisition_projected']),
                           (smoke_rows(acquisition_wall=151.), ['acquisition_wall', 'acquisition_projected']),
                           (smoke_rows(acquisition_ticks=1100), ['acquisition_ticks_near_cap']),
                           (smoke_rows(loop=52., ticks=400), ['condition_wall_per_tick']),
                           (smoke_rows(owner=80., loop=52.), ['condition_wall_per_tick', 'condition_projected'])):
        result = m.smoke_timing(rows)
        assert result['exceeded'] == expected and result['raise_m1_caps'] is True
    unmeasured = m.smoke_timing(smoke_rows()[:1])
    assert unmeasured['measured'] is False and unmeasured['raise_m1_caps'] is None
