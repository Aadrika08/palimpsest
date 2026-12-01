"""Navigation v5 stage v5-S1: matched-clock training on mode-consistent advice (filter R1), then gate G1.

A thin layer over ``train_male_navigation_v4.py``. Unchanged from v4: the frozen study settings
(the v4 protocol bytes), the 1,440 x 32-row Adam clock and v4 remainder domain, the hash-gated T-f
data child, the model, loss and runtime checks. Changed:

* the augmented roster is the old prefix plus the R1 fragments pinned in the v5-A0 report
  (maximal runs of planner-labelled advice rows; each fragment is its own source with a reset);
* fragments are slices of the parent advice arrays, which the v4 data child has already verified
  against the S0z-pinned manifest; every sliced target must be planner-valued;
* five arms per seed form a pre-registered fix screen: ``old-corpus``; ``augmented-v4`` (v4's augmented
  corpus and clock, the control, which must fail G1 on every seed or the screen is void);
  ``augmented-r1`` (R1 fragments); ``augmented-4x`` (v4 corpus, 4x updates); ``augmented-r1-4x``;
* after each model, gate G1 on recorded-dev 1008-1011 (teacher rows only): heading circular std >= 0.5 x
  the target's and positive finite heading correlation (forward targets there are constant 0.7, so
  velocity is reported only); G1 was calibrated on v4's checkpoints by v5-A0;
* selection: the first of ``CANDIDATES`` (fixed order, least change first) that passes G1 on every
  seed goes to v5-S2; if none does, or the control passes, v5 stops after S1;
* reported only: eval-mode loss by row type.

Runs only inside ``run_research_stage.py``. One attempt; the first fault is retained in
``failure.json``. A G1 miss is a scientific outcome (``gate_G1.passed: false``), not a failure.
Readers admit success only with ``publication.json`` matching ``report.json``.
"""
import argparse
import hashlib
import importlib
import io
import json
import math
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
import train_male_navigation_v4 as v4  # noqa: E402
from palimpsest import male_matched_budget_v4 as budget, male_model  # noqa: E402

PROTOCOL_PATH = 'docs/plans/m7-navigation-v5-mode-consistent-advice-protocol.json'
LANE, STAGE = 'navigation', 'v5-S1'
REPORT_ID, PUBLICATION_ID = 'male-navigation-v5-s1-report-v1', 'male-navigation-v5-s1-publication-v1'
DERIVATION_SCHEMA = 'm7-navigation-v5-schedule-derivation-1'
A0_OUTCOME = 'proceed-to-S1-screen'
ARMS = ('old-corpus', 'augmented-v4', 'augmented-r1', 'augmented-4x', 'augmented-r1-4x')
CONTROL, CANDIDATES = 'augmented-v4', ('augmented-r1', 'augmented-4x', 'augmented-r1-4x')
SCALE = {'old-corpus': 1, 'augmented-v4': 1, 'augmented-r1': 1, 'augmented-4x': 4, 'augmented-r1-4x': 4}
CORPUS = {'old-corpus': 'old', 'augmented-v4': 'v4', 'augmented-r1': 'r1', 'augmented-4x': 'v4', 'augmented-r1-4x': 'r1'}
PLANNER_FORWARD = 0.7
# Heading only: every recorded-dev teacher target has forward exactly 0.7 (no contacts), so velocity spread is undefined.
G1 = {'heading_circular_std_ratio_min': 0.5, 'heading_correlation_min_exclusive': 0.0}
SOURCES = v4.SOURCES + (PROTOCOL_PATH, 'scripts/train_male_navigation_v5.py')
Refusal = v4.Refusal


def source_identity(root=ROOT):
    return {name: v4.sha256_bytes((Path(root) / name).read_bytes()) for name in SOURCES}


def protocol_sha256(root=ROOT):
    return v4.sha256_bytes((Path(root) / PROTOCOL_PATH).read_bytes())


# --------------------------------------------------------------------------- pure derivation

