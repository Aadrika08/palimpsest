"""memory-decision-v2-reacquire-escape-v1: the memory-M2 reacquire runtime plus one declared edit (memory-M5).

src/palimpsest/memory_decision.py and src/palimpsest/memory_decision_reacquire.py are untouched (their sha256 are
pinned below). Everything is imported from the reacquire variant except _advance_memory_core, which is a verbatim
copy of it with one hunk: the reacquire branch (target not visible) gains an exit-orbit escape.

The escape fires when the current target has just been lost abeam late in its leg: the controller's own decision on
the previous tick was a bridge to this same target at |bearing| >= ESCAPE_LOST_BEARING_RAD, and the leg is at least
ESCAPE_MIN_LEG_TICKS old (tick - waypoint_started_tick). It then commands straight ahead for ESCAPE_TICKS ticks,
recording memory_escape audit entries, and afterwards turns hard on the side the target was lost, as memory_reacquire.

Diagnosis (memory-M4/M4b raw records): a sustained hard reacquire turn has a radius of about 0.37 m, outside the
0.35 m arrival disk, so a target lost abeam can be circled until the 300-tick waypoint deadline. Going straight for
about one turn radius (15 ticks at about 0.025 m/tick) moves the turn circle's centre onto the target.

The rule reads only the controller's own previous decisions (state['last_decisions']), its own leg clock
(supervisor waypoint_started_tick) and the current packet; never pose, geometry or condition. When the trigger never
fires, every command equals memory_decision_reacquire's. tests/test_memory_decision_escape.py checks the copy.

Edge cases (none occurs in the 18 owners the memory-M5 screen names): if the target changes during an escape (an
arrival), the next decision belongs to the new target and the memory-M2 side rule applies, turning left after a
straight command; the trigger is not restricted to a phase, so an escape can start in any non-terminal phase.
"""
import copy
import math

from . import memory, memory_task
from .memory_decision_reacquire import *  # noqa: F401,F403  (public API unchanged)
from .memory_decision_reacquire import _validate_packet, _chain, _choose, _fail, _transition, REACQUIRE_BEARING_RAD

RUNTIME = 'v2-reacquire-escape-v1'
REACQUIRE_SHA256 = '55d4cdf5e4e1e2860e910d35188ceee9e31ac23bbc20f235852dd1efb50eaa0a'
ESCAPE_LOST_BEARING_RAD = math.radians(70)
ESCAPE_MIN_LEG_TICKS = 125
ESCAPE_TICKS = 15
OLD_HUNK = "        if target not in landmarks:\n            # DECLARED EDIT (memory-M2): search turn instead of CueUnavailable, on the side of the last emitted bearing.\n            side=-1. if cursor is not None and cursor['bearing'][1]<0 else 1.\n            bearing=[math.cos(side*REACQUIRE_BEARING_RAD),math.sin(side*REACQUIRE_BEARING_RAD)]\n            audit.append({'kind':'memory_reacquire','tick':tick,'landmark_id':target,'bearing':bearing.copy(),'phase':sup['phase']})\n"
NEW_HUNK = "        if target not in landmarks:\n            # DECLARED EDIT (memory-M2): search turn instead of CueUnavailable, on the side of the last emitted bearing.\n            # DECLARED EDIT (memory-M5): exit-orbit escape; reads only own previous decisions and own leg clock.\n            prev=next((d for d in reversed(state['last_decisions']) if d['kind'] in ('memory_bridge','memory_reacquire','memory_escape')),None)\n            fresh=prev is not None and prev['tick']==tick-1 and prev['landmark_id']==target\n            lost=fresh and prev['kind']=='memory_bridge' and abs(math.atan2(prev['bearing'][1],prev['bearing'][0]))>=ESCAPE_LOST_BEARING_RAD and tick-sup['waypoint_started_tick']>=ESCAPE_MIN_LEG_TICKS\n            escaping=fresh and prev['kind']=='memory_escape'\n            if lost or escaping and tick<prev['started_tick']+ESCAPE_TICKS:\n                side=(-1. if prev['bearing'][1]<0 else 1.) if lost else prev['side']\n                bearing=[1.,0.]\n                audit.append({'kind':'memory_escape','tick':tick,'landmark_id':target,'bearing':bearing.copy(),'phase':sup['phase'],'started_tick':tick if lost else prev['started_tick'],'side':side})\n            else:\n                side=prev['side'] if escaping else -1. if cursor is not None and cursor['bearing'][1]<0 else 1.\n                bearing=[math.cos(side*REACQUIRE_BEARING_RAD),math.sin(side*REACQUIRE_BEARING_RAD)]\n                audit.append({'kind':'memory_reacquire','tick':tick,'landmark_id':target,'bearing':bearing.copy(),'phase':sup['phase']})\n"


def advance_memory(state,packet):
    state=validate_state(state)
    _validate_packet(packet,state)
    return _advance_memory_core(state,packet)


