"""Navigation v10 stage v10-S1: is the heading collapse set by the initialisation seed or the data-order seed?

A characterisation stage (no gate, no fresh scenes). A copy of ``train_male_navigation_v9.py`` with declared edits:
* every arm fixes (corpus, init seed, schedule seed): the model initialisation uses ``init`` and the matched-clock
  schedule (remainder starts) uses ``sched``; the v4 clock, lr 1e-3, cap 1 and ReLU readout are unchanged;
* arms: the 3x3 factorial of init x sched over {10,11,12} on the v4 augmented corpus (``aug-i{i}-s{j}``; the
  diagonal replays v4 exactly), plus diagonal seeds 13..22 on the augmented corpus and 11..22 on the old corpus
  (``old-corpus`` = old i10/s10 replays v4); 32 models, one schedule slot (seed 0) in the report;
* outputs per model: G1 metrics (v5 gate_g1, unchanged), readout never-positive fractions, init and sched seeds.
The pre-registered analyses (init vs sched decomposition; collapse rates) are computed by the independent audit
from the report, as the v10 protocol defines.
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

PROTOCOL_PATH = 'docs/plans/m7-navigation-v10-seed-decomposition-protocol.json'
LANE, STAGE = 'navigation', 'v10-S1'
REPORT_ID, PUBLICATION_ID = 'male-navigation-v10-s1-report-v1', 'male-navigation-v10-s1-publication-v1'
DERIVATION_SCHEMA = 'm7-navigation-v10-schedule-derivation-1'
A0_OUTCOME = 'proceed-to-S1-screen'
FACTORIAL = tuple((i, j) for i in (10, 11, 12) for j in (10, 11, 12))
EXTRA_AUG, EXTRA_OLD = tuple(range(13, 23)), tuple(range(11, 23))
SEEDMAP = {'old-corpus': (10, 10), 'augmented-v4': (10, 10),
           **{f'aug-i{i}-s{j}': (i, j) for i, j in FACTORIAL if (i, j) != (10, 10)},
           **{f'aug-i{k}-s{k}': (k, k) for k in EXTRA_AUG}, **{f'old-i{k}-s{k}': (k, k) for k in EXTRA_OLD}}
ARMS = tuple(SEEDMAP)
CONTROL, CANDIDATES = 'augmented-v4', ()
DOSE = {arm: 0 if arm.startswith('old') else 12 for arm in ARMS}
SCALE = {arm: 1 for arm in ARMS}
CORPUS = {arm: f'd{DOSE[arm]}' for arm in ARMS}
KNOBS = {arm: {'readout_activation': 'relu'} for arm in ARMS}
SLOT_SEEDS = (0,)
HEADING_CLIP = {}
LEAKY_FORMAT = 'palimpsest-male-reduced-leaky0.01-v1'
PLANNER_FORWARD = 0.7
# Heading only: every recorded-dev teacher target has forward exactly 0.7 (no contacts), so velocity spread is undefined.
G1 = {'heading_circular_std_ratio_min': 0.5, 'heading_correlation_min_exclusive': 0.0}
SOURCES = v4.SOURCES + (PROTOCOL_PATH, 'scripts/train_male_navigation_v10.py')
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
        raise Refusal('v5-A0 outcome does not authorise the v10-S1 screen')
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


def derive(manifest_raw, manifest_sha256, a0_raw, seeds=SLOT_SEEDS):
    """v5 schedules: old arm exactly as v4; augmented = old prefix + R1 fragments. Pure, replayable."""
    rosters = budget.admit_rosters(budget.load_manifest(manifest_raw, manifest_sha256))
    a0 = json.loads(a0_raw)
    old = rosters['old-corpus']
    pairs = fragment_sources(a0, rosters['augmented'][len(old):])
    advice = rosters['augmented'][len(old):]
    corpora = {f'd{k}': old + tuple(advice[:k]) for k in (0, 3, 6, 12)}
    if corpora['d12'] != rosters['augmented']:
        raise Refusal('Dose 12 must be the exact v4 augmented roster')
    v5_rosters = {**{arm: corpora[CORPUS[arm]] for arm in ARMS}, 'dev': rosters['dev']}
    schedules, arms = {}, {}
    for arm in ARMS:
        sources = v5_rosters[arm]
        presentations = SCALE[arm] * budget.DEFAULT_PRESENTATIONS
        per_seed = {}
        for seed in seeds:
            schedule = budget.build_schedule(sources, SEEDMAP[arm][1], presentations)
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
    full = v4_data['augmented']['train']
    corpora = {'d0': old, 'd12': v4_data['augmented'],
               **{f'd{k}': {'train': list(full[:len(old['train']) + k]), 'dev': old['dev'], 'held_out': []} for k in (3, 6)}}
    del fragments  # R1 slices are built (and checked) only to keep the pinned A0 plumbing exercised; unused in v10
    data = {arm: corpora[CORPUS[arm]] for arm in ARMS}
    for arm, bound in HEADING_CLIP.items():
        data[arm] = clip_advice_heading(data[arm], len(old['train']), bound, numpy)
    return data


def clip_advice_heading(arm_data, n_old, bound, numpy):
    """Copy of the arm with every advice row's heading target clipped to [-bound, bound]; nothing else changes."""
    train = list(arm_data['train'][:n_old])
    for ep in arm_data['train'][n_old:]:
        targets = numpy.array(ep['targets'], dtype=numpy.float32, copy=True)
        targets[:, 1] = numpy.clip(targets[:, 1], -bound, bound)
        train.append({**ep, 'targets': numpy.ascontiguousarray(targets)})
    return {'train': train, 'dev': arm_data['dev'], 'held_out': []}


