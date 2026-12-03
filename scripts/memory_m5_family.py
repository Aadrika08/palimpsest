"""memory-M5: block-1 rows 12, 20, 22 and 40 rerun under the exit-orbit escape runtime (feasibility).

DECLARED-EDIT COPY of scripts/memory_m4_family.py (untouched); tests/test_memory_m5.py pins the exact diff.
Edits: STAGE; ROWS = the four rows the exact replay screen says diverge; MEMORY_RUNTIME = v2-reacquire-escape-v1;
PROTOCOL id and memory-M4 baseline; schema names; PROTOCOL_PLAN; INPUT_FILES (+ this driver, the M4 driver and the
escape runtime); replay_memory_audit replays packets with memory_decision_escape; the audit result and the owner
summary also carry memory_escape entries. One runner stage (memory-M5-rNN), GO and attempt per row.

memory-M4 docstring follows.
memory-M4: census of unregistered development block 1 (48 rows) under the unchanged memory-M2 runtime (feasibility).

DECLARED-EDIT COPY of scripts/memory_m3_family.py (untouched); tests/test_memory_m4.py pins the exact diff.
Edits: STAGE; ROWS = all 48; BLOCK = 1 (the registered v3 phases use development block 0); PROTOCOL id and M3
baseline; schema names; PROTOCOL_PLAN; ROW_SCREEN = the committed block-1 screen; INPUT_FILES (+ this driver and
the M3 driver); check_plan_documents also requires the screen block to equal BLOCK. One runner stage
(memory-M4-rNN), GO and attempt per row.

memory-M3 docstring follows.
memory-M3: three fresh development rows under the unchanged memory-M2 reacquire runtime (feasibility).

DECLARED-EDIT COPY of scripts/memory_m2_reacquire_family.py (that file is untouched); tests/test_memory_m3_family.py
pins the exact diff. Edits: STAGE; PROTOCOL id, rows (ROWS) instead of row, baseline = memory-M2 code PROTOCOL;
report/plan schema names; PROTOCOL_PLAN; INPUT_FILES (+ this driver and the M2 driver); protocol_specs admits
exactly ROWS; check_plan_documents binds ROWS and requires the row in the committed row screen passing_rows;
--stage family requires --row in ROWS. One runner stage (memory-M3-rNN), GO and attempt per row. ROW (4) stays
only for the disabled smoke and the screen leftovers.

memory-M2 docstring follows.
memory-M2: the memory-M1 family rerun under the reacquire runtime (labelled feasibility, NOT v3 development).

DECLARED-EDIT COPY of scripts/memory_feasibility_family.py (memory-M1; that file is untouched). The edits, each
asserted by tests/test_memory_m2_reacquire_family.py: STAGE, PROTOCOL id/scope/memory_runtime/baseline, report
and plan schema names, PROTOCOL_PLAN, INPUT_FILES (+ this driver and the variant runtime), Engine.open
memory_runtime=MEMORY_RUNTIME, native_manifest_matches requires it, the independent packet replay uses
memory_decision_reacquire, and the CLI drops --stage smoke. Everything below this paragraph is the M1 text.

memory-M1 docstring follows.

One development family, ``make_family_case('development', 0, ROW, kind)`` for kind in
change/null/no-event. Per kind: one fresh CPU FLYNN acquisition owner up to the
``await_decision`` boundary (registers the initial snapshot), then four condition owners
(own, swapped, no-U, sham) that each restore that snapshot in a fresh process and run to a
natural outcome capped at 900 ticks. 15 owners, one attempt each, no retries.

DECLARED-EDIT COPY of scripts/memory_decision_pilot.py (that file is untouched). Copied
with edits: validate_job, make_job, worker, launch_owner, native_manifest_matches,
replay_memory_audit, audit_run, plus (because Python resolves the names they call in the
pilot module) admit_prefix_failure, audit_prefix_failure, selector_for, owner_allocation
and a source_identity wrapper. Everything else is imported unchanged. The declared edits:

* cases come from make_family_case('development', 0, ROW, kind) (pilot :512, :1120);
* histories are the regenerated memory-M0 bundles, pinned by sha256 in HISTORY_INPUTS,
  loaded by load_histories here (not verify_memory_transfer.load_histories), keyed on
  case['regime'] (pilot :574, :714 keyed on spec['regime']); lineage label
  'regenerated-memory-M0' (pilot :447, :604);
* PROTOCOL/PROTOCOL_SHA256 below replace the pilot protocol hash in every TRAVEL/SELECTED
  branch (pilot :861, :995, :1040-1047, :1161) and the no-U selector provenance (:407);
* the arm schedule comes from registered_profile(case['profile_sha256'])['arm_schedule']
  (pilot :722 and worker event_tick :630);
* owner caps: acquisition 180 s internal / 190 s outer, condition 150 s / 160 s;
* each worker joins its own cgroup leaf ``work/owner-NN`` as its first statement; the
  parent reads that leaf's cpu.stat after exit and rmdirs it;
* the pilot's selected/travel/waypoint protocol and version branches in validate_job
  (pilot :457-467), the worker's selected-pilot storage branch (:566) and selected-pilot
  capped-score exception (:664), and launch_owner's owner_allocation lookup (:1137) are
  replaced by the M1/smoke protocol set (MODES) below.

``--stage smoke --row R`` (memory-M1-smoke, SMOKE_PROTOCOL, own hash) runs the same code path
for two owners on another row (default 12, never ROW): one change acquisition, then one
no-U condition. PROTOCOL itself is unchanged by the smoke. Every M1 hash check accepts
exactly {PROTOCOL_SHA256, SMOKE_PROTOCOL_SHA256}.
No native work happens at import time or in --stage screen.
"""
import argparse
import contextlib
import copy
import json
import math
import os
from pathlib import Path
import re
import resource
import shutil
import sys
import time
import uuid

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from scripts import memory_decision_pilot as pilot  # noqa: E402  (one import path only)
from scripts.memory_decision_pilot import (  # noqa: E402
    MiB, GiB, CONDITIONS, canonical, sha, file_hash, condition_digest, capped_score, admit_time,
    checked_path, overlaps, safe_output, phase_budget, SnapshotBudget, deadline_check,
    write_control, read_json, read_raw, policy_step, audit_policy, native_owner, capture_engine,
    trace_digest, policy_bindings, audit_commitment, gate_evidence, audit_travel_task_failure,
    audit_native_prefix_terminal, audit_pair, audit_case_pair, mapped_histories, u_for,
    common_helpers, source_paths)

STAGE = 'memory-M5'
ROWS = (12, 20, 22, 40)  # every block-1 row with an owner the exact replay screen says diverges
MEMORY_RUNTIME = 'v2-reacquire-escape-v1'
BASELINE_PROTOCOL_SHA256 = 'e0e73aa5756dfb0a11f54fd856fd0fa1f33ecc779aebb0fe791bd8dc65420b36'  # memory-M4 code PROTOCOL
SPLIT, BLOCK, ROW = 'development', 1, 4
KINDS = ('change', 'null', 'no-event')
LINEAGE = 'regenerated-memory-M0'
HISTORY_DIR = 'docs/reports/memory-m0'
HISTORY_INPUTS = {
    'own': (HISTORY_DIR+'/local_cue-history.json',
            '055b32ef3e3554234b3eb70df15b9d2b424cebc8e5a4901e7edfc3ab42267621'),
    'swapped': (HISTORY_DIR+'/paired_cue-history.json',
                'c7d85452157d7beceacf3be8b3e667008f0d555fa77bcaf26b6a2468912e2729')}
PROTOCOL_PLAN = 'docs/plans/memory-m5-exit-orbit-protocol.json'
ROW_SCREEN = 'docs/reports/memory-m4/row-screen-block1.json'
JOB_VERSION = 5
ACQUISITION_SECONDS = (180, 190)
CONDITION_SECONDS = (150, 160)
STAGE_INTERNAL_SECONDS = 1740
ADMISSION_MARGIN_SECONDS = 30
START_FREE_BYTES = 10*GiB
OWNER_ORDER = tuple([('prefix', kind, None) for kind in KINDS]
    + [('condition', kind, condition) for kind in KINDS for condition in ('own', 'no-U', 'swapped')]
    + [('condition', kind, 'sham') for kind in KINDS])
QUALIFIER = ('Feasibility only: one development family (correlated cases), no inferential claim, '
             'not the registered v3 development phase, no R2/held-out/biological/physical claim.')
PROTOCOL = {'version': 1, 'id': 'memory-M5-exit-orbit-escape',
    'scope': 'feasibility-family-not-v3-development', 'label': 'feasibility',
    'memory_runtime': MEMORY_RUNTIME, 'baseline_protocol_sha256': BASELINE_PROTOCOL_SHA256,
    'scenario': 'memory-decision-v2', 'case_generator': 'memory_decision_world.make_family_case',
    'split': SPLIT, 'block': BLOCK, 'rows': list(ROWS), 'kinds': list(KINDS), 'conditions': list(CONDITIONS),
    'owner_order': [list(item) for item in OWNER_ORDER], 'controller': 'flynn', 'device': 'cpu',
    'retries': 0, 'acquisition_cap': 1200, 'continuation_cap': 900,
    'arm_schedule': 'registered_profile(case.profile_sha256).arm_schedule',
    'history_inputs': {role: list(value) for role, value in HISTORY_INPUTS.items()},
    'history_lineage': LINEAGE, 'history_key': 'case.regime',
    'acquisition_internal_seconds': ACQUISITION_SECONDS[0], 'acquisition_external_seconds': ACQUISITION_SECONDS[1],
    'condition_internal_seconds': CONDITION_SECONDS[0], 'condition_external_seconds': CONDITION_SECONDS[1],
    'stage_internal_seconds': STAGE_INTERNAL_SECONDS, 'admission_margin_seconds': ADMISSION_MARGIN_SECONDS,
    'phase_max_bytes': 8*GiB, 'start_free_bytes': 10*GiB, 'min_free_bytes': 2*GiB,
    'headroom_bytes': 64*MiB, 'prefix_max_bytes': 512*MiB, 'continuation_max_bytes': 384*MiB,
    'snapshot_max_bytes': 16*MiB, 'log_max_bytes': MiB,
    'primary_contrasts': ['own-minus-no-U', 'own-minus-swapped'],
    'kind_average': 'equal-weight-over-all-three-kinds-else-null-incomplete',
    'score': 'continuation ticks if goal else 900', 'v3_development_phase': False,
    'r2_complete': False, 'qualifier': QUALIFIER}