def _advance_memory_core(state,packet,terminal=None):
    # This worker receives only detached validated inputs from the two fixed
    # entry points. No supplied callable or interchangeable observer is accepted.
    if terminal is not None:
        from .memory_transition_vnext import _TransitionBuilder
        if type(terminal) is not _TransitionBuilder or state['version'] != 4:
            raise ValueError('Invalid fixed terminal worker')
    tick,digest=packet['tick'],memory.sha256(packet)
    cursor=state['cursor']
    if cursor is not None and tick==cursor['tick']:
        if digest!=cursor['packet_sha256']:
            raise ValueError('Packet boundary reused with different content')
        return state,cursor['bearing'].copy(),[]
    if tick!=(0 if cursor is None else cursor['tick']+1):
        raise ValueError('Memory-v2 requires consecutive packets')
    sup=state['supervisor']
    if sup['phase'] in ('goal','failure'):
        raise ValueError('Terminal memory-v2 cannot consume further packets')
    audit=[]
    if terminal is not None:
        terminal.local_state=state
        terminal.local_decisions=audit
    previous={c['id']:c for c in state['detector']['cues']}
    if state['detector']['tick']==tick-1:
        from .memory_experiment import selection_for_condition
        for cue in sorted(packet['cues'],key=lambda c:c['id']):
            before=previous.get(cue['id'])
            if before is not None and before['state']!=cue['state']:
                trigger={'id':memory_task._sensor_id(state['episode_id'],tick,'trigger',cue['id']),
                    'episode_id':state['episode_id'],'tick':tick,'kind':'cue_changed','cue_id':cue['id'],
                    'before':before['state'],'after':cue['state'],'before_observation_id':before['observation_id'],
                    'observation_id':memory_task._sensor_id(state['episode_id'],tick,'cue',cue['id'])}
                cfg=state['selector']
                if terminal is None:
                    selection=selection_for_condition(cfg['condition'],state['m'],trigger,limit=cfg['limit'],
                        **memory_task.selector_resources(cfg,state['u']))
                else:
                    from .memory_transition_vnext import _select_terminal_vnext
                    selection=_select_terminal_vnext(terminal,state,packet,trigger,before,cue)
                state['m'],revisions,requests=memory.revise(state['m'],trigger,selection,[],episode_id=state['episode_id'],tick=tick)
                audit += [{'kind':'memory_trigger','tick':tick,'trigger':trigger},{'kind':'memory_selection','tick':tick,'selection':selection}]
                audit += [{'kind':'memory_revision','tick':tick,'revision':item} for item in revisions]
                pending={r['fact_id'] for r in state['requests']}
                state['requests'] += [r for r in requests if r['fact_id'] not in pending]
    state['m'],revisions,_=memory.revise(state['m'],None,{'event_id':None,'target_ids':[],'reason':'no_rule'},packet['passages'],episode_id=state['episode_id'],tick=tick)
    audit += [{'kind':'memory_revision','tick':tick,'revision':item} for item in revisions]
    fresh={p['subject_id']:p for p in packet['passages'] if p['passability']!='unobserved'}
    facts={f['id']:f for f in state['m']['facts']}
    state['requests']=sorted([r for r in state['requests'] if facts[r['fact_id']]['subject_id'] not in fresh],key=lambda r:(r['requested_tick'],r['fact_id']))
    if sup['phase']=='acquire':
        for subject,sample in fresh.items():
            if sample['passability']=='open' and subject not in sup['acquired_evidence']:
                sup['acquired_evidence'][subject]=copy.deepcopy(sample)
        sup['acquired_subject_ids']=sorted(sup['acquired_evidence'])
    if sup['continuation_start_tick'] is not None and tick>=sup['continuation_start_tick']+900:
        _fail(sup,'continuation_timeout',tick,audit)
    elif sup['phase']=='acquire' and tick>=1200:
        _fail(sup,'acquisition_timeout',tick,audit)
    elif sup['phase'] not in ('await_decision','inspect') and tick>=sup['waypoint_deadline_tick']:
        _fail(sup,'waypoint_timeout',tick,audit)
    if sup['phase']=='await_decision' and sup['decision_tick'] is not None and tick>=sup['decision_tick']:
        _transition(sup,'commit',tick,audit)
        _choose(state,tick,audit)
    if sup['phase'] in ('acquire','follow_route','retreat'):
        target=sup['waypoint_ids'][sup['waypoint_index']]
        if target in packet['arrivals']:
            sup['costs']['waypoint_arrivals']+=1
            route=next((r for r in state['graph']['routes'] if r['route_id']==sup['route_id']),None)
            inspection=next((r for r in state['graph']['routes'] if r['inspection_landmark_id']==target),None)
            if sup['phase']=='acquire' and inspection is not None or sup['phase']=='follow_route' and route is not None and target==route['inspection_landmark_id']:
                sup.update(inspection_started_tick=tick,inspection_deadline_tick=tick+150,
                           inspection_subject_id=inspection['subject_id'])
                sup['costs']['inspections']+=1
                _transition(sup,'inspect',tick,audit,'required-passage-sample')
            elif sup['waypoint_index']+1<len(sup['waypoint_ids']):
                sup.update(waypoint_index=sup['waypoint_index']+1,waypoint_started_tick=tick,waypoint_deadline_tick=tick+300)
            elif sup['phase']=='acquire':
                if len(sup['acquired_subject_ids'])==2 and all(f['status']=='observed' and f['estimate']=='open' for f in state['m']['facts']):
                    _chain(sup,[state['graph']['decision_landmark_id']],tick)
                    _transition(sup,'await_decision',tick,audit,'both-real-open-samples-returned')
                else:
                    _fail(sup,'acquisition_incomplete',tick,audit)
            elif sup['phase']=='retreat':
                sup['costs']['replans']+=1
                _transition(sup,'replan',tick,audit)
                _choose(state,tick,audit)
    if sup['phase']=='inspect':
        sup['costs']['inspection_ticks']+=1
        sample=fresh.get(sup['inspection_subject_id'])
        if sample is not None:
            audit.append({'kind':'memory_inspection','tick':tick,'subject_id':sup['inspection_subject_id'],
                          'passability':sample['passability'],'observation_id':sample['id']})
            acquisition=sup['route_id'] is None
            if acquisition and sample['passability']!='open':
                _fail(sup,'acquisition_blocked',tick,audit)
            elif not acquisition and sample['passability']=='blocked':
                route=next(r for r in state['graph']['routes'] if r['route_id']==sup['route_id'])
                _chain(sup,route['retreat_ids'],tick)
                _transition(sup,'retreat',tick,audit,'observed-blocked')
            else:
                sup['inspection_authorized']=not acquisition
                sup.update(waypoint_index=sup['waypoint_index']+1,waypoint_started_tick=tick,waypoint_deadline_tick=tick+300)
                _transition(sup,'acquire' if acquisition else 'follow_route',tick,audit,'observed-open')
            sup.update(inspection_started_tick=None,inspection_deadline_tick=None,inspection_subject_id=None)
        elif tick>=sup['inspection_deadline_tick']:
            _fail(sup,'inspection_timeout',tick,audit)
    target=sup['waypoint_ids'][sup['waypoint_index']]
    landmarks={item['id']:item['bearing_rad'] for item in packet['landmarks']}
    # A terminal failure does not ask for a new motor cue; retain the already
    # declared cue for recording without stepping physics in the Engine.
    if sup['phase']=='failure':
        bearing=[1.,0.] if cursor is None else cursor['bearing'].copy()
    else:
        if target not in landmarks:
            # DECLARED EDIT (memory-M2): search turn instead of CueUnavailable, on the side of the last emitted bearing.
            # DECLARED EDIT (memory-M5): exit-orbit escape; reads only own previous decisions and own leg clock.
            prev=next((d for d in reversed(state['last_decisions']) if d['kind'] in ('memory_bridge','memory_reacquire','memory_escape')),None)
            fresh=prev is not None and prev['tick']==tick-1 and prev['landmark_id']==target
            lost=fresh and prev['kind']=='memory_bridge' and abs(math.atan2(prev['bearing'][1],prev['bearing'][0]))>=ESCAPE_LOST_BEARING_RAD and tick-sup['waypoint_started_tick']>=ESCAPE_MIN_LEG_TICKS
            escaping=fresh and prev['kind']=='memory_escape'
            if lost or escaping and tick<prev['started_tick']+ESCAPE_TICKS:
                side=(-1. if prev['bearing'][1]<0 else 1.) if lost else prev['side']
                bearing=[1.,0.]
                audit.append({'kind':'memory_escape','tick':tick,'landmark_id':target,'bearing':bearing.copy(),'phase':sup['phase'],'started_tick':tick if lost else prev['started_tick'],'side':side})
            else:
                side=prev['side'] if escaping else -1. if cursor is not None and cursor['bearing'][1]<0 else 1.
                bearing=[math.cos(side*REACQUIRE_BEARING_RAD),math.sin(side*REACQUIRE_BEARING_RAD)]
                audit.append({'kind':'memory_reacquire','tick':tick,'landmark_id':target,'bearing':bearing.copy(),'phase':sup['phase']})
        else:
            angle=landmarks[target]
            bearing=[math.cos(angle),math.sin(angle)]
            audit.append({'kind':'memory_bridge','tick':tick,'landmark_id':target,'bearing':bearing.copy(),'phase':sup['phase']})
    state['detector']={'tick':tick,'cues':[{'id':c['id'],'state':c['state'],
        'observation_id':memory_task._sensor_id(state['episode_id'],tick,'cue',c['id'])} for c in sorted(packet['cues'],key=lambda c:c['id'])]}
    state['cursor']={'episode_id':state['episode_id'],'tick':tick,'packet_sha256':digest,
        'common_goal_id':packet['common_goal_id'],'bearing':bearing.copy()}
    state['last_decisions']=(state['last_decisions']+copy.deepcopy(audit))[-64:]
    if terminal is None:
        return validate_state(state),bearing,audit
    # The fixed terminal wrapper validates this output in its explicit refusal
    # phase; ordinary core exceptions and output-cap failures must not mix.
    return state,bearing,audit