def fragment_sources(a0_report, advice_sources):
    """R1 fragments from the A0 report as exact SourceIdentity rows (episode = start row)."""
    decision = a0_report.get('decision', {})
    if (a0_report.get('schema') != 'm7-navigation-v5-a0-v3' or decision.get('outcome') != A0_OUTCOME or
            decision.get('g1_calibrated') is not True):
        raise Refusal('v5-A0 outcome does not authorise the v5-S1 screen')
    pinned = a0_report.get('r1_fragments')
    if not isinstance(pinned, list) or len(pinned) != len(advice_sources):
        raise Refusal('A0 R1 fragments must cover the 12 advice sources')
    result = []
    for item, parent in zip(pinned, advice_sources, strict=True):
        if (item.get('run_id'), item.get('feature_target_sha256'), item.get('rows')) != \
                (parent.run_id, parent.feature_target_sha256, parent.rows):
            raise Refusal('A0 R1 fragments do not follow the pinned advice roster')
        previous = 0
        for start, stop in item['fragments']:
            if type(start) is not int or type(stop) is not int or not previous <= start < stop <= parent.rows:
                raise Refusal('R1 fragments must be ordered, disjoint and inside their source')
            previous = stop
            result.append((parent, budget.SourceIdentity(parent.run_id, start, parent.feature_target_sha256, stop - start)))
    if not result:
        raise Refusal('R1 leaves no advice rows')
    return tuple(result)


def derive(manifest_raw, manifest_sha256, a0_raw, seeds=budget.SEEDS):
    """v5 schedules: old arm exactly as v4; augmented = old prefix + R1 fragments. Pure, replayable."""
    rosters = budget.admit_rosters(budget.load_manifest(manifest_raw, manifest_sha256))
    a0 = json.loads(a0_raw)
    old = rosters['old-corpus']
    pairs = fragment_sources(a0, rosters['augmented'][len(old):])
    corpora = {'old': old, 'v4': rosters['augmented'], 'r1': old + tuple(source for _, source in pairs)}
    v5_rosters = {**{arm: corpora[CORPUS[arm]] for arm in ARMS}, 'dev': rosters['dev']}
    schedules, arms = {}, {}
    for arm in ARMS:
        sources = v5_rosters[arm]
        presentations = SCALE[arm] * budget.DEFAULT_PRESENTATIONS
        per_seed = {}
        for seed in seeds:
            schedule = budget.build_schedule(sources, seed, presentations)
            schedules[seed, arm] = schedule
            per_seed[str(seed)] = {'schedule_sha256': schedule.sha256, 'fragments': len(schedule.fragments)}
        arms[arm] = {'N': sum(source.rows for source in sources), 'sources': len(sources),
                     'presentations': presentations, 'optimizer_updates': presentations // budget.DEFAULT_ROWS_PER_UPDATE,
                     'seeds': per_seed}
    document = {'schema': DERIVATION_SCHEMA, 'remainder_domain': budget.PROTOCOL_ID,
                'data_manifest_sha256': manifest_sha256, 'a0_report_sha256': v4.sha256_bytes(a0_raw),
                'rows_per_update': budget.DEFAULT_ROWS_PER_UPDATE,
                'arms_order': list(ARMS), 'control': CONTROL, 'candidates': list(CANDIDATES),
                'dev_rows': sum(source.rows for source in rosters['dev']),
                'advice_rows_kept': sum(source.rows for _, source in pairs),
                'advice_rows_total': sum(source.rows for source in rosters['augmented'][len(old):]),
                'arms': arms}
    payload = budget._dumps(document)
    return {'document': document, 'bytes': payload, 'sha256': hashlib.sha256(payload).hexdigest(),
            'v4_rosters': rosters, 'rosters': v5_rosters, 'pairs': pairs, 'schedules': schedules}