PROTOCOL_SHA256 = sha(PROTOCOL)
SMOKE_STAGE = 'memory-M1-smoke'
SMOKE_DEFAULT_ROW = 12
SMOKE_INTERNAL_SECONDS = 420
SMOKE_ORDER = (('prefix', 'change', None), ('condition', 'change', 'no-U'))
SMOKE_PLAN = 'docs/plans/memory-m1-smoke-protocol.json'
SMOKE_TIMING_RULE = {'condition_wall_per_tick_max_seconds': .12, 'acquisition_wall_max_seconds': 150,
    'margin_seconds': 15, 'condition_projected_max_seconds': 135, 'acquisition_projected_max_seconds': 135,
    'acquisition_ticks_max': 1080,
    'condition_metric': 'condition worker continuation-loop wall seconds / continuation ticks',
    'condition_projected': '(condition owner wall - continuation-loop wall) + 900 x per-tick wall',
    'acquisition_metric': 'acquisition owner wall seconds (bounded_process elapsed)',
    'acquisition_projected': 'acquisition owner wall (natural acquisition); its ticks must stay <= 1080 (90% of 1200)',
    'consequence': 'raise the memory-M1 caps before the M1 GO; infrastructure-only change with a delta review'}
SMOKE_QUALIFIER = ('Infrastructure smoke for memory-M1 only: two owners on a non-M1 row; no scientific, '
                   'feasibility-contrast, R2 or v3-development claim.')
SMOKE_PROTOCOL = {'version': 1, 'id': 'memory-M1-smoke',
    'scope': 'infrastructure-smoke-for-memory-M1-not-a-result', 'label': 'smoke',
    'base_protocol_sha256': PROTOCOL_SHA256, 'scenario': 'memory-decision-v2',
    'case_generator': 'memory_decision_world.make_family_case', 'split': SPLIT, 'block': BLOCK,
    'row': 'cli --row R; default 12; never the M1 row', 'default_row': SMOKE_DEFAULT_ROW,
    'excluded_rows': [ROW], 'kinds': ['change'], 'conditions': ['no-U'],
    'owner_order': [list(item) for item in SMOKE_ORDER], 'controller': 'flynn', 'device': 'cpu',
    'retries': 0, 'acquisition_cap': 1200, 'continuation_cap': 900,
    'arm_schedule': PROTOCOL['arm_schedule'], 'history_inputs': PROTOCOL['history_inputs'],
    'history_lineage': LINEAGE, 'history_key': 'case.regime',
    'acquisition_internal_seconds': ACQUISITION_SECONDS[0], 'acquisition_external_seconds': ACQUISITION_SECONDS[1],
    'condition_internal_seconds': CONDITION_SECONDS[0], 'condition_external_seconds': CONDITION_SECONDS[1],
    'stage_internal_seconds': SMOKE_INTERNAL_SECONDS, 'admission_margin_seconds': ADMISSION_MARGIN_SECONDS,
    'phase_max_bytes': 8*GiB, 'start_free_bytes': 10*GiB, 'min_free_bytes': 2*GiB,
    'headroom_bytes': 64*MiB, 'prefix_max_bytes': 512*MiB, 'continuation_max_bytes': 384*MiB,
    'snapshot_max_bytes': 16*MiB, 'log_max_bytes': MiB, 'timing_rule': SMOKE_TIMING_RULE,
    'v3_development_phase': False, 'r2_complete': False, 'qualifier': SMOKE_QUALIFIER}
SMOKE_PROTOCOL_SHA256 = sha(SMOKE_PROTOCOL)
MODE_HASHES = (PROTOCOL_SHA256, SMOKE_PROTOCOL_SHA256)
JOB_FIELDS = pilot.JOB_FIELDS | {'cgroup_leaf'}
CGROUP_ROOT = Path('/sys/fs/cgroup')
LEAF_NAME = re.compile(r'owner-\d{2}')


def _now():
    return time.monotonic()


# Specs, cases and histories ---------------------------------------------------------

def family_specs(row=ROW):
    return [{'id': f'family-d{BLOCK}-r{row}-{kind}', 'split': SPLIT, 'block': BLOCK, 'row': row,
             'kind': kind} for kind in KINDS]


def protocol_mode(protocol_sha256):
    """The only two admitted protocols; resolved at call time so tests can shorten caps."""
    if protocol_sha256 == PROTOCOL_SHA256:
        return {'name': 'family', 'protocol': PROTOCOL, 'stage': STAGE, 'order': OWNER_ORDER,
                'internal_seconds': STAGE_INTERNAL_SECONDS, 'label': 'feasibility', 'qualifier': QUALIFIER,
                'default_row': ROW, 'schema': 'memory-m5-escape-report-v1',
                'plan_schema': 'memory-m5-escape-plan-v1'}
    if protocol_sha256 == SMOKE_PROTOCOL_SHA256:
        return {'name': 'smoke', 'protocol': SMOKE_PROTOCOL, 'stage': SMOKE_STAGE, 'order': SMOKE_ORDER,
                'internal_seconds': SMOKE_INTERNAL_SECONDS, 'label': 'smoke', 'qualifier': SMOKE_QUALIFIER,
                'default_row': SMOKE_DEFAULT_ROW, 'schema': 'memory-m1-smoke-report-v1',
                'plan_schema': 'memory-m1-smoke-plan-v1'}
    raise ValueError('Unknown memory-M1 protocol')


def protocol_specs(protocol_sha256, row):
    """M1 admits only ROW (three kinds); the smoke admits any other development row, change only."""
    mode = protocol_mode(protocol_sha256)
    if type(row) is not int or not 0 <= row < 48:
        raise ValueError('Unfrozen family row')
    if mode['name'] == 'family':
        if row not in ROWS:
            raise ValueError('Row not admitted by memory-M5')
        return family_specs(row)
    if row == ROW:
        raise ValueError('The smoke may not use the memory-M1 row')
    return [spec for spec in family_specs(row) if spec['kind'] == 'change']


def family_case(spec):
    from palimpsest import memory_decision_world as world
    return world.make_family_case(spec['split'], spec['block'], spec['row'], spec['kind'])


def arm_schedule(case):
    from palimpsest import memory_decision_world as world
    schedule = world.registered_profile(case['profile_sha256'])['arm_schedule']
    return {'event_offset': schedule['event_offset'], 'decision_offset': schedule['decision_offset']}


def load_histories(repo):
    """Regenerated M0 bundles only; verify_memory_transfer.load_histories pins the lost files."""
    from palimpsest import artifacts, memory, memory_experiment as experiment, memory_history
    result = {}
    for role, (relative, expected) in HISTORY_INPUTS.items():
        path = checked_path(Path(repo)/relative)
        if file_hash(path) != expected:
            raise ValueError('Regenerated memory-M0 history bundle hash differs')
        bundle = artifacts._json(artifacts._read(path, memory_history.MAX_RESULT_BYTES))
        e, u = memory.validate_e(bundle['e']), memory.validate_u(bundle['u'])
        if (bundle['history_sha256'] != memory.sha256(e)
                or memory.canonical_bytes(memory.fit(e)) != memory.canonical_bytes(u)):
            raise ValueError('Regenerated E/U identity or E-only refit differs')
        result[role] = {'e': e, 'u': u, 'path': relative, 'sha256': expected}
    if experiment._ids(result['own']['e']) & experiment._ids(result['swapped']['e']):
        raise ValueError('Own/swapped regenerated namespaces overlap')
    return result


def case_histories(case, repo):
    return mapped_histories(case['regime'], load_histories(repo))


def selector_for(condition, histories, protocol_sha256=PROTOCOL_SHA256):
    protocol_mode(protocol_sha256)
    result = common_helpers().selector_config(condition, histories)
    if condition not in ('own', 'swapped', 'sham'):
        result['provenance_sha256'] = protocol_sha256
    return result


def owner_allocation(operation, protocol_sha256=PROTOCOL_SHA256):
    protocol_mode(protocol_sha256)
    if operation == 'prefix':
        return ACQUISITION_SECONDS
    if operation == 'condition':
        return CONDITION_SECONDS
    raise ValueError('memory-M1 admits only acquisition and condition owners')


def source_identity(repo, assets):
    result = pilot.source_identity(repo, assets)
    result['family_driver_sha256'] = file_hash(Path(__file__))
    return result


# Per-owner cgroup accounting ---------------------------------------------------------

class CgroupUnavailable(RuntimeError):
    pass


def _make_leaf(path):
    path.mkdir()


def _leaf_pids(path):
    return [int(p) for p in (path/'cgroup.procs').read_text().split()]


def _remove_leaf(path):
    os.rmdir(path)


def cgroup_line(leaf, root=None):
    root = CGROUP_ROOT if root is None else Path(root)
    return '0::/'+str(Path(leaf).relative_to(root))


def check_leaf(leaf):
    leaf = Path(leaf)
    if (not leaf.is_absolute() or not leaf.is_relative_to(CGROUP_ROOT) or '..' in leaf.parts
            or not LEAF_NAME.fullmatch(leaf.name) or leaf.parent.name != 'work'):
        raise ValueError('Owner cgroup leaf must be work/owner-NN under the cgroup root')
    return leaf


def join_cgroup(leaf):
    """Worker's first statement: move this process into its own owner leaf."""
    leaf = check_leaf(leaf)
    descriptor = os.open(leaf/'cgroup.procs', os.O_WRONLY)
    try:
        os.write(descriptor, str(os.getpid()).encode())
    finally:
        os.close(descriptor)
    return leaf


def read_cpu_stat(leaf):
    values = {}
    for line in (Path(leaf)/'cpu.stat').read_text().splitlines():
        key, value = line.split()
        values[key] = int(value)
    if any(key not in values for key in ('usage_usec', 'user_usec', 'system_usec')):
        raise ValueError('cpu.stat lacks usage/user/system usec')
    return {key: values[key] for key in ('usage_usec', 'user_usec', 'system_usec')}