def apply_activation(model, activation, torch_module):
    """Readout-head activation as a declared model property: 'relu' (as built) or 'leaky0.01' (both ReLUs)."""
    head = model.cell.readout_head
    if not (isinstance(head[1], torch_module.nn.ReLU) and isinstance(head[3], torch_module.nn.ReLU)):
        raise ValueError('Readout head layout differs from the pinned cell')
    if activation == 'leaky0.01':
        head[1] = torch_module.nn.LeakyReLU(0.01)
        head[3] = torch_module.nn.LeakyReLU(0.01)
    elif activation != 'relu':
        raise ValueError('Unknown readout activation')
    return model


def readout_negative_fractions(model, episodes, torch_module):
    """Report-only: fraction of readout units whose pre-activation is <= 0 on every row (layers 1 and 2)."""
    head = model.cell.readout_head
    seen = {0: [], 2: []}
    hooks = [head[i].register_forward_hook(lambda m, a, o, i=i: seen[i].append(o.detach().reshape(-1, o.shape[-1])))
             for i in (0, 2)]
    model.eval()
    model.cell.invalidate_caches()
    kept = {0: [], 2: []}
    try:
        with torch_module.no_grad():
            for episode in episodes:
                hidden = model.reset()
                for start in range(0, len(episode['features']), 32):
                    inputs = torch_module.from_numpy(episode['features'][start:start + 32]).unsqueeze(1)
                    marks = {i: len(seen[i]) for i in seen}
                    hidden, _ = model(inputs, hidden)
                    for i in seen:  # the cell calls the readout on the last step, then on the whole sequence
                        calls = seen[i][marks[i]:]
                        if len(calls) != 2 or len(calls[-1]) != inputs.shape[0]:
                            raise ValueError('unexpected readout call pattern')
                        kept[i].append(calls[-1])
    finally:
        for h in hooks:
            h.remove()
    out = {}
    for i, name in ((0, 'layer1'), (2, 'layer2')):
        pre = torch_module.cat(kept[i])
        out[f'{name}_never_positive'] = float((pre <= 0).all(dim=0).float().mean())
    return out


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




# --------------------------------------------------------------------------- v4 copies with the gradient cap as a setting

def run_update_units(model, optimizer, data, schedule, torch_module, loss_function,
                     resource_check, gradient_norm_cap):
    """Execute an admitted schedule: one zero_grad/backward/clip/step per 32-row unit."""
    parameters = [parameter for parameter in model.parameters() if parameter.requires_grad]
    if not parameters:
        raise ValueError('Matched trainer requires trainable parameters')
    model.train()
    if hasattr(model, 'cell'):
        model.cell.invalidate_caches()
    total, count = 0., 0
    carried = {}
    for unit in schedule.updates:
        resource_check()
        if unit.rows != schedule.rows_per_update:
            raise ValueError('Optimizer unit does not contain the exact real-row budget')
        optimizer.zero_grad(set_to_none=True)
        summed = None
        for index, fragment in enumerate(unit.fragments):
            episode = data['train'][fragment.source_index]
            if fragment.reset_before:
                hidden = model.reset()
            else:
                previous = carried.get(fragment.source_index)
                if index != 0 or previous is None or previous[0] != fragment.start:
                    raise ValueError('Hidden continuation does not match the admitted fragment')
                hidden = previous[1].detach()
            inputs = torch_module.from_numpy(
                episode['features'][fragment.start:fragment.stop]).unsqueeze(1)
            targets = torch_module.from_numpy(
                episode['targets'][fragment.start:fragment.stop]).unsqueeze(1)
            hidden, actions = model(inputs, hidden)
            values = loss_function(actions, targets)
            if values.numel() != fragment.rows or not torch_module.isfinite(values).all():
                raise ValueError('Nonfinite or wrong-count fragment loss')
            part = values.sum()
            summed = part if summed is None else summed + part
            total += float(values.detach().sum())
            count += values.numel()
            carried[fragment.source_index] = (fragment.stop, hidden)
        loss = summed / schedule.rows_per_update
        if not torch_module.isfinite(loss).all():
            raise ValueError('Nonfinite matched-update loss')
        loss.backward()
        torch_module.nn.utils.clip_grad_norm_(parameters, gradient_norm_cap, error_if_nonfinite=True)
        optimizer.step()
        if any(not torch_module.isfinite(parameter).all() for parameter in parameters):
            raise ValueError('Nonfinite male parameters after optimizer step')
    resource_check()
    if count != schedule.presentations or len(schedule.updates) * schedule.rows_per_update != count:
        raise ValueError('Executed matched budget differs from admitted schedule')
    if not math.isfinite(total) or total < 0:
        raise ValueError('Accumulated matched training loss is invalid')
    return {'optimizer_updates': len(schedule.updates), 'real_row_presentations': count,
            'train_loss': total / count}