def require_planner(targets, numpy):
    if not numpy.allclose(targets[:, 0], PLANNER_FORWARD, atol=1e-6, rtol=0):
        raise Refusal('An R1 fragment contains a non-planner target')


def build_data(v4_data, derivation, numpy):
    """Slice verified parent advice episodes into R1 fragments; refuse any non-planner target."""
    old = v4_data['old-corpus']
    parents = {ep['run_id']: ep for ep in v4_data['augmented']['train'][len(old['train']):]}
    fragments = []
    for parent, source in derivation['pairs']:
        ep = parents[parent.run_id]
        start, stop = source.episode, source.episode + source.rows
        targets = numpy.ascontiguousarray(ep['targets'][start:stop])
        require_planner(targets, numpy)
        fragments.append({'run_id': parent.run_id, 'episode': start,
                          'features': numpy.ascontiguousarray(ep['features'][start:stop]), 'targets': targets})
    corpora = {'old': old, 'v4': v4_data['augmented'],
               'r1': {'train': list(old['train']) + fragments, 'dev': old['dev'], 'held_out': []}}
    return {arm: corpora[CORPUS[arm]] for arm in ARMS}


# --------------------------------------------------------------------------- gate G1

def predict(model, episodes, torch_module):
    """Eval-mode outputs, reset per episode, hidden carried across 32-row windows (as ``evaluate``)."""
    model.eval()
    model.cell.invalidate_caches()
    outputs = []
    with torch_module.no_grad():
        for episode in episodes:
            hidden = model.reset()
            for start in range(0, len(episode['features']), 32):
                inputs = torch_module.from_numpy(episode['features'][start:start + 32]).unsqueeze(1)
                hidden, actions = model(inputs, hidden)
                outputs.append(actions.squeeze(1).detach().cpu().numpy())
    return outputs


def circular_std(angles, numpy):
    r = float(numpy.hypot(numpy.mean(numpy.cos(angles)), numpy.mean(numpy.sin(angles))))
    return math.sqrt(-2.0 * math.log(min(max(r, 1e-12), 1.0)))  # rounding can put r just above 1


def _corr(a, b, numpy):
    if len(a) < 3 or not numpy.std(a) > 0 or not numpy.std(b) > 0:
        return None
    value = float(numpy.corrcoef(a, b)[0, 1])
    return value if math.isfinite(value) else None


def gate_g1(outputs, targets, numpy):
    """Pure: G1 metrics and verdict for one model on recorded-dev rows. Gated on heading only;
    velocity is reported (None where undefined). Every value is finite or None."""
    out, tgt = numpy.asarray(outputs, numpy.float64), numpy.asarray(targets, numpy.float64)
    target_h = circular_std(tgt[:, 1], numpy)
    h_ratio = circular_std(out[:, 1], numpy) / target_h if target_h > 0 else None
    h_corr = _corr(out[:, 1], tgt[:, 1], numpy)
    passed = (h_ratio is not None and h_ratio >= G1['heading_circular_std_ratio_min'] and
              h_corr is not None and h_corr > G1['heading_correlation_min_exclusive'])
    v_std = float(tgt[:, 0].std())
    return {'heading_circular_std_ratio': h_ratio, 'correlation_heading': h_corr,
            'velocity_output_std': float(out[:, 0].std()), 'velocity_target_std': v_std,
            'velocity_mae': float(numpy.abs(out[:, 0] - tgt[:, 0]).mean()),
            'correlation_velocity': _corr(out[:, 0], tgt[:, 0], numpy), 'passed': bool(passed)}


# --------------------------------------------------------------------------- run

def planned_models():
    return tuple((seed, arm) for seed in budget.SEEDS for arm in ARMS)


def settings_for(seed, arm, study):
    """v4's frozen settings for the base arm, with the presentation count scaled for 4x arms."""
    base = v4.fixed_training(seed, 'old-corpus' if arm == 'old-corpus' else 'augmented', study)
    presentations = SCALE[arm] * base['real_row_presentations']
    updates = presentations // base['rows_per_update']
    return {**base, 'arm': arm, 'real_row_presentations': presentations, 'optimizer_updates': updates,
            'selected_optimizer_update': updates}