class OwnerCgroups:
    """Leaves under the run_research_stage.py inner ``work`` leaf; never enables controllers."""

    def __init__(self, work, root=None):
        self.work, self.root = Path(work), CGROUP_ROOT if root is None else Path(root)

    @classmethod
    def discover(cls, proc_text=None, root=None):
        root = CGROUP_ROOT if root is None else Path(root)
        try:
            text = Path('/proc/self/cgroup').read_text() if proc_text is None else proc_text
        except OSError as error:
            raise CgroupUnavailable('Cannot read /proc/self/cgroup') from error
        lines = text.strip().splitlines()
        if len(lines) != 1 or not lines[0].startswith('0::/'):
            raise CgroupUnavailable('A cgroup v2 unified hierarchy is required')
        relative = lines[0][3:]
        if Path(relative).name != 'work' or '..' in Path(relative).parts:
            raise CgroupUnavailable('Stage must run inside the run_research_stage.py inner work leaf')
        work = root/relative.lstrip('/')
        if not all((work/name).is_file() for name in ('cgroup.procs', 'cpu.stat')):
            raise CgroupUnavailable('Work leaf lacks cgroup.procs/cpu.stat')
        return cls(work, root)

    def create(self, index):
        if type(index) is not int or not 0 <= index < 100:
            raise ValueError('Owner index out of range')
        leaf = self.work/f'owner-{index:02d}'
        _make_leaf(leaf)
        return leaf

    def collect(self, leaf, timeout=5.):
        leaf = Path(leaf)
        result = {'leaf': str(leaf), 'killed': False}
        end = time.monotonic()+timeout
        while _leaf_pids(leaf) and time.monotonic() < end:
            time.sleep(.05)
        if _leaf_pids(leaf):
            result['killed'] = True
            (leaf/'cgroup.kill').write_text('1')
            end = time.monotonic()+timeout
            while _leaf_pids(leaf) and time.monotonic() < end:
                time.sleep(.05)
        result['drained'] = not _leaf_pids(leaf)
        result.update(read_cpu_stat(leaf))
        result['cpu_seconds'] = result['usage_usec']/1e6
        for attempt in range(5):  # Bounded EBUSY retry; removal still proves an empty leaf.
            try:
                _remove_leaf(leaf)
                result.update(removed=True, remove_attempts=attempt+1)
                break
            except OSError as error:
                result.update(removed=False, remove_error=str(error), remove_attempts=attempt+1)
                if attempt < 4:
                    time.sleep(.1)
        return result


def children_cpu_seconds():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime+usage.ru_stime


def tick_timing(rows, owner_wall=None):
    """step_latency is env.step physics only; latency is the FLYNN policy forward pass."""
    def summary(values):
        values = sorted(float(v) for v in values)
        if not values:
            return {'count': 0, 'median': None, 'p95': None, 'sum': 0.}
        middle = len(values)//2
        median = values[middle] if len(values) % 2 else (values[middle-1]+values[middle])/2
        return {'count': len(values), 'median': median,
                'p95': values[min(len(values)-1, math.ceil(.95*len(values))-1)], 'sum': sum(values)}
    step = [float(row['step_latency']) for row in rows]
    policy = [float(row['latency']) for row in rows]
    return {'step_latency_seconds': summary(step), 'policy_latency_seconds': summary(policy),
            'step_plus_policy_seconds': summary([a+b for a, b in zip(step, policy)]),
            'owner_wall_seconds_per_tick': (owner_wall/len(rows) if owner_wall is not None and rows else None)}


# Worker ------------------------------------------------------------------------------

def validate_job(raw, *, read_only=False):
    """Validate private jobs; only auditors may inspect already allocated output."""
    if type(read_only) is not bool:
        raise ValueError('Read-only job validation requires a boolean')
    if type(raw) is not dict or set(raw) != JOB_FIELDS or len(canonical(raw)) > 256*1024:
        raise ValueError('Unknown/missing or oversized private worker fields')
    job = copy.deepcopy(raw)
    if type(job['version']) is not int or job['version'] != JOB_VERSION or job['protocol_sha256'] not in MODE_HASHES:
        raise ValueError('Worker protocol differs')
    mode = protocol_mode(job['protocol_sha256'])
    if job['stage'] != mode['stage'] or job['operation'] not in ('prefix', 'condition'):
        raise ValueError('Unsupported worker stage/operation')
    owner_allocation(job['operation'], job['protocol_sha256'])
    if job['condition'] not in (*CONDITIONS, None):
        raise ValueError('Unsupported condition')
    if job['operation'] == 'condition' and job['condition'] is None:
        raise ValueError('Scored branches require a condition')
    if job['operation'] != 'condition' and job['condition'] is not None:
        raise ValueError('Acquisition has no selector condition')
    try:
        specs = protocol_specs(job['protocol_sha256'], job['spec'].get('row') if type(job['spec']) is dict else None)
    except ValueError as error:
        raise ValueError('Unfrozen family row, held-out or v2 case: '+str(error)) from error
    if job['spec'] not in specs:
        raise ValueError('Unfrozen family row, held-out or v2 case')
    if (job['operation'], job['spec']['kind'], job['condition']) not in mode['order']:
        raise ValueError('Owner is not in this protocol\'s owner order')
    for key in ('repo', 'assets', 'history_root', 'output', 'stage_output', 'phase_root'):
        if type(job[key]) is not str or not Path(job[key]).is_absolute() or str(checked_path(job[key])) != job[key]:
            raise ValueError('Worker paths must be absolute and have no symlinks')
    if Path(job['repo']) != REPO or type(job['run_id']) is not str or uuid.UUID(job['run_id']).hex != job['run_id']:
        raise ValueError('Worker checkout/run identity differs')
    if Path(job['history_root']) != REPO/HISTORY_DIR:
        raise ValueError('Worker history root must be the regenerated memory-M0 directory')
    if Path(job['output']) != Path(job['stage_output'])/'runs'/job['run_id'] or not Path(job['stage_output']).is_relative_to(Path(job['phase_root'])):
        raise ValueError('Worker output escapes stage/phase allocation')
    if type(job['cgroup_leaf']) is not str:
        raise ValueError('Worker requires its owner cgroup leaf')
    check_leaf(job['cgroup_leaf'])
    sources = source_paths(job['repo'], job['assets'], job['history_root'])
    if read_only:
        if any(overlaps(checked_path(job['output']), source) for source in sources):
            raise ValueError('Output overlaps a source input')
    else:
        safe_output(job['output'], sources)
    if job['operation'] == 'condition':
        path = checked_path(job['snapshot_path'])
        if not path.is_relative_to(Path(job['stage_output'])) or path.suffix != '.snp':
            raise ValueError('Restore source must be an acquired snapshot in this stage')
        for key in ('snapshot_sha256', 'expected_invariant'):
            if type(job[key]) is not str or len(job[key]) != 64 or any(c not in '0123456789abcdef' for c in job[key]):
                raise ValueError('Missing restore hash/invariant')
    elif any(job[key] is not None for key in ('snapshot_path', 'snapshot_sha256', 'expected_invariant')):
        raise ValueError('Fresh acquisition cannot receive a restore source')
    from palimpsest import memory_decision_world as world
    expected = family_case(job['spec'])
    if (canonical(job['case']) != canonical(expected) or expected['version'] != 3
            or world.geometry_check(expected).get('valid') is not True):
        raise ValueError('Worker case differs or frozen geometry is invalid')
    return job


def worker(raw):
    started = time.monotonic()
    join_cgroup(raw['cgroup_leaf'] if type(raw) is dict else None)  # First statement: own CPU leaf.
    job = validate_job(raw)  # Must precede model import, allocation and any other write.
    internal, _ = owner_allocation(job['operation'], job['protocol_sha256'])
    deadline = started+internal
    storage = phase_budget(job['phase_root'])  # Parent lease; no child lock.
    if source_identity(job['repo'], job['assets']) != job['source_identity']:
        raise ValueError('Worker source/prepared assets changed before writer admission')
    histories = case_histories(job['case'], job['repo'])
    schedule = arm_schedule(job['case'])
    deadline_check(deadline)
    from palimpsest.engine import Engine
    from palimpsest.snapshots import read_snapshot
    from palimpsest.replay import _register_initial
    run = Path(job['output'])
    limit = 384*MiB if job['operation'] == 'condition' else 512*MiB
    storage.check(limit+16*MiB, path=run)
    native = None
    if job['snapshot_path'] is not None:
        if file_hash(job['snapshot_path']) != job['snapshot_sha256']:
            raise ValueError('Acquired restore source checksum differs')
        native = read_snapshot(job['snapshot_path'])
        if condition_digest(native) != job['expected_invariant']:
            raise ValueError('Acquired source invariant differs')
        if native['application']['memory']['supervisor']['phase'] != 'await_decision':
            raise ValueError('Source is not the real acquired decision boundary')
    run.mkdir(parents=True, exist_ok=False)
    write_control(run/'owner.json', {**native_owner(job['run_id']),
        'cgroup': Path('/proc/self/cgroup').read_text().strip()}, storage)
    engine = None
    report = {'version': 1, 'run_id': job['run_id'], 'run': str(run), 'case_id': job['spec']['id'],
        'operation': job['operation'], 'condition': job['condition'], 'status': 'failed',
        'acquired': False, 'goal': False, 'continuation_ticks': 0, 'invariants_preserved': False,
        'qualifier': QUALIFIER, 'r2_complete': False}
    try:
        engine = Engine.open(job['repo'], job['assets'], run/'recording', controller='flynn', device='cpu',
            seed=job['case']['seed'], scenario='memory-decision-v2', memory_case=job['case'],
            run_id=job['run_id'], max_bytes=limit, storage_budget=storage, memory_runtime=MEMORY_RUNTIME,
            **({'restore_snapshot': native} if native is not None else {}))
        engine.writer.manifest.update(memory_decision_pilot_protocol_sha256=job['protocol_sha256'],
            memory_decision_pilot_job=job, historical_lineage=LINEAGE)
        audit_policy(engine)
        if native is not None:
            if condition_digest(capture_engine(engine)) != job['expected_invariant']:
                raise ValueError('Restore changed native/model/RNG/M/E/supervisor state')
            report['invariants_preserved'] = True
        else:
            for _ in range(1200):
                deadline_check(deadline)
                if engine.memory['supervisor']['phase'] == 'await_decision' or engine.phase != 'paused':
                    break
                policy_step(engine)
        report['acquired'] = (engine.phase == 'paused' and engine.memory['supervisor']['phase'] == 'await_decision')
        if not report['acquired']:
            raise ValueError('Real CPU FLYNN prefix did not obtain both open observations and return')
        _register_initial(engine, run, SnapshotBudget(storage))
        initial = read_snapshot(run/'snapshots/initial.snp')
        report.update(snapshot_path=str(run/'snapshots/initial.snp'), snapshot_sha256=file_hash(run/'snapshots/initial.snp'),
            invariant=condition_digest(initial), acquisition_ticks=engine.episode_step)
        if job['operation'] == 'condition':
            condition = job['condition']
            engine.configure_memory_selector(selector_for(condition, histories, job['protocol_sha256']),
                                             u=u_for(condition, histories))
            if condition_digest(capture_engine(engine)) != report['invariant']:
                raise ValueError('Selector/U substitution changed preserved continuation state')
            engine.arm_memory_decision()
            report['event_tick'] = (engine.episode_step+schedule['event_offset']
                                    if job['case']['event_enabled'] else None)
            report['decision_tick'] = engine.episode_step+schedule['decision_offset']
            start_tick, loop_started = engine.episode_step, time.monotonic()
            for _ in range(900):
                deadline_check(deadline)
                if engine.phase != 'paused':
                    break
                policy_step(engine)
            report['continuation_ticks'] = engine.episode_step-start_tick
            report['continuation_wall_seconds'] = time.monotonic()-loop_started
        report['status'] = 'recorded'
    except Exception as error:
        report['error'] = {'type': type(error).__name__, 'message': str(error)}
    finally:
        if engine is not None:
            report.update(final_phase=engine.phase, outcome=copy.deepcopy(engine.last_outcome),
                final_memory=copy.deepcopy(engine.memory), world_state=copy.deepcopy(engine.world_task_state),
                total_ticks=engine.episode_step)
            report['goal'] = engine.memory['supervisor']['phase'] == 'goal'
            try:
                engine.close()
            except Exception as error:
                report.update(status='cleanup_failed', cleanup_error={'type': type(error).__name__, 'message': str(error)})
        try:
            if source_identity(job['repo'], job['assets']) != job['source_identity']:
                raise ValueError('Source/prepared asset identity changed during native owner')
            deadline_check(deadline)
        except Exception as error:
            report.update(status='failed', identity_or_time_error={'type': type(error).__name__, 'message': str(error)})
    report['wall_seconds'] = time.monotonic()-started
    if job['operation'] == 'condition':
        report['capped_ticks'] = capped_score(report)
    write_control(run/'worker-report.json', report, storage)
    return 0 if report['status'] == 'recorded' else 1