def fit_terminal(hooks, graph, data, schedule, settings, torch_module, dev_rows, resource_check):
    model = apply_activation(hooks.make_model(graph, settings['training_seed']), settings['readout_activation'], torch_module)
    parameters = [parameter for parameter in model.parameters() if parameter.requires_grad]
    optimizer = torch_module.optim.Adam(parameters, lr=settings['learning_rate'])
    result = run_update_units(model, optimizer, data, schedule, torch_module, hooks.loss_for,
                              resource_check, settings['gradient_norm_cap'])
    terminal_state = {name: value.detach().cpu().clone() for name, value in model.state_dict().items()}
    result.update(selected_optimizer_update=len(schedule.updates),
                  selected_real_row_presentations=schedule.presentations,
                  selection='terminal-only-before-recorded-development',
                  trainable_parameters=sum(parameter.numel() for parameter in parameters),
                  trainable_names=[name for name, parameter in model.named_parameters()
                                   if parameter.requires_grad])
    development = hooks.evaluate(model, data['dev'], math.inf,
                                 {'window': 32, 'training_seed': settings['training_seed']})
    if (type(development.get('ticks')) is not int or development['ticks'] != dev_rows or
            any(type(development.get(key)) not in (int, float) or
                not math.isfinite(development[key]) or development[key] < 0
                for key in ('loss', 'velocity_mae', 'wrapped_heading_mae_radians'))):
        raise ValueError('Terminal recorded-development metrics differ')
    result['recorded_development'] = development
    return terminal_state, result


# --------------------------------------------------------------------------- run

def planned_models():
    return tuple((seed, arm) for seed in SLOT_SEEDS for arm in ARMS)