def select(models):
    """Pure screen verdict from per-model G1 results."""
    passed = {arm: all(m['gate_G1']['passed'] for m in models if m['arm'] == arm) for arm in ARMS}
    control_failed_every_seed = all(not m['gate_G1']['passed'] for m in models if m['arm'] == CONTROL)
    positive_control = passed['old-corpus']
    valid = control_failed_every_seed and positive_control
    selected = next((arm for arm in CANDIDATES if passed[arm]), None) if valid else None
    if not positive_control:
        verdict = 'void-old-corpus-failed-G1'
    elif not control_failed_every_seed:
        verdict = 'void-control-passed-G1'
    elif selected is None:
        verdict = 'no-candidate-passed-G1'
    else:
        verdict = 'selected'
    return {'verdict': verdict, 'selected_arm': selected, 'passed_every_seed': passed,
            'control_failed_every_seed': control_failed_every_seed, 'old_corpus_passed_every_seed': positive_control, 'order': list(CANDIDATES), 'rule': G1}



def check_go(path, protocol_sha, a0_sha, pin_sha, derivation_sha):
    raw = v4.artifacts._read(path, 64 * 1024)
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise Refusal('GO record must be an object')
    expected = {'decision': 'GO', 'lane': LANE, 'stage': STAGE, 'protocol_sha256': protocol_sha,
                'a0_report_sha256': a0_sha, 'corpus_pin_sha256': pin_sha, 'schedule_derivation_sha256': derivation_sha}
    if any(value.get(k) != v for k, v in expected.items()):
        raise Refusal('GO record does not name v5-S1, this protocol, the A0 report, corpus pin and derivation')
    for key in ('granted_by', 'granted_at'):
        if not isinstance(value.get(key), str) or not value[key].strip():
            raise Refusal(f'GO record lacks {key}')
    return v4.sha256_bytes(raw)