# Audits ------------------------------------------------------------------------------

def replay_memory_audit(job, data, snapshot, report, *, require_terminal_cue=False):
    """Reconsume independently reconstructed packets and bind exact M/route decisions."""
    from palimpsest import memory_decision_escape as memory_decision
    state = (copy.deepcopy(snapshot['application']['memory']) if job['snapshot_path'] is not None
             else memory_decision.initialize(job['case']))
    arm = arm_schedule(job['case'])
    expected_details, bearing, cue_exceptions = [], None, []
    for index, event in enumerate(data['events']):
        kind = event['kind']
        if kind == 'snapshot_registered':
            if state != snapshot['application']['memory']:
                raise ValueError('Acquired snapshot M/supervisor differs from actual packet replay')
        elif kind == 'memory_selector_configured':
            histories = case_histories(job['case'], job['repo'])
            condition = job['condition'] or 'no-U'
            if (event['selector'] != selector_for(condition, histories, job['protocol_sha256'])
                    or event['u'] != u_for(condition, histories)):
                raise ValueError('Retained selector substitution differs from regenerated M0 resources')
            state = memory_decision.configure_selector(state, event['selector'], event['u'])
        elif kind == 'memory_decision_armed':
            boundary = snapshot['application']['episode_step']
            schedule = event['schedule']
            if (schedule['boundary_tick'] != boundary or schedule['decision_tick'] != boundary+arm['decision_offset']
                    or schedule['event_tick'] != (boundary+arm['event_offset'] if job['case']['event_enabled'] else None)):
                raise ValueError('Decision/event schedule differs from identical acquired boundary')
            state = memory_decision.arm(state, boundary)
        elif kind == 'memory_sensed':
            if expected_details:
                raise ValueError('Recorded decision details were omitted')
            try:
                state, bearing, expected_details = memory_decision.advance_memory(state, event['packet'])
            except memory_decision.CueUnavailable as error:
                if report.get('final_phase') != 'failed' or (report.get('outcome') or {}).get('type') != 'CueUnavailable':
                    raise ValueError('Unrecorded sensor contract failure')
                cue_exceptions.append({'tick': event['episode_step'], 'message': str(error), 'index': index})
                expected_details = []
        elif kind == 'memory_decision':
            if not expected_details or event['detail'] != expected_details.pop(0):
                raise ValueError('Recorded commitment/M/selector/transition differs from independent packet replay')
        elif kind == 'memory_cue':
            if expected_details or event['bearing'] != bearing:
                raise ValueError('Bearing bridge differs from shared supervisor replay')
    if expected_details:
        raise ValueError('Final supervisor decisions omitted')
    if require_terminal_cue:
        if (len(cue_exceptions) != 1 or cue_exceptions[0]['tick'] != report['total_ticks'] or
                cue_exceptions[0]['message'] != (report.get('outcome') or {}).get('message')):
            raise ValueError('Terminal CueUnavailable tick/message is not independently reproduced')
        subsequent = data['events'][cue_exceptions[0]['index']+1:]
        if any(e['kind'] in ('memory_sensed', 'memory_decision', 'memory_cue', 'neural_policy_call',
                             'snapshot_registered', 'memory_selector_configured', 'memory_decision_armed') for e in subsequent):
            raise ValueError('Policy or supervisor progress followed terminal CueUnavailable')
    if report['goal']:
        state = memory_decision.mark_goal(state)
    if state != report['final_memory']:
        raise ValueError('Final M/E/requests/supervisor differs from independent declared-packet replay')


def native_manifest_matches(job, manifest):
    from palimpsest.profiles import validate_decision
    expected_limit = 384*MiB if job['operation'] == 'condition' else 512*MiB
    return (manifest.get('controller') == 'flynn' and manifest.get('requested_device') == 'cpu'
        and manifest.get('run_id') == job['run_id']
        and manifest.get('scenario') == validate_decision('memory-decision-v2', 'checker', 'flynn', profile_sha256=job['case']['profile_sha256'])
        and manifest.get('memory_case') == job['case']
        and manifest.get('memory_decision_pilot_protocol_sha256') == job['protocol_sha256']
        and manifest.get('historical_lineage') == LINEAGE
        and manifest.get('recording_max_bytes') == expected_limit
        and manifest.get('memory_decision_pilot_job') == job
        and manifest.get('memory_runtime') == MEMORY_RUNTIME)


def admit_prefix_failure(job, supervised, report, manifest):
    if (job['snapshot_path'] is not None or job['operation'] != 'prefix' or
            supervised.get('status') != 'failed' or supervised.get('returncode') != 1 or 'failure' in supervised or 'error' in supervised or
            report.get('status') != 'failed' or report.get('acquired') is not False or
            report.get('goal') is not False or report.get('continuation_ticks') != 0 or
            any(k in report for k in ('identity_or_time_error', 'cleanup_error', 'snapshot_path')) or
            report.get('error', {}).get('message') != 'Real CPU FLYNN prefix did not obtain both open observations and return' or
            manifest.get('status') == 'running' or not native_manifest_matches(job, manifest)):
        raise ValueError('Unqualified acquisition infrastructure failure')


def audit_prefix_failure(job, supervised, deadline=None):
    """An audited natural acquisition failure is evidence; runtime errors are not."""
    from palimpsest import memory_decision, memory_decision_world as world
    data = read_raw(job['output'], deadline)
    report = read_json(Path(job['output'])/'worker-report.json')
    admit_prefix_failure(job, supervised, report, data['manifest'])
    state = world.validate_state(report['world_state'])
    if state['case'] != job['case'] or state['armed_boundary_tick'] is not None:
        raise ValueError('Failed prefix changed or armed its world case')
    reason = report['final_memory']['supervisor']['failure_reason']
    cue_failure = (report.get('outcome') or {}).get('type') == 'CueUnavailable' and report.get('final_phase') == 'failed'
    declared_failure = (report['final_memory']['supervisor']['phase'] == 'failure' and
        reason in ('acquisition_timeout', 'waypoint_timeout', 'inspection_timeout', 'acquisition_incomplete'))
    if not (cue_failure or declared_failure):
        reason = audit_native_prefix_terminal(data, report)
    environments = [e for e in data['events'] if e['kind'] == 'environment']
    if len(environments) != 1 or any(environments[0].get(k) != job['source_identity'].get(k)
            for k in ('source_sha256', 'lock_sha256', 'upstream_commit')):
        raise ValueError('Actual failed owner source provenance differs')
    if any(e['kind'] in ('snapshot_registered', 'memory_decision_armed', 'memory_selector_configured') for e in data['events']):
        raise ValueError('Incomplete prefix contains continuation evidence')
    total = report['total_ticks']
    if type(total) is not int or not 0 < total <= 1200 or [int(r['tick']) for r in data['rows']] != list(range(total)):
        raise ValueError('Failed prefix control trace is incomplete or out of allocation')
    policy_bindings(data)
    packets = [e for e in data['events'] if e['kind'] == 'memory_sensed']
    if [e['episode_step'] for e in packets] not in (list(range(total)), list(range(total+1))):
        raise ValueError('Failed prefix sensor trace is incomplete or duplicated')
    path = 0.
    for row in data['rows']:
        x, y = map(float, row['pose'][:2]); nx, ny = map(float, row['next_pose'][:2])
        path += math.hypot(nx-x, ny-y)
        if x*nx <= 0 and x != nx:
            raise ValueError('Acquisition-only prefix crossed the separator')
    for event in packets:
        deadline_check(deadline)
        tick = event['episode_step']
        pose = (data['rows'][tick]['pose'] if tick < total else data['rows'][-1]['next_pose']).tolist()
        expected = memory_decision.capture_symbolic(*world.reconstruct_inputs(job['case'], pose, tick,
            gate_result='not_requested'), episode_id='episode-0', tick=tick)
        if event['packet'] != expected:
            raise ValueError('Failed prefix packet differs from actual recorded pose')
    if cue_failure and [e['episode_step'] for e in packets] != list(range(total+1)):
        raise ValueError('Terminal sensor-only failure packet is missing')
    replay_memory_audit(job, data, None, report, require_terminal_cue=cue_failure)
    if job['protocol_sha256'] in MODE_HASHES and (cue_failure or declared_failure):
        reason = audit_travel_task_failure(data, report)
    result = {'status': 'failed', 'raw_audit_pass': True, 'retained_task_failure': True,
        'acquired': False, 'goal': False, 'continuation_ticks': 0, 'total_ticks': total,
        'packet_count': len(packets), 'policy_calls': len(data['rows']), 'path_length': path,
        'failure_reason': reason, 'outcome': report.get('outcome'), 'final_phase': report['final_phase'],
        'final_memory_sha256': sha(report['final_memory']), 'trace_digest': trace_digest(data['rows']),
        'tick_timing': tick_timing(data['rows'], report.get('wall_seconds'))}
    if cue_failure:
        message = report['outcome']['message']
        target = message.removeprefix('selected_waypoint_unavailable: ')
        if target not in job['case']['landmarks']:
            raise ValueError('Unavailable cue failure names an undeclared target')
        pose = data['rows'][-1]['next_pose'].tolist()
        xy = job['case']['landmarks'][target]
        result['failure_target'] = target
        result['failure_pose'] = pose
        result['failure_bearing_degrees'] = math.degrees(math.remainder(math.atan2(xy[1]-pose[1], xy[0]-pose[0])-pose[2], 2*math.pi))
        result['failure_range_m'] = math.dist(pose[:2], xy)
    return result