def settings_for(seed, arm, study):
    """v4's frozen settings (lr 1e-3, cap 1, 1,440 x 32) plus the declared readout activation."""
    base = v4.fixed_training(10, 'old-corpus' if DOSE[arm] == 0 else 'augmented', study)
    presentations = SCALE[arm] * base['real_row_presentations']
    updates = presentations // base['rows_per_update']
    return {**base, 'arm': arm, 'real_row_presentations': presentations, 'optimizer_updates': updates,
            'selected_optimizer_update': updates, **KNOBS[arm],
            'training_seed': SEEDMAP[arm][0], 'init_seed': SEEDMAP[arm][0], 'schedule_seed': SEEDMAP[arm][1]}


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
        raise Refusal('GO record does not name v10-S1, this protocol, the A0 report, corpus pin and derivation')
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
    report = {'id': REPORT_ID, 'status': 'running-navigation-v10-training', 'training_completed': False,
              'protocol_sha256': protocol_sha256(), 'v4_study_protocol_sha256': v4.PROTOCOL_SHA256,
              'go_sha256': go_sha, 'a0_report_sha256': a0_sha, 'corpus_pin_sha256': pin_sha,
              'schedule_derivation_sha256': derivation['sha256'],
              'models': [{'seed': s, 'arm': a, 'status': 'not_started'} for s, a in planned_models()],
              'files': [], 'held_out_status': 'locked_unopened', 'qualification_claims': []}

    def write(name, payload, maximum=v4.MAX_FILE):
        if sum(p.stat().st_size for p in output.iterdir() if p.is_file()) + len(payload) > v4.OUTPUT_BYTES:
            raise ValueError('v10-S1 output cap exceeded')
        item = v4.write_exclusive(output / name, payload, maximum)
        report['files'].append(item)
        return item

    def check():
        if hooks.rss_bytes() > v4.RSS_BYTES:
            raise MemoryError('v10-S1 RSS cap exceeded')
        if sum(p.stat().st_size for p in output.iterdir() if p.is_file()) > v4.OUTPUT_BYTES:
            raise ValueError('v10-S1 output cap exceeded')

    active = None
    try:
        write('reservation.json', male_model.canonical({'id': 'male-navigation-v10-s1-reservation-v1', 'go_sha256': go_sha,
                                                        'retry_allowed': False, 'qualification_claims': []}), v4.MAX_JSON)
        graph, model_inputs = hooks.admit_model_inputs(study)
        numpy = importlib.import_module('numpy')
        v4_derivation = v4.derive_schedules(record)
        v4_data = v4.load_arrays(hooks.derive_data(record, v4_derivation, output), v4_derivation['rosters'])
        data = build_data(v4_data, derivation, numpy)
        if source_identity() != before:
            raise ValueError('v10-S1 source changed during admission')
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
                  'advice_v4': data['augmented-v4']['train'][len(data['old-corpus']['train']):]}
        roster = None
        for position, (seed, arm) in enumerate(planned_models()):
            active = position
            schedule = derivation['schedules'][seed, arm]
            settings = run_protocol['training'][f'{seed}:{arm}']
            state, result = fit_terminal(hooks, graph, data[arm], schedule, settings, torch_module,
                                            derivation['document']['dev_rows'], check)
            names = result.pop('trainable_names')
            if (result['optimizer_updates'], result['real_row_presentations']) != \
                    (settings['optimizer_updates'], settings['real_row_presentations']):
                raise ValueError('Completed model differs from its declared budget')
            if roster is not None and names != roster:
                raise ValueError('Trainable parameter roster differs between models')
            roster = names
            if source_identity() != before:
                raise ValueError('v10-S1 source changed during training')
            model = apply_activation(hooks.make_model(graph, settings['training_seed']), settings['readout_activation'], torch_module)
            model.load_state_dict(state)
            outputs = numpy.concatenate(predict(model, data[arm]['dev'], torch_module))
            g1 = gate_g1(outputs, dev_targets, numpy)
            readout = readout_negative_fractions(model, data[arm]['dev'], torch_module)
            row_type_loss = {name: hooks.evaluate(model, eps, math.inf, {'window': 32, 'training_seed': seed})['loss']
                             for name, eps in groups.items() if eps}
            buffer = io.BytesIO()
            fmt = LEAKY_FORMAT if settings['readout_activation'] == 'leaky0.01' else v4.CHECKPOINT_FORMAT
            torch_module.save({'format': fmt, 'protocol_sha256': report['run_protocol_sha256'],
                               'graph_sha256': male_model.digest(graph), 'ordered_ids_sha256': graph['ordered_ids_sha256'],
                               'state_dict': state}, buffer)
            checkpoint = write(f'seed-{seed}-{arm}.pt', buffer.getvalue())
            report['models'][position] = {'seed': seed, 'arm': arm, 'status': 'completed', **result, 'gate_G1': g1,
                                          'row_type_eval_loss': row_type_loss, 'readout_never_positive': readout,
                                          'readout_activation': settings['readout_activation'], 'advice_dose': DOSE[arm],
                                          'init_seed': SEEDMAP[arm][0], 'schedule_seed': SEEDMAP[arm][1],
                                          'schedule_sha256': schedule.sha256,
                                          'checkpoint': checkpoint}
            check()
            active = None
        if hooks.runtime(study, torch_module) != runtime or source_identity() != before:
            raise ValueError('Runtime or source changed before publication')
        report.update(status='completed-navigation-v10-training', training_completed=True,
                      screen=select(report['models']),
                      wall_seconds_before_publication=time.monotonic() - started)
        if (output / 'failure.json').exists() or (output / 'report.json').exists():
            raise FileExistsError('Fresh failure-free v10-S1 publication paths required')
        if [(m['seed'], m['arm'], m['status']) for m in report['models']] != [(s, a, 'completed') for s, a in planned_models()]:
            raise ValueError('Only a complete thirty-two-model report is publishable')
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
        report.update(status='failed-navigation-v10-training', error={'type': type(error).__name__, 'message': str(error)[:1024]})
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
            raise Refusal('v10-S1 runs only inside a run_research_stage.py census unit')
    except (Refusal, OSError, ValueError, KeyError) as error:
        print(json.dumps({'status': 'refused', 'stage': STAGE, 'reason': f'{type(error).__name__}: {error}'}))
        return 2
    report = train(args, hooks, study, record, pin_sha, derivation, go_sha, plan['a0_report_sha256'])
    print(json.dumps({'status': report['status'], 'stage': STAGE, 'screen': report['screen']['verdict'],
                      'selected_arm': report['screen']['selected_arm']}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