def train(args, hooks, study, record, pin_sha, derivation, go_sha, a0_sha):
    started = time.monotonic()
    output = v4.preflight_output(args.output)
    before = source_identity()
    hooks.runtime(study)
    output.mkdir()
    v4._fsync_directory(output.parent)
    report = {'id': REPORT_ID, 'status': 'running-navigation-v5-training', 'training_completed': False,
              'protocol_sha256': protocol_sha256(), 'v4_study_protocol_sha256': v4.PROTOCOL_SHA256,
              'go_sha256': go_sha, 'a0_report_sha256': a0_sha, 'corpus_pin_sha256': pin_sha,
              'schedule_derivation_sha256': derivation['sha256'],
              'models': [{'seed': s, 'arm': a, 'status': 'not_started'} for s, a in planned_models()],
              'files': [], 'held_out_status': 'locked_unopened', 'qualification_claims': []}

    def write(name, payload, maximum=v4.MAX_FILE):
        if sum(p.stat().st_size for p in output.iterdir() if p.is_file()) + len(payload) > v4.OUTPUT_BYTES:
            raise ValueError('v5-S1 output cap exceeded')
        item = v4.write_exclusive(output / name, payload, maximum)
        report['files'].append(item)
        return item

    def check():
        if hooks.rss_bytes() > v4.RSS_BYTES:
            raise MemoryError('v5-S1 RSS cap exceeded')
        if sum(p.stat().st_size for p in output.iterdir() if p.is_file()) > v4.OUTPUT_BYTES:
            raise ValueError('v5-S1 output cap exceeded')

    active = None
    try:
        write('reservation.json', male_model.canonical({'id': 'male-navigation-v5-s1-reservation-v1', 'go_sha256': go_sha,
                                                        'retry_allowed': False, 'qualification_claims': []}), v4.MAX_JSON)
        graph, model_inputs = hooks.admit_model_inputs(study)
        numpy = importlib.import_module('numpy')
        v4_derivation = v4.derive_schedules(record)
        v4_data = v4.load_arrays(hooks.derive_data(record, v4_derivation, output), v4_derivation['rosters'])
        data = build_data(v4_data, derivation, numpy)
        if source_identity() != before:
            raise ValueError('v5-S1 source changed during admission')
        run_protocol = {'stage': STAGE, 'protocol_sha256': protocol_sha256(),
                        'training': {f'{s}:{a}': settings_for(s, a, study) for s, a in planned_models()},
                        'schedule_sha256': {f'{s}:{a}': derivation['schedules'][s, a].sha256 for s, a in planned_models()},
                        'schedule_derivation_sha256': derivation['sha256'], 'a0_report_sha256': a0_sha,
                        'corpus_pin_sha256': pin_sha, 'source_code': before, 'model_inputs': model_inputs,
                        'g1': G1, 'held_out_status': 'locked_unopened', 'qualification_claims': []}
        report['run_protocol_sha256'] = male_model.digest(run_protocol)
        write('protocol.json', male_model.canonical(run_protocol), v4.MAX_JSON)
        write('schedule-derivation.json', derivation['bytes'])
        check()
        torch_module = hooks.load_torch()
        torch_module.set_num_threads(1)
        torch_module.use_deterministic_algorithms(True)
        report['runtime'] = runtime = hooks.runtime(study, torch_module)
        dev_targets = numpy.concatenate([ep['targets'] for ep in data['old-corpus']['dev']])
        groups = {'teacher': data['old-corpus']['train'][:budget.OLD_TEACHER_SOURCES],
                  'recovery': data['old-corpus']['train'][budget.OLD_TEACHER_SOURCES:],
                  'advice_v4': data['augmented-v4']['train'][len(data['old-corpus']['train']):],
                  'advice_r1': data['augmented-r1']['train'][len(data['old-corpus']['train']):]}
        roster = None
        for position, (seed, arm) in enumerate(planned_models()):
            active = position
            schedule = derivation['schedules'][seed, arm]
            settings = run_protocol['training'][f'{seed}:{arm}']
            state, result = v4.fit_terminal(hooks, graph, data[arm], schedule, settings, torch_module,
                                            derivation['document']['dev_rows'], check)
            names = result.pop('trainable_names')
            if (result['optimizer_updates'], result['real_row_presentations']) != \
                    (settings['optimizer_updates'], settings['real_row_presentations']):
                raise ValueError('Completed model differs from its declared budget')
            if roster is not None and names != roster:
                raise ValueError('Trainable parameter roster differs between models')
            roster = names
            if source_identity() != before:
                raise ValueError('v5-S1 source changed during training')
            model = hooks.make_model(graph, seed)
            model.load_state_dict(state)
            outputs = numpy.concatenate(predict(model, data[arm]['dev'], torch_module))
            g1 = gate_g1(outputs, dev_targets, numpy)
            row_type_loss = {name: hooks.evaluate(model, eps, math.inf, {'window': 32, 'training_seed': seed})['loss']
                             for name, eps in groups.items() if eps}
            buffer = io.BytesIO()
            torch_module.save({'format': v4.CHECKPOINT_FORMAT, 'protocol_sha256': report['run_protocol_sha256'],
                               'graph_sha256': male_model.digest(graph), 'ordered_ids_sha256': graph['ordered_ids_sha256'],
                               'state_dict': state}, buffer)
            checkpoint = write(f'seed-{seed}-{arm}.pt', buffer.getvalue())
            report['models'][position] = {'seed': seed, 'arm': arm, 'status': 'completed', **result, 'gate_G1': g1,
                                          'row_type_eval_loss': row_type_loss, 'schedule_sha256': schedule.sha256,
                                          'checkpoint': checkpoint}
            check()
            active = None
        if hooks.runtime(study, torch_module) != runtime or source_identity() != before:
            raise ValueError('Runtime or source changed before publication')
        report.update(status='completed-navigation-v5-training', training_completed=True,
                      screen=select(report['models']),
                      wall_seconds_before_publication=time.monotonic() - started)
        if (output / 'failure.json').exists() or (output / 'report.json').exists():
            raise FileExistsError('Fresh failure-free v5-S1 publication paths required')
        if [(m['seed'], m['arm'], m['status']) for m in report['models']] != [(s, a, 'completed') for s, a in planned_models()]:
            raise ValueError('Only a complete fifteen-model report is publishable')
        payload = male_model.canonical(report)
        v4.write_exclusive(output / 'report.pending', payload, v4.MAX_JSON)
        os.replace(output / 'report.pending', output / 'report.json')
        v4._fsync_directory(output)
        report['receipt'] = receipt = {'id': PUBLICATION_ID, 'status': 'durably-published', 'protocol_sha256': protocol_sha256(),
                                       'report_sha256': v4.sha256_bytes(payload), 'report_size_bytes': len(payload),
                                       'qualification_claims': []}
        v4.write_exclusive(output / 'publication.json', male_model.canonical(receipt), v4.MAX_JSON)
        return report
    except BaseException as error:
        if active is not None:
            report['models'][active] = {**report['models'][active], 'status': 'failed'}
        report.update(status='failed-navigation-v5-training', error={'type': type(error).__name__, 'message': str(error)[:1024]})
        try:
            v4.write_exclusive(output / 'failure.json', male_model.canonical(report), v4.MAX_JSON)
        except BaseException as diagnostic:
            error.add_note('Failure retention also failed: ' + str(diagnostic)[:256])
        raise