def audit_run(job, supervised, deadline=None):
    from palimpsest import memory_decision_world as world, memory_decision
    from palimpsest.replay import _initial_snapshot
    data = read_raw(job['output'], deadline)
    report = read_json(Path(job['output'])/'worker-report.json')
    manifest = data['manifest']
    if (supervised.get('status') != 'completed' or supervised.get('returncode') != 0
            or report.get('status') != 'recorded' or 'cleanup_error' in report
            or manifest.get('status') == 'running'
            or not native_manifest_matches(job, manifest)):
        raise ValueError('Native owner, terminal recording, source/controller or job identity differs')
    environments = [e for e in data['events'] if e['kind'] == 'environment']
    if len(environments) != 1 or any(environments[0].get(k) != job['source_identity'].get(k)
            for k in ('source_sha256', 'lock_sha256', 'upstream_commit')):
        raise ValueError('Actual environment source provenance differs')
    expected_limit = 384*MiB if job['operation'] == 'condition' else 512*MiB
    if manifest.get('recording_max_bytes') != expected_limit:
        raise ValueError('Native recording cap differs')
    policy_bindings(data)
    snapshot, entry, _ = _initial_snapshot(data)
    if (entry['sha256'] != report.get('snapshot_sha256')
            or file_hash(report['snapshot_path']) != entry['sha256']
            or condition_digest(snapshot) != report.get('invariant')
            or snapshot['application'].get('schema_version') != 8
            or snapshot['application']['memory'].get('version') != 3
            or snapshot['application']['memory']['supervisor']['phase'] != 'await_decision'):
        raise ValueError('Registered acquired snapshot or task/application version differs')
    if job['snapshot_path'] is not None and condition_digest(snapshot) != job['expected_invariant']:
        raise ValueError('Restore/configuration changed preserved snapshot state')
    state = report.get('world_state') or {}
    event_tick, gate_result = state.get('event_tick'), state.get('gate_result')
    changes = [e.get('detail', {}) for e in data['events'] if e['kind'] == 'memory_world_changed']
    applied = [e for e in changes if e.get('kind') == 'memory_gate_applied']
    scheduled_unexecuted = gate_evidence(job['case'], job['operation'], state, applied, report)
    sensed = {e['episode_step']: e['packet'] for e in data['events'] if e['kind'] == 'memory_sensed'}
    if len(sensed) != len([e for e in data['events'] if e['kind'] == 'memory_sensed']):
        raise ValueError('Duplicate symbolic packet tick')
    observations = []
    bypasses = []
    path = 0.
    for row in data['rows']:
        deadline_check(deadline)
        tick = int(row['tick'])
        inputs = world.reconstruct_inputs(job['case'], row['pose'].tolist(), tick,
            event_tick=event_tick, gate_result=gate_result or 'not_requested')
        expected = memory_decision.capture_symbolic(inputs[0], inputs[1], inputs[2], episode_id='episode-0', tick=tick)
        if sensed.get(tick) != expected:
            raise ValueError('Recorded packet/arrival differs from independent actual-pose frozen geometry reconstruction')
        observations.extend(item for item in expected['passages'] if item['passability'] != 'unobserved')
        x, y = map(float, row['pose'][:2]); nx, ny = map(float, row['next_pose'][:2])
        path += math.hypot(nx-x, ny-y)
        if x*nx <= 0 and x != nx:
            crossing_y = y+(ny-y)*(-x)/(nx-x)
            if abs(abs(crossing_y)-1.) > .3+1e-6:
                bypasses.append({'tick': tick, 'y': crossing_y})
    if bypasses:
        raise ValueError('Actual motor trace crosses separator outside admitted apertures')
    extra = set(sensed)-{int(row['tick']) for row in data['rows']}
    if extra:
        if extra != {report.get('total_ticks')} or report.get('final_phase') != 'failed':
            raise ValueError(f'Unsupported symbolic packets without control rows: {sorted(extra)}')
        source_rows = data['rows']
        if not source_rows and job['snapshot_path'] is not None:
            source_rows = read_raw(Path(job['snapshot_path']).parents[1], deadline)['rows']
        if not source_rows:
            raise ValueError('Failed symbolic boundary has no retained actual pose')
        tick = next(iter(extra))
        inputs = world.reconstruct_inputs(job['case'], source_rows[-1]['next_pose'].tolist(), tick,
            event_tick=event_tick, gate_result=gate_result or 'not_requested')
        expected = memory_decision.capture_symbolic(*inputs, episode_id='episode-0', tick=tick)
        if sensed[tick] != expected:
            raise ValueError('Failed boundary symbolic packet does not match retained actual pose')
        observations.extend(p for p in expected['passages'] if p['passability'] != 'unobserved')
    facts = snapshot['application']['memory']['m']['facts']
    prefix_sensed = [e['packet'] for e in data['events'] if e['kind'] == 'memory_sensed'
        and e['episode_step'] < snapshot['application']['episode_step']]
    if job['snapshot_path'] is None:
        for fact in facts:
            evidence = fact.get('evidence')
            candidates = [p for packet in prefix_sensed for p in packet['passages']
                if p['subject_id'] == fact['subject_id'] and p['passability'] == 'open']
            if fact.get('estimate') != 'open' or evidence is None or not candidates:
                raise ValueError('Acquired belief lacks a real initial open sample')
    replay_memory_audit(job, data, snapshot, report,
        require_terminal_cue=job['protocol_sha256'] in MODE_HASHES
            and (report.get('outcome') or {}).get('type') == 'CueUnavailable')
    details = [e['detail'] for e in data['events'] if e['kind'] == 'memory_decision']
    commits = [d for d in details if d['kind'] == 'memory_commitment']
    graph = world.public_graph(job['case'])
    routes = {r['route_id']: r for r in graph['routes']}
    for detail in commits:
        audit_commitment(detail)
        if detail['route_id'] not in routes or detail['subject_id'] != routes[detail['route_id']]['subject_id']:
            raise ValueError('Commitment selected private/non-public route')
        for row in detail['inputs']:
            route = routes.get(row['route_id'])
            if route is None or row['cost'] != route['cost'] or row['fact_id'] != route['fact_id']:
                raise ValueError('Commitment changed frozen public graph cost/fact mapping')
        if detail.get('tick') is None:
            raise ValueError('Commitment lacks public tick')
    transitions = [d for d in details if d['kind'] == 'memory_transition']
    inspections = [d for d in details if d['kind'] == 'memory_inspection']
    searches = [d for d in details if d['kind'] == 'memory_reacquire']
    escapes = [d for d in details if d['kind'] == 'memory_escape']
    scored_start = snapshot['application']['episode_step']
    scored = [row for row in data['rows'] if int(row['tick']) >= scored_start]
    if report['continuation_ticks'] != len(scored):
        raise ValueError('Capped score count differs from actual scored motor rows')
    if report['goal']:
        goal_xy = job['case']['goal_xy']
        radius = snapshot['identity']['environment_profile']['values']['goal_radius']
        if (not scored or (report.get('outcome') or {}).get('reason') != 'goal'
                or math.hypot(*(float(scored[-1]['next_pose'][i])-goal_xy[i] for i in range(2))) >= radius):
            raise ValueError('Goal label lacks actual declared geometric termination')
    result = {**report, 'job_id': job['spec']['id']+('/'+job['condition'] if job['condition'] else ''),
        'event_tick': event_tick, 'path_length': path, 'bypasses': [],
        'scheduled_event_unexecuted_task_failure': scheduled_unexecuted,
        'trace_digest': trace_digest(scored), 'raw_audit_pass': True, 'policy_binding_pass': True,
        'native_policy_replay_scope': ('acquired-snapshot-continuation' if job['snapshot_path'] is not None
            else 'full-prefix-policy-replay-unsupported-first-registered-snapshot-is-after-prefix'),
        'commitment_inputs': [d['inputs'] for d in commits],
        'route_commits': [{'tick': d['tick'], 'route_id': d['route_id'], 'subject_id': d['subject_id']}
            for d in commits], 'post_event_samples': sorted({p['tick'] for p in observations
                if event_tick is not None and p['tick'] >= event_tick}),
        'inspection_count': len(inspections), 'replans': sum(t['to'] == 'replan' for t in transitions),
        'retreat_completed': any(t['from'] == 'retreat' and t['to'] == 'replan' for t in transitions),
        'unavailable_cues': int((report.get('outcome') or {}).get('type') == 'CueUnavailable'),
        'reacquire': {'ticks': len(searches), 'first_tick': searches[0]['tick'] if searches else None,
            'last_tick': searches[-1]['tick'] if searches else None,
            'episodes': sum(1 for i, d in enumerate(searches) if i == 0 or d['tick'] != searches[i-1]['tick']+1),
            'phases': sorted({d['phase'] for d in searches}), 'targets': sorted({d['landmark_id'] for d in searches}),
            'sides': sorted({1 if d['bearing'][1] > 0 else -1 for d in searches})},
        'escape': {'ticks': len(escapes), 'starts': sorted({d['started_tick'] for d in escapes}),
            'targets': sorted({d['landmark_id'] for d in escapes}), 'sides': sorted({d['side'] for d in escapes})},
        'supervisor_failure_reason': report['final_memory']['supervisor'].get('failure_reason'),
        'first_commitment_blocked': bool(commits and gate_result == 'closed' and
            commits[0]['subject_id'] == job['case'].get('closure_subject_id')),
        'tick_timing': tick_timing(data['rows'], report.get('wall_seconds'))}
    if job['operation'] == 'condition':
        result['capped_ticks'] = capped_score(result)
        if not report['goal']:
            result['retained_task_failure_reason'] = audit_travel_task_failure(data, report, source_snapshot=snapshot)
            result['retained_task_failure'] = True
    else:
        result.pop('capped_ticks', None)
    return result


# Row screen (no native work) ----------------------------------------------------------

SCREEN_CRITERION = ('A row passes when, for all three kinds, geometry_check(case) is valid and '
    'arrival_analysis(case, include_routes=True) finds at least one legitimate visible arrival '
    '(visible_count > 0) for every authored handoff. This is an analytic screen, not a native '
    'feasibility claim; unsafe sampled headings are reported and compared exactly with the '
    'natively run selected travel profile 7faba0a5 (TRAVEL_PROFILE_HASHES[0]).')


def _arrival_summary(report):
    transitions = report['transitions']
    return {'transitions': len(transitions),
        'min_visible_count': min(r['visible_count'] for r in transitions),
        'zero_visible_transitions': [[r['from'], r['to']] for r in transitions if r['visible_count'] == 0],
        'max_unsafe_fraction': max(r['unsafe_count']/r['tested_count'] for r in transitions),
        'total_unsafe_count': sum(r['unsafe_count'] for r in transitions),
        'total_tested_count': sum(r['tested_count'] for r in transitions)}


def symbolic_commitments(case, histories):
    """Evaluator-only symbolic probe: which route each selector commits to at the decision tick.

    Teleports between authored landmarks with open passages and the scheduled cue token; no
    physics, policy or fresh post-event passage sample. Not a native prediction.
    """
    from palimpsest import memory_decision as decision, memory_decision_world as world
    circles = [[*xy, .4] for xy in world.PROFILE['obstacles']]
    schedule = arm_schedule(case)
    def scene(token):
        return {'cues': [{'id': case['cue_id'], 'xy': case['cue_xy'], 'state': token}],
            'landmarks': [{'id': i, 'xy': xy} for i, xy in case['landmarks'].items()],
            'passages': [{'subject_id': f['subject_id'], 'inspection_landmark_id': f['inspection_landmark_id'],
                          'passability': 'open'} for f in case['facts']],
            'common_goal_id': case['common_goal_id']}
    result = {}
    for condition in CONDITIONS:
        state, tick, position, yaw = decision.initialize(case), 0, list(case['start_pose'][:2]), 0.
        def advance(state, token):
            packet = decision.capture_symbolic(scene(token), [*position, yaw], circles,
                                               episode_id='episode-0', tick=tick)
            return decision.advance_memory(state, packet)[0]
        for _ in range(40):
            supervisor = state['supervisor']
            if supervisor['phase'] == 'await_decision':
                break
            xy = case['landmarks'][supervisor['waypoint_ids'][supervisor['waypoint_index']]]
            if xy != position:
                yaw = math.atan2(xy[1]-position[1], xy[0]-position[0])
                position = list(xy)
            state = advance(state, 0)
            tick += 1
        if state['supervisor']['phase'] != 'await_decision':
            raise ValueError('Symbolic acquisition did not reach await_decision')
        state = decision.configure_selector(state, selector_for(condition, histories), u_for(condition, histories))
        state = decision.arm(state, tick)
        for offset in range(schedule['decision_offset']+1):
            state = advance(state, int(case['event_enabled'] and offset >= schedule['event_offset']))
            tick += 1
        route = next(r for r in state['graph']['routes'] if r['route_id'] == state['supervisor']['route_id'])
        result[condition] = {'route_id': route['route_id'], 'subject_id': route['subject_id'],
            'route_cost': route['cost'], 'commits_to_closure_subject': route['subject_id'] == case['closure_subject_id']}
    return result


def screen_rows():
    from palimpsest import memory_decision_world as world
    reference = world.make_case(401, 'local_cue', 'change', profile_sha256=world.TRAVEL_PROFILE_HASHES[0])
    reference_summary = _arrival_summary(world.arrival_analysis(reference, include_routes=True))
    rows = []
    for row in range(world.FAMILY_DESIGN['rows_per_block']):
        kinds = {}
        for kind in KINDS:
            case = world.make_family_case(SPLIT, BLOCK, row, kind)
            geometry = world.geometry_check(case)
            arrival = _arrival_summary(world.arrival_analysis(case, include_routes=True))
            kinds[kind] = {'case_sha256': case['case_sha256'], 'geometry_valid': geometry['valid'],
                'geometry_failures': geometry['failures'], 'arrival': arrival,
                'max_unsafe_fraction_minus_reference': arrival['max_unsafe_fraction']-reference_summary['max_unsafe_fraction'],
                'passes': geometry['valid'] is True and arrival['min_visible_count'] > 0}
        case = world.make_family_case(SPLIT, BLOCK, row, 'change')
        rows.append({'row': row, 'factors': case['factors'], 'geometry': case['geometry'],
            'profile_sha256': case['profile_sha256'], 'arm_schedule': arm_schedule(case),
            'kinds': kinds, 'passes': all(k['passes'] for k in kinds.values())})
    chosen = next(r for r in rows if r['row'] == ROW)
    histories = load_histories(REPO)
    probe = {}
    for spec in family_specs():
        case = family_case(spec)
        probe[spec['kind']] = symbolic_commitments(case, mapped_histories(case['regime'], histories))
    return {'schema': 'memory-m1-row-screen-v1', 'native_work': False, 'criterion': SCREEN_CRITERION,
        'split': SPLIT, 'block': BLOCK, 'preference': 'row 4 (loop radius 1.4 m, schedule +1/+2) if all three kinds pass',
        'reference': {'profile_sha256': world.TRAVEL_PROFILE_HASHES[0], 'case': 'make_case(401, local_cue, change)',
                      'arrival': reference_summary},
        'rows': rows, 'passing_rows': [r['row'] for r in rows if r['passes']],
        'chosen_row': ROW, 'chosen_row_passes': chosen['passes'],
        'chosen_row_disclosure': ('Row 4 shares loop radius 1.4 m, schedule +1/+2 and detour x 0.6 m with the '
            'natively run selected travel case (profile 7faba0a5); it differs in exit x 1.1 m (reference 1.2 m) and '
            'in having detours on both sides with offsets 0.15/0.20 m (reference: one non-preferred detour, '
            'offset 0.25 m). Native family-v3 execution of this case is unvalidated. Row 4 is local_cue, so the '
            'case.regime history mapping (paired_cue) and the schedule-1 (+2/+3) path are exercised only by unit tests.'),
        'history_inputs': {role: list(value) for role, value in HISTORY_INPUTS.items()},
        'symbolic_commitment_probe': probe,
        'symbolic_probe_note': 'Evaluator-only teleporting symbolic supervisor with actual M0 U; not a native prediction.'}


# Parent --------------------------------------------------------------------------------

def make_job(spec, plan, operation, condition=None, source=None, *, cgroup_leaf):
    identifier = uuid.uuid4().hex
    return {'version': JOB_VERSION, 'repo': plan['repo'], 'assets': plan['assets'],
        'history_root': plan['history_root'], 'stage_output': plan['output'], 'phase_root': plan['phase_root'],
        'output': str(Path(plan['output'])/'runs'/identifier), 'run_id': identifier,
        'stage': protocol_mode(plan['protocol_sha256'])['stage'], 'operation': operation,
        'condition': condition, 'spec': spec,
        'case': family_case(spec), 'source_identity': plan['source_identity'],
        'protocol_sha256': plan['protocol_sha256'],
        'snapshot_path': None if source is None else source['snapshot_path'],
        'snapshot_sha256': None if source is None else source['snapshot_sha256'],
        'expected_invariant': None if source is None else source['invariant'],
        'cgroup_leaf': str(cgroup_leaf)}


def worker_command(job):
    return [sys.executable, '-B', str(Path(__file__).resolve()), '--stage', 'worker',
            '--worker', canonical(job).decode()]


def _run_owner_process(command, output, outer, environment, storage):
    from palimpsest.evaluate import bounded_process
    return bounded_process(command, output, outer, environment, log_max_bytes=MiB, storage_budget=storage)


def launch_owner(spec, plan, storage, deadline, cgroups, index, *, operation, condition=None, source=None):
    _, outer = owner_allocation(operation, plan['protocol_sha256'])
    if not admit_time(_now(), deadline, outer, ADMISSION_MARGIN_SECONDS):
        raise TimeoutError('Remaining stage allocation cannot accommodate owner and margin')
    leaf = cgroups.create(index)
    try:
        job = validate_job(make_job(spec, plan, operation, condition, source, cgroup_leaf=leaf))
        output = Path(plan['output'])
        (output/'jobs').mkdir(exist_ok=True)
        write_control(output/'jobs'/(job['run_id']+'.json'), job, storage)
    except BaseException:
        cgroups.collect(leaf)  # No process ever joined; remove the empty leaf before stopping.
        raise
    environment = {**os.environ, 'PYTHONPATH': str(Path(plan['repo'])/'src')+os.pathsep+plan['repo'],
        'OMP_NUM_THREADS': '1', 'MKL_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1',
        'NUMEXPR_NUM_THREADS': '1', 'MUJOCO_GL': 'egl', 'CUDA_VISIBLE_DEVICES': '',
        'PYTHONDONTWRITEBYTECODE': '1'}
    before = children_cpu_seconds()
    try:
        supervised = _run_owner_process(worker_command(job), output/'supervision'/job['run_id'], outer,
                                        environment, storage)
    except BaseException:
        with contextlib.suppress(Exception):
            cgroups.collect(leaf)  # Remove the leaf (killing any member) before stopping.
        raise
    rusage = children_cpu_seconds()-before
    try:
        cpu = cgroups.collect(leaf)
    except Exception as error:  # Keep the supervision record; the audit below then stops the stage.
        cpu = {'leaf': str(leaf), 'drained': False, 'removed': False, 'killed': False,
               'collect_error': {'type': type(error).__name__, 'message': str(error)}}
    cpu['rusage_children_seconds'] = rusage
    result = {'job_id': spec['id']+('/'+condition if condition else ''), 'run': job['output'],
        'run_id': job['run_id'], 'operation': operation, 'condition': condition, 'goal': False,
        'continuation_ticks': 0, 'status': 'failed', 'supervision': supervised, 'cpu': cpu}
    audit_started = time.monotonic()
    try:
        if 'collect_error' in cpu or not cpu['drained'] or not cpu['removed'] or cpu['killed']:
            raise ValueError('Owner cgroup leaf did not drain and remove cleanly')
        owner = read_json(Path(job['output'])/'owner.json')
        if owner.get('cgroup') != cgroup_line(leaf, cgroups.root) or owner.get('run_id') != job['run_id']:
            raise ValueError('Worker did not run inside its own owner cgroup leaf')
        deadline_check(deadline)
        worker_report = read_json(Path(job['output'])/'worker-report.json')
        if operation == 'prefix' and worker_report.get('acquired') is False:
            result.update(audit_prefix_failure(job, supervised, deadline))
        else:
            result.update(audit_run(job, supervised, deadline))
    except Exception as error:
        result['audit_error'] = {'type': type(error).__name__, 'message': str(error)}
        worker_path = Path(job['output'])/'worker-report.json'
        if worker_path.exists():
            try:
                result['failed_worker_report'] = read_json(worker_path)
            except Exception as read_error:
                result['failed_worker_report_error'] = str(read_error)
    result['supervision'], result['cpu'] = supervised, cpu  # Never overwritten by a worker report.
    result['parent_audit_seconds'] = time.monotonic()-audit_started
    return result