def main(argv=None, hooks=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--go', type=Path)
    parser.add_argument('--corpus-pin', type=Path, required=True)
    parser.add_argument('--a0-report', type=Path, required=True)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--graph', type=Path, default=ROOT / 'data/assets/flynn/male-reduced-v1/source-graph.json')
    parser.add_argument('--graph-manifest', type=Path, default=ROOT / 'data/manifests/malecns-reduced-neighborhood-v1.json')
    parser.add_argument('--cell-source', type=Path, default=ROOT / 'upstream/fly-gym/models/connectome_rnn_model.py')
    args = parser.parse_args(argv)
    hooks = v4.Hooks(args) if hooks is None else hooks
    hooks.args = args
    try:
        study = v4.protocol()
        record, pin_sha = v4.read_corpus_pin(args.corpus_pin)
        a0_raw = args.a0_report.read_bytes()
        item = record['data_manifest']
        derivation = derive(v4._pinned_bytes(item, v4.MAX_JSON), item['sha256'], a0_raw)
        plan = {'mode': 'plan-only', 'stage': STAGE, 'protocol_sha256': protocol_sha256(),
                'a0_report_sha256': v4.sha256_bytes(a0_raw), 'corpus_pin_sha256': pin_sha,
                'schedule_derivation_sha256': derivation['sha256'], 'schedule_derivation': derivation['document']}
        if args.go is None:
            print(json.dumps(plan, sort_keys=True, indent=1))
            return 0
        go_sha = check_go(args.go, plan['protocol_sha256'], plan['a0_report_sha256'], pin_sha, derivation['sha256'])
        if args.output is None:
            raise Refusal('--go requires a fresh --output directory')
        if not hooks.inside_stage():
            raise Refusal('v5-S1 runs only inside a run_research_stage.py census unit')
    except (Refusal, OSError, ValueError, KeyError) as error:
        print(json.dumps({'status': 'refused', 'stage': STAGE, 'reason': f'{type(error).__name__}: {error}'}))
        return 2
    report = train(args, hooks, study, record, pin_sha, derivation, go_sha, plan['a0_report_sha256'])
    print(json.dumps({'status': report['status'], 'stage': STAGE, 'screen': report['screen']['verdict'],
                      'selected_arm': report['screen']['selected_arm']}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