def owner_label(operation, kind, condition):
    return kind+'/'+('acquisition' if operation == 'prefix' else condition)


def classify(operation, result):
    """Map one audited owner to scored / acquired / natural failure / infrastructure."""
    if 'audit_error' in result or result.get('raw_audit_pass') is not True:
        return 'infrastructure_failure'
    if operation == 'prefix':
        if result.get('retained_task_failure') is True and result.get('acquired') is False:
            return 'acquisition_task_failure'
        if result.get('acquired') is True and result.get('snapshot_path'):
            return 'acquired'
        return 'infrastructure_failure'
    if type(result.get('capped_ticks')) is not int:
        return 'infrastructure_failure'
    return 'scored'


def compact_owner(index, operation, kind, condition, status, result=None, reason=None):
    result = result or {}
    cpu = result.get('cpu') or {}
    supervision = result.get('supervision') or {}
    outcome = result.get('outcome') or {}
    return {'index': index, 'label': owner_label(operation, kind, condition), 'kind': kind,
        'condition': 'acquisition' if operation == 'prefix' else condition, 'operation': operation,
        'status': status, 'unattempted_reason': reason, 'run_id': result.get('run_id'),
        'audit': (None if status == 'unattempted' else
                  {'raw_audit_pass': result.get('raw_audit_pass') is True and 'audit_error' not in result,
                   'error': result.get('audit_error')}),
        'goal': result.get('goal') if status in ('scored', 'acquired', 'acquisition_task_failure') else None,
        'continuation_ticks': result.get('continuation_ticks') if status == 'scored' else None,
        'capped_ticks': result.get('capped_ticks') if status == 'scored' else None,
        'acquisition_ticks': result.get('acquisition_ticks'), 'total_ticks': result.get('total_ticks'),
        'outcome_reason': outcome.get('reason'), 'outcome_type': outcome.get('type'),
        'retained_task_failure_reason': result.get('retained_task_failure_reason') or result.get('failure_reason'),
        'route_commits': result.get('route_commits'), 'first_commitment_blocked': result.get('first_commitment_blocked'),
        'path_length_m': result.get('path_length'), 'trace_digest': result.get('trace_digest'),
        'post_event_samples': result.get('post_event_samples'),
        'reacquire': result.get('reacquire'), 'escape': result.get('escape'), 'supervisor_failure_reason': result.get('supervisor_failure_reason'),
        'cpu': ({key: cpu.get(key) for key in ('cpu_seconds', 'usage_usec', 'user_usec', 'system_usec',
                 'rusage_children_seconds', 'drained', 'removed', 'killed', 'collect_error')} if cpu else None),
        'wall': ({'owner_seconds': supervision.get('elapsed_seconds'), 'worker_seconds': result.get('wall_seconds'),
                  'supervision_status': supervision.get('status'), 'returncode': supervision.get('returncode'),
                  'parent_audit_seconds': result.get('parent_audit_seconds'),
                  'continuation_wall_seconds': result.get('continuation_wall_seconds')}
                 if supervision else None),
        'per_tick_wall': result.get('tick_timing')}


def run_owners(plan, storage, deadline, cgroups, *, launch=None):
    launch = launch_owner if launch is None else launch
    mode = protocol_mode(plan['protocol_sha256'])
    specs = {spec['kind']: spec for spec in protocol_specs(plan['protocol_sha256'], plan['row'])}
    sources, rows, full, stop = {}, [], [], None
    for index, (operation, kind, condition) in enumerate(mode['order']):
        outer = owner_allocation(operation, plan['protocol_sha256'])[1]
        reason = None
        if stop is not None:
            reason = 'stopped-after-infrastructure-failure: '+stop
        elif operation == 'condition' and kind not in sources:
            reason = 'acquisition-unavailable'
        elif not admit_time(_now(), deadline, outer, ADMISSION_MARGIN_SECONDS):
            reason = 'time-admission'
        if reason is not None:
            rows.append(compact_owner(index, operation, kind, condition, 'unattempted', reason=reason))
            continue
        try:
            result = launch(specs[kind], plan, storage, deadline, cgroups, index,
                            operation=operation, condition=condition, source=sources.get(kind))
        except Exception as error:
            result = {'audit_error': {'type': type(error).__name__, 'message': str(error)}}
        status = classify(operation, result)
        full.append({'index': index, 'label': owner_label(operation, kind, condition), 'status': status, 'result': result})
        rows.append(compact_owner(index, operation, kind, condition, status, result))
        if status == 'infrastructure_failure':
            stop = owner_label(operation, kind, condition)
        elif status == 'acquired':
            sources[kind] = {key: result[key] for key in ('snapshot_path', 'snapshot_sha256', 'invariant')}
    return rows, full, stop


def kind_summary(rows):
    per_kind = {}
    for kind in KINDS:
        cells = {row['condition']: row for row in rows if row['kind'] == kind and row['status'] == 'scored'}
        def diff(a, b, key):
            if a not in cells or b not in cells:
                return None
            left, right = cells[a][key], cells[b][key]
            return (left-right) if key == 'capped_ticks' else int(left)-int(right)
        identical = None
        if 'own' in cells and 'sham' in cells:
            fields = ('goal', 'continuation_ticks', 'path_length_m', 'route_commits', 'post_event_samples')
            identical = (cells['own']['trace_digest'] is not None
                         and cells['own']['trace_digest'] == cells['sham']['trace_digest']
                         and all(cells['own'][k] == cells['sham'][k] for k in fields))
        per_kind[kind] = {'scored_conditions': sorted(cells),
            'capped_ticks': {c: cells[c]['capped_ticks'] for c in cells},
            'goal': {c: cells[c]['goal'] for c in cells},
            'own_minus_no_u': diff('own', 'no-U', 'capped_ticks'),
            'own_minus_swapped': diff('own', 'swapped', 'capped_ticks'),
            'goal_own_minus_no_u': diff('own', 'no-U', 'goal'),
            'goal_own_minus_swapped': diff('own', 'swapped', 'goal'),
            'own_sham_identical': identical}
    return per_kind


def family_contrasts(per_kind):
    result = {}
    for name in ('own_minus_no_u', 'own_minus_swapped', 'goal_own_minus_no_u', 'goal_own_minus_swapped'):
        values = [per_kind[kind][name] for kind in KINDS]
        complete = all(value is not None for value in values)
        result[name] = {'value': sum(values)/len(KINDS) if complete else None, 'complete': complete,
                        'incomplete': not complete, 'kinds_present': [k for k, v in zip(KINDS, values) if v is not None],
                        'weights': {kind: 1/len(KINDS) for kind in KINDS}}
    return result


def pair_audits(full, specs):
    """Pilot pair audit only when all four conditions are scored; records ordered as CONDITIONS."""
    audits = {}
    for spec in specs:
        kind = spec['kind']
        by_condition = {entry['result'].get('condition'): entry['result'] for entry in full
                        if entry['status'] == 'scored' and entry['label'].startswith(kind+'/')}
        if set(by_condition) != set(CONDITIONS):
            audits[kind] = None
            continue
        try:
            audits[kind] = audit_case_pair(spec, [by_condition[c] for c in CONDITIONS])
        except Exception as error:
            audits[kind] = {'error': {'type': type(error).__name__, 'message': str(error)}}
    return audits


def worker_report_hashes(full):
    hashes = {}
    for entry in full:
        run = entry['result'].get('run')
        if run and (Path(run)/'worker-report.json').is_file():
            hashes[entry['label']] = file_hash(Path(run)/'worker-report.json')
    return hashes


def smoke_timing(rows):
    """Pre-declared rule: raise the M1 caps if any measured or projected wall/tick check fails."""
    rule = SMOKE_TIMING_RULE
    acquisition = next((r for r in rows if r['operation'] == 'prefix' and r['wall']
                        and r['status'] == 'acquired'), None)
    condition = next((r for r in rows if r['operation'] == 'condition' and r['status'] == 'scored'
                      and r['wall'] and r['continuation_ticks']), None)
    acquisition_wall = acquisition['wall']['owner_seconds'] if acquisition else None
    acquisition_ticks = acquisition['acquisition_ticks'] if acquisition else None
    per_tick = projected = None
    if condition and condition['wall'].get('continuation_wall_seconds') is not None:
        loop = condition['wall']['continuation_wall_seconds']
        per_tick = loop/condition['continuation_ticks']
        projected = (condition['wall']['owner_seconds']-loop)+900*per_tick
    exceeded = []
    if acquisition_wall is not None and acquisition_wall > rule['acquisition_wall_max_seconds']:
        exceeded.append('acquisition_wall')
    if acquisition_wall is not None and acquisition_wall > rule['acquisition_projected_max_seconds']:
        exceeded.append('acquisition_projected')
    if acquisition_ticks is not None and acquisition_ticks > rule['acquisition_ticks_max']:
        exceeded.append('acquisition_ticks_near_cap')
    if per_tick is not None and per_tick > rule['condition_wall_per_tick_max_seconds']:
        exceeded.append('condition_wall_per_tick')
    if projected is not None and projected > rule['condition_projected_max_seconds']:
        exceeded.append('condition_projected')
    measured = acquisition_wall is not None and acquisition_ticks is not None and per_tick is not None
    return {'rule': rule, 'acquisition_wall_seconds': acquisition_wall, 'acquisition_ticks': acquisition_ticks,
            'condition_wall_per_tick_seconds': per_tick, 'condition_projected_900_tick_seconds': projected,
            'condition_owner_wall_seconds': condition['wall']['owner_seconds'] if condition else None,
            'exceeded': exceeded, 'measured': measured,
            'raise_m1_caps': True if exceeded else (False if measured else None)}


INPUT_FILES = ('scripts/memory_m5_family.py', 'scripts/memory_m4_family.py', 'scripts/memory_m3_family.py', 'scripts/memory_m2_reacquire_family.py', 'scripts/memory_feasibility_family.py',
    'src/palimpsest/memory_decision_reacquire.py', 'src/palimpsest/memory_decision_escape.py', 'scripts/memory_decision_pilot.py',
    'scripts/verify_memory_transfer.py', 'scripts/verify_flynn_memory_transfer.py',
    'scripts/memory_waypoint_study.py', 'scripts/run_research_stage.py',
    HISTORY_INPUTS['own'][0], HISTORY_INPUTS['swapped'][0], PROTOCOL_PLAN, SMOKE_PLAN, ROW_SCREEN,
    'src/palimpsest/engine.py', 'src/palimpsest/memory.py', 'src/palimpsest/memory_decision.py',
    'src/palimpsest/memory_decision_world.py', 'src/palimpsest/memory_task.py',
    'src/palimpsest/snapshots.py', 'src/palimpsest/replay.py', 'src/palimpsest/records.py',
    'src/palimpsest/profiles.py', 'src/palimpsest/evaluate.py', 'src/palimpsest/storage.py', 'uv.lock')


def input_ledger(repo):
    return [{'path': relative, 'sha256': file_hash(Path(repo)/relative)} for relative in INPUT_FILES]


def check_plan_documents(repo, protocol_sha256=PROTOCOL_SHA256, row=None):
    plan = read_json(Path(repo)/PROTOCOL_PLAN, 4*MiB)
    screen = read_json(Path(repo)/ROW_SCREEN, 16*MiB)
    if plan.get('code_protocol_sha256') != PROTOCOL_SHA256 or plan.get('rows') != list(ROWS):
        raise ValueError('Protocol document does not bind this code protocol/rows')
    if screen.get('block') != BLOCK or screen.get('split') != SPLIT:
        raise ValueError('Row screen is not the committed screen of this block')
    if row not in ROWS or row not in screen.get('passing_rows', []):
        raise ValueError('Row is not admitted by memory-M5 and the committed row screen')
    if protocol_mode(protocol_sha256)['name'] == 'smoke':
        smoke = read_json(Path(repo)/SMOKE_PLAN, 4*MiB)
        if (smoke.get('code_protocol_sha256') != SMOKE_PROTOCOL_SHA256
                or smoke.get('base_protocol_sha256') != PROTOCOL_SHA256
                or smoke.get('default_row') != SMOKE_DEFAULT_ROW):
            raise ValueError('Smoke protocol document does not bind this code')
        if row not in screen.get('passing_rows', []):
            raise ValueError('Smoke row does not pass the committed row screen')


def publish_json(path, value):
    """Atomic, no-overwrite: temp file then link (fails if the final name exists)."""
    path = Path(path)
    temporary = path.with_name('.'+path.name+'.'+uuid.uuid4().hex+'.tmp')
    payload = json.dumps(value, indent=2, sort_keys=True, allow_nan=False).encode()+b'\n'
    with temporary.open('xb') as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())
    try:
        os.link(temporary, path)
    finally:
        temporary.unlink()
    descriptor = os.open(path.parent, os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def run_family(repo, assets, output, phase_root, *, cgroups, started=None, launch=None,
               protocol_sha256=PROTOCOL_SHA256, row=None):
    mode = protocol_mode(protocol_sha256)
    row = mode['default_row'] if row is None else row
    specs = protocol_specs(protocol_sha256, row)
    started = _now() if started is None else started
    deadline = started+mode['internal_seconds']
    repo, assets, phase_root = checked_path(repo), checked_path(assets), checked_path(phase_root)
    if repo != REPO:
        raise ValueError('Runner checkout and --repo must match exactly')
    history_root = repo/HISTORY_DIR
    output = safe_output(output, source_paths(repo, assets, history_root))
    if not output.is_relative_to(phase_root) or output == phase_root:
        raise ValueError('Output must be inside the phase root')
    if any(overlaps(phase_root, source) for source in source_paths(repo, assets, history_root)):
        raise ValueError('Phase root overlaps immutable source inputs')
    if shutil.disk_usage(phase_root).free < START_FREE_BYTES:
        raise ValueError('Stage requires at least 10 GiB free at admission')
    check_plan_documents(repo, protocol_sha256, row)
    identity = source_identity(repo, assets)
    load_histories(repo)
    from palimpsest import memory_decision_world as world
    cases = {spec['kind']: family_case(spec) for spec in specs}
    if not all(world.geometry_check(case)['valid'] for case in cases.values()):
        raise ValueError('Family geometry invalid; no native owner')
    inputs = input_ledger(repo)
    plan = {'schema': mode['plan_schema'], 'protocol': mode['protocol'],
        'protocol_sha256': protocol_sha256, 'stage': mode['stage'], 'row': row, 'repo': str(repo), 'assets': str(assets),
        'history_root': str(history_root), 'output': str(output), 'phase_root': str(phase_root),
        'source_identity': identity, 'cases': cases, 'input_hash_ledger': inputs}
    storage = phase_budget(phase_root)
    with storage.lock():
        output.mkdir(parents=False, exist_ok=False)
        write_control(output/'plan.json', {k: v for k, v in plan.items() if k != 'source_identity'}, storage)
        errors = []
        try:
            rows, full, stop = run_owners(plan, storage, deadline, cgroups, launch=launch)
        except Exception as error:  # Defensive: report rather than lose the evidence.
            rows, full, stop = [], [], 'parent'
            errors.append({'type': type(error).__name__, 'message': str(error)})
        (output/'owners').mkdir()
        for entry in full:
            publish_json(output/'owners'/f"{entry['index']:02d}.json", entry)
        per_kind = kind_summary(rows)
        unchanged = None
        try:
            unchanged = source_identity(repo, assets) == identity and input_ledger(repo) == inputs
        except Exception as error:
            errors.append({'type': type(error).__name__, 'message': str(error)})
        owners_cpu = [r['cpu'] for r in rows if r['cpu'] and r['cpu'].get('cpu_seconds') is not None]
        parent = resource.getrusage(resource.RUSAGE_SELF)
        cpu = {'owner_cgroup_seconds': sum(c['cpu_seconds'] for c in owners_cpu),
            'owner_cgroup_user_seconds': sum(c['user_usec'] for c in owners_cpu)/1e6,
            'owner_cgroup_system_seconds': sum(c['system_usec'] for c in owners_cpu)/1e6,
            'owner_rusage_children_seconds': sum(c['rusage_children_seconds'] for c in owners_cpu),
            'parent_rusage_self_seconds': parent.ru_utime+parent.ru_stime}
        cpu['owners_plus_parent_seconds'] = cpu['owner_cgroup_seconds']+cpu['parent_rusage_self_seconds']
        cpu['work_cpu_seconds'] = None
        cpu['reconciliation'] = ('Auditor compares owners_plus_parent_seconds with receipt work_cpu_seconds; '
                                 'the remainder is interpreter start-up before each worker joins its leaf.')
        gates = ([{'kind': kind, 'gate': 'own-sham-identical', 'passed': per_kind[kind]['own_sham_identical']}
                  for kind in KINDS] if mode['name'] == 'family' else [])
        report = {'schema': mode['schema'], 'stage': mode['stage'],
            'label': mode['label'], 'v3_development_phase': False, 'r2_complete': False, 'retries': 0,
            'qualifier': mode['qualifier'], 'protocol': mode['protocol'], 'protocol_sha256': protocol_sha256,
            'family': {'split': SPLIT, 'block': BLOCK, 'row': row,
                       'cases': {kind: case['case_sha256'] for kind, case in cases.items()},
                       'profile_sha256': cases['change']['profile_sha256'],
                       'arm_schedule': arm_schedule(cases['change'])},
            'owners': rows, 'per_kind': per_kind, 'family_contrasts': family_contrasts(per_kind),
            'pair_audits': pair_audits(full, specs), 'gates': gates,
            'failed_gates': [g for g in gates if g['passed'] is False],
            'infrastructure_stop': stop, 'cpu': cpu, 'input_hash_ledger': inputs,
            'source_identity_unchanged': unchanged, 'errors': errors,
            'unattempted': [row['label'] for row in rows if row['status'] == 'unattempted'],
            'owner_worker_report_sha256': worker_report_hashes(full),
            'stage_internal_seconds': mode['internal_seconds'], 'wall_seconds': _now()-started}
        if mode['name'] == 'smoke':
            report['timing_rule'] = smoke_timing(rows)
            report['gates_not_applicable'] = 'the smoke runs no own/sham pair and no null/no-event kind'
        attempted = len(rows)-len(report['unattempted'])
        report['status'] = ('infrastructure-stop' if stop or errors or unchanged is not True else
                            'complete' if attempted == len(mode['order']) else 'partial-unattempted')
        publish_json(output/'report.json', report)
    return report


def main(argv=None):
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--stage', required=True, choices=('family', 'worker', 'screen'))
    for name in ('repo', 'assets', 'output', 'phase-root'):
        parser.add_argument('--'+name, type=Path)
    parser.add_argument('--row', type=int, help='smoke row (default 12; never the memory-M1 row)')
    parser.add_argument('--worker', help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.stage == 'worker':
        if args.worker is None:
            parser.error('Private worker requires its fixed job JSON')
        return worker(json.loads(args.worker))
    if args.worker is not None:
        parser.error('--worker is private to --stage worker')
    if args.stage == 'screen':
        if args.output is None:
            parser.error('--stage screen requires --output')
        publish_json(safe_output(args.output, []), screen_rows())
        return 0
    if any(getattr(args, key) is None for key in ('repo', 'assets', 'output', 'phase_root')):
        parser.error('--stage family/smoke requires --repo --assets --output --phase-root')
    if args.stage == 'family' and args.row not in ROWS:
        parser.error('--stage family requires --row in %s' % (ROWS,))
    protocol_sha256 = SMOKE_PROTOCOL_SHA256 if args.stage == 'smoke' else PROTOCOL_SHA256
    row = (SMOKE_DEFAULT_ROW if args.row is None else args.row) if args.stage == 'smoke' else args.row
    try:
        protocol_specs(protocol_sha256, row)
    except ValueError as error:
        print(json.dumps({'refused': str(error)}), file=sys.stderr)
        return 2
    try:
        cgroups = OwnerCgroups.discover()
    except CgroupUnavailable as error:
        print(json.dumps({'refused': str(error)}), file=sys.stderr)
        return 2
    report = run_family(args.repo, args.assets, args.output, args.phase_root, cgroups=cgroups, started=started,
                        protocol_sha256=protocol_sha256, row=row)
    print(json.dumps({'report': str(Path(args.output)/'report.json'), 'status': report['status'],
                      'family_contrasts': {k: v['value'] for k, v in report['family_contrasts'].items()},
                      'timing_rule': report.get('timing_rule')}))
    return 0 if report['status'] in ('complete', 'partial-unattempted') else 1


if __name__ == '__main__':
    raise SystemExit(main())
