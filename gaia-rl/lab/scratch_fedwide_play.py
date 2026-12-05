"""E579 (user 2026-12-05 「수를 줄이는건 의미가 없지 않나? 자원을 더 받으면 모를까. lab에서 확인해」): does the wide queue of the first federation bring
more resources?  Recorded games 161-163, every seat before its first federation.  Scene = the first turn where the wide queue differs from
the narrow one, and the first turn where counting moves first (MOVE 1000, E578) and resources only (MOVE 0) differ.  From each scene the game is
played on to the start of round 5 by the same teacher (…_qicore, 4 comparisons, 60 s), all seats:
  teacher    the teacher chooses everything (its search knows the narrow queue)
  moves      the seat first plays the wide queue of MOVE 1000
  resources  the seat first plays the wide queue of MOVE 0
The queue is dropped when its next step cannot be played any more.  Each game runs with its own engine copy.  One run an arm: observation.
--free (E582, user 「넓은 큐를 왜 끄자고 하지? 판단할때 도움되라고 하는건데?」): arms narrow · wide = the teacher chooses everything, fed_queue_wide
off · on for every seat; at the seat's turns before its first federation it counts whether the queue was compared and won (and, wide, whether
the queue differed from the narrow one).  Received resources stay net sums of each step, not gross income: not the question of this run.
--round-keep (E585): with --free, fed_round_keep on in both arms (E584, round_queue keeps a won first-federation queue).
Every run also records seat_moves: each action-phase move of the scene seat to the end, with the kept round queue's length before / after it ('broken' = emptied with more than one move left).
--decide (E587 (ㄱ')): same state, teacher seed result seed + k, 4 comparisons without a clock, narrow vs wide queue at the scene decision (--seeds k, --only game/row, several times).
--keep-toggle (E590, user 2026-12-05: restore the 161 BalTaks scene and the teacher's queues, toggle only fed_round_keep, no clock): wide arm, serial, seed result seed + k, fed_round_keep off vs on, records the seat's turns and both queues.
  scratch_fedwide_play.py --jobs 4 --out runs/x/metrics.json      (--scenes: only list the scenes)"""
import argparse
import gzip
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = Path.home()/'projects/gaia-lab/gaia-rl/runs'
GAMES = {'161': ('lab-161-queue-order-fixed-one-game', 'lab-162-nevlas-institute-one-game-engine'),
         '162': ('lab-162-nevlas-institute-one-game', 'lab-162-nevlas-institute-one-game-engine'),
         '163': ('lab-163-nevlas-qicore-one-game', 'lab-163-nevlas-qicore-one-game-engine')}
END_ROUND = int(os.environ.get('FEDWIDE_END', 5))        # a shorter one only for a smoke run
PRICE = {'ore': 3, 'credits': 1, 'qic': 4, 'knowledge': 4, 'charged': 1}        # in power, what the free actions ask (rulebook p.16)
MOVES = {'moves': 1000, 'resources': 0}
FREE = ('narrow', 'wide')


def setup(game):
    """(result, rows): the engine copy of the game first on the path, then the teacher's modules."""
    os.environ['GAIA_ENGINE_FIXES_2'] = '1'
    copy = RUNS/GAMES[game][1]
    sys.path[:0] = [str(copy), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
    import gaia_rl
    assert str(copy) in gaia_rl.__file__, gaia_rl.__file__
    file = next(iter(sorted((RUNS/GAMES[game][0]).glob('**/result.json'))))
    return json.loads(file.read_text()), [json.loads(line) for line in gzip.open(file.parent/'decisions.jsonl.gz', 'rt')]


def make_teacher(seed, max_seconds=60):
    """As teacher_ab's worker with the spec …_qicore-cap60-p2 (max_seconds None: no clock, deterministic)."""
    import fast_teacher
    fast_teacher.install()
    import budget_teacher
    import teacher_patches as tp
    if max_seconds is None:
        budget_teacher.install(4)
    else:
        budget_teacher.install(4, max_seconds=max_seconds)
    budget_teacher.set_horizon(1)
    from faction_teachers.clock import AdaptiveClock
    clock = AdaptiveClock()
    return getattr(tp, next(n for n in dir(tp) if n.endswith('_nevlastracks_qicore')))(
        seed, target_seconds=clock.target_seconds, maximum_seconds=clock.long_seconds, adaptive_clock=clock, bgg_openings=True, shared_factions=True)


def teacher_seed(seed, k):
    """Teacher seed for repeat k: k 0 = the game's own seed (as in 165-167), k>0 = '<seed>+k<k>' (str) or seed + k (int)."""
    if k == 0:
        return seed
    return seed + k if isinstance(seed, int) else f'{seed}+k{k}'


def scores_of(env, snap):
    import teacher_patches as tp
    from four_factions.preparation import Policies, PolicyCache
    return tp._fed_queue_rank()(Policies({}, cache=PolicyCache(), shared_factions=True), env, snap)


def queues(env, snap):
    """{'narrow' | 'moves' | 'resources': steps or None} under the teacher's bans."""
    import fed_next_cost
    import fed_queue
    import teacher_patches as tp
    from current_actions.conservation import blocked
    live, out = {i for i, s in enumerate(scores_of(env, snap)) if not blocked(s)}, {}
    for name in ('narrow', *MOVES):
        tp._guide['fed_queue_wide'], fed_next_cost.MOVE = name != 'narrow', MOVES.get(name, 0)
        out[name] = fed_queue.find(snap, live, tp._fed_queue_allowed)
    tp._guide['fed_queue_wide'], fed_next_cost.MOVE = False, 0
    return out


def find_scenes(game):
    import dataclasses
    result, rows = setup(game)
    make_teacher(result['seed'])
    import fed_queue
    from gaia_rl import Environment
    env = Environment(result['seed'], 2000)
    snap = json.loads(env.snapshot_json())
    scenes, had = [], set()
    for i, row in enumerate(rows):
        seat, state = snap['player'], snap['state']
        if state['round'] >= min(4, END_ROUND):         # the charges are compared at the start of round 4
            break
        if (seat is not None and fed_queue.action_phase(snap) and not state['players'][seat].get('federated_hexes')
                and any(c['action']['type'] == 'Pass' for c in snap['candidates']) and len({k for k in had if k[0] == seat}) < 2):
            q = queues(env, snap)
            new = {(seat, kind) for kind, is_new in (('wide', any(q[a] and q[a] != q['narrow'] for a in MOVES)),
                                                     ('price', q['moves'] != q['resources'])) if is_new}-had
            if new:
                had |= new
                arms = {a: [dataclasses.asdict(s) for s in q[a]] for a in MOVES if q[a]}
                if arms.get('moves') == arms.get('resources'):
                    arms = {'moves=resources': arms['moves']}
                scenes.append({'game': game, 'row': i, 'round': state['round'], 'seat': seat, 'faction': state['players'][seat]['faction'],
                               'why': sorted(k for _, k in new), 'arms': arms, 'narrow': [s.name for s in q['narrow'] or ()]})
        env.step(row['decision_id'], row['index'])
        snap = json.loads(env.snapshot_json())
    return scenes


def received(before, after, kind):
    """Net increase of each resource in one step, not the gross income: a step that pays 3 ore and gives 2 counts as 0 here and as 1 spent.
    Its own conversions give nothing."""
    a, b = before['resources'], after['resources']
    if kind == 'FreeAction':
        return {}
    out = {k: max(0, b[k]-a[k]) for k in ('ore', 'credits', 'qic', 'knowledge')}
    out['charged'] = max(0, b['power']['bowl2']+2*b['power']['bowl3']-a['power']['bowl2']-2*a['power']['bowl3'])
    return out


def play(scene, arm):
    import time
    result, rows = setup(scene['game'])
    teacher = make_teacher(result['seed'])
    import teacher_patches as tp
    tp._guide['fed_queue_wide'] = arm == 'wide'         # before the workers fork: they keep the value they start with
    tp._guide['fed_round_keep'] = os.environ.get('FEDWIDE_ROUND_KEEP') == '1'        # E584: round_queue alone keeps a won first-federation queue; before the workers fork
    import parallel_search
    parallel_search.install(2)
    import round_queue
    import charge_rounds
    import fed_queue
    import teacher_patches as tp
    from current_actions.conservation import blocked
    from four_factions.preparation import goal_from_dict
    from gaia_rl import Environment
    env, seat = Environment(result['seed'], 2000), scene['seat']
    free = arm in FREE
    turns = []          # the seat's turns before its first federation (free arms)
    seat_moves = []          # every action-phase move of the seat to the end (E585 debate): round, decision, move, round-queue length before / after
    teacher.bind(env)
    snap = json.loads(env.snapshot_json())

    def step(decision, index):
        nonlocal snap
        before = snap
        env.step(decision, index)
        snap = json.loads(env.snapshot_json())
        teacher.observe(before, index, snap)
        return before
    for row in rows[:scene['row']]:
        step(row['decision_id'], row['index'])
    assert snap['player'] == seat and snap['state']['round'] == scene['round']
    goal = None
    if arm not in ('teacher', *FREE):
        goal = goal_from_dict({'name': fed_queue.NAME, 'family': 'root', 'level': scene['round'], 'steps': scene['arms'][arm]})
    start, got, log, queue, slow, first_fed, count = charge_rounds.charges(snap['state'], seat), dict.fromkeys(PRICE, 0), [], 'none' if goal is None else 'open', 0, None, 0
    spent, to_r4 = dict.fromkeys(('ore', 'credits', 'qic', 'knowledge'), 0), None
    while not env.is_terminal() and not charge_rounds.round_started(snap['state'], END_ROUND):
        index = None
        if goal is not None and snap['player'] == seat and fed_queue.action_phase(snap):
            if not fed_queue.pending(snap['state'], seat, goal):
                goal, queue = None, 'done' if snap['state']['players'][seat].get('federated_hexes') else 'round over'
            else:
                tp._guide['fed_queue_wide'] = True
                now = fed_queue.open_now(env, snap, goal, tp._fed_queue_allowed)
                tp._guide['fed_queue_wide'] = False
                if now:
                    scores = scores_of(env, snap)
                    index = max((i for i in now if not blocked(scores[i])), key=lambda i: (scores[i][0], -i), default=now[0])
                else:
                    goal, queue = None, f"broken before {fed_queue.pending(snap['state'], seat, goal)[0].name}"
        watch = free and snap['player'] == seat and fed_queue.action_phase(snap) and not snap['state']['players'][seat].get('federated_hexes')
        rescan = None
        if index is None and watch:     # E538: a better first-federation queue in view breaks the kept round queue (round_queue_hold)
            saved = ((teacher.memory or {}).get(round_queue.KEY) or {}).get(str(seat))
            if saved and saved['todo'] and str(seat) not in (teacher.memory.get('_fed_queue') or {}):
                live = {i for i, s in enumerate(scores_of(env, snap)) if not blocked(s)}
                rescan = bool(round_queue.better_federation(snap, saved, fed_queue.find(snap, live, tp._fed_queue_allowed)))
        if index is None:
            tick = time.monotonic()
            decision, index = teacher.choose(snap)
            slow += time.monotonic()-tick > 60
            if watch:
                audit = getattr(teacher, 'last_audit', None) or {}
                plan = next((p for p in audit.get('plans') or () if p.get('goal') == fed_queue.NAME), None) \
                    if audit.get('decision_id') == snap['decision_id'] else None
                won = fed_queue.won(audit, snap, index)
                act = snap['candidates'][index]['action']
                turn = {'round': snap['state']['round'], 'compared': plan is not None, 'won': won is not None, 'rescan': rescan,
                        'move': ' '.join(str(x) for x in (act.get('kind') or act['type'], act.get('to') or act.get('id') or '', act.get('coord') or '') if x != ''),
                        'steps': [s.name for s in (won.steps if won is not None else ())] or None}
                if plan is not None and arm == 'wide':
                    tp._guide['fed_queue_wide'] = False
                    narrow = fed_queue.find(snap, {i for i, s in enumerate(scores_of(env, snap)) if not blocked(s)}, tp._fed_queue_allowed)
                    tp._guide['fed_queue_wide'] = True
                    spec = plan.get('goal_spec') or {}
                    turn['differs'] = [s.name for s in narrow or ()] != [s.get('name') for s in spec.get('steps') or ()]
                turns.append(turn)
        else:
            decision = snap['decision_id']
        mine = snap['player'] == seat and fed_queue.action_phase(snap)
        held = len((((teacher.memory or {}).get(round_queue.KEY) or {}).get(str(seat)) or {}).get('todo') or ()) if mine else None
        actor, action = snap['player'], snap['candidates'][index]['action']
        before = step(decision, index)
        if mine:
            after_q = len((((teacher.memory or {}).get(round_queue.KEY) or {}).get(str(seat)) or {}).get('todo') or ())
            seat_moves.append({'round': before['state']['round'], 'decision': decision,
                               'move': ' '.join(str(x) for x in (action.get('kind') or action['type'], action.get('to') or action.get('id') or '', action.get('coord') or '') if x != ''),
                               'queue_before': held, 'queue_after': after_q, 'forced': arm not in ('teacher', *FREE) and goal is not None,
                               'broken': bool(held) and after_q == 0 and held > 1})
        count += 1
        old, new = before['state']['players'][seat], snap['state']['players'][seat]
        kind = action['type'] if actor == seat else None
        for k, v in received(old, new, kind).items():
            got[k] += v
        if kind != 'FreeAction':
            for k in spent:
                spent[k] += max(0, old['resources'][k]-new['resources'][k])
        if to_r4 is None and charge_rounds.round_started(snap['state'], 4):     # the end of the window A/B tests are judged by
            to_r4 = round(charge_rounds.charges(snap['state'], seat)-start, 1)
        if actor == seat and before['state']['round'] == scene['round'] and fed_queue.action_phase(before):
            log.append(' '.join(str(x) for x in (action.get('kind') or action['type'], action.get('to') or action.get('id') or '', action.get('coord') or '') if x != ''))
        if first_fed is None and not old.get('federated_hexes') and new.get('federated_hexes'):
            hexes = {str(h) for h in action.get('hexes') or ()}
            kinds = {str(s['hex']): fed_queue._kind(s) for s in old['structures']}
            first_fed = {'round': before['state']['round'], 'buildings': len(hexes), 'mines': sum(kinds.get(h) == 'Mine' for h in hexes),
                         'satellites': len(action.get('satellite_hexes') or ()), 'decision': before['decision_id']}
    player = snap['state']['players'][seat]
    return {**{k: scene[k] for k in ('game', 'row', 'round', 'faction', 'why')}, 'arm': arm, 'queue': queue, 'received': got,
            'received_in_power': sum(PRICE[k]*v for k, v in got.items()), 'spent': spent,
            'spent_in_power': sum(PRICE[k]*v for k, v in spent.items()), 'charges_to_r4': to_r4, 'charges_gained': round(charge_rounds.charges(snap['state'], seat)-start, 1),
            'left': {k: player['resources'][k] for k in ('ore', 'credits', 'qic', 'knowledge', 'power')}, 'buildings': len(player['structures']),
            'federations': tp._federations_formed(player), 'first_federation': first_fed, 'vp': player['vp'], 'end_round': snap['state']['round'],
            'decisions': count, 'over_60s': slow, 'moves_of_the_round': log, 'queue_turns': turns, 'seat_moves': seat_moves}


def decide(scene, arm, k):
    """E587 (ㄱ'): the teacher's choice at the scene decision, one arm, teacher seed result seed + k, no clock, serial."""
    import time
    result, rows = setup(scene['game'])
    teacher = make_teacher(teacher_seed(result['seed'], k), max_seconds=None)
    import fed_queue
    import teacher_patches as tp
    from current_actions.conservation import blocked
    from gaia_rl import Environment
    tp._guide['fed_queue_wide'] = arm == 'wide'
    tp._guide['fed_round_keep'] = False
    env, seat = Environment(result['seed'], 2000), scene['seat']
    teacher.bind(env)
    snap = json.loads(env.snapshot_json())
    for row in rows[:scene['row']]:
        before = snap
        env.step(row['decision_id'], row['index'])
        snap = json.loads(env.snapshot_json())
        teacher.observe(before, row['index'], snap)
    assert snap['player'] == seat and snap['state']['round'] == scene['round']
    tick = time.monotonic()
    decision, index = teacher.choose(snap)
    seconds = round(time.monotonic()-tick, 1)
    audit = getattr(teacher, 'last_audit', None) or {}
    fresh = audit.get('decision_id') == snap['decision_id']
    plans = audit.get('plans') or () if fresh else ()
    plan = next((p for p in plans if p.get('goal') == fed_queue.NAME), None)
    won = fed_queue.won(audit, snap, index) if fresh else None
    act = snap['candidates'][index]['action']
    out = {'game': scene['game'], 'row': scene['row'], 'faction': scene['faction'], 'arm': arm, 'k': k, 'seconds': seconds,
           'move': ' '.join(str(x) for x in (act.get('kind') or act['type'], act.get('to') or act.get('id') or '', act.get('coord') or '') if x != ''),
           'queue_compared': plan is not None, 'queue_won': won is not None, 'audit_fresh': fresh,
           'queue_steps': [s.get('name') for s in (plan.get('goal_spec') or {}).get('steps') or ()] if plan is not None else None,
           'plans': []}
    for p in plans:
        small = {key: v for key, v in p.items() if isinstance(v, (int, float, str, bool)) or v is None}
        small['goal'] = p.get('goal')
        if p.get('first') is not None and 0 <= p['first'] < len(snap['candidates']):
            a = snap['candidates'][p['first']]['action']
            small['first_move'] = ' '.join(str(x) for x in (a.get('kind') or a['type'], a.get('to') or a.get('id') or '', a.get('coord') or '') if x != '')
        out['plans'].append(small)
    if arm == 'wide':
        tp._guide['fed_queue_wide'] = False
        narrow = fed_queue.find(snap, {i for i, s in enumerate(scores_of(env, snap)) if not blocked(s)}, tp._fed_queue_allowed)
        tp._guide['fed_queue_wide'] = True
        out['narrow_steps'] = [s.name for s in narrow or ()] or None
    return out


def _move(action):
    if not isinstance(action, dict):
        return str(action)
    return ' '.join(str(x) for x in (action.get('kind') or action['type'], action.get('to') or action.get('id') or '', action.get('coord') or '') if x != '')


def toggle(scene, keep, k):
    """E590: from the scene, the teacher plays on (wide arm, no clock, serial, seed result seed + k) with fed_round_keep off / on; the seat's turns and queues are recorded."""
    import time
    result, rows = setup(scene['game'])
    teacher = make_teacher(teacher_seed(result['seed'], k), max_seconds=None)
    import teacher_patches as tp
    tp._guide['fed_queue_wide'] = True
    tp._guide['fed_round_keep'] = bool(keep)
    import round_queue
    import charge_rounds
    import fed_queue
    from gaia_rl import Environment
    env, seat = Environment(result['seed'], 2000), scene['seat']
    teacher.bind(env)
    snap = json.loads(env.snapshot_json())
    turns, first_fed, to_r4, count = [], None, None, 0

    def step(decision, index):
        nonlocal snap
        before = snap
        env.step(decision, index)
        snap = json.loads(env.snapshot_json())
        teacher.observe(before, index, snap)
        return before

    def saved():
        return ((teacher.memory or {}).get(round_queue.KEY) or {}).get(str(seat))

    def todo():
        s = saved()
        return [_move(a) for a in s['todo']] if s else None
    for row in rows[:scene['row']]:
        step(row['decision_id'], row['index'])
    assert snap['player'] == seat and snap['state']['round'] == scene['round']
    start = charge_rounds.charges(snap['state'], seat)
    while not env.is_terminal() and not charge_rounds.round_started(snap['state'], 4):
        mine = snap['player'] == seat and fed_queue.action_phase(snap)
        if mine:
            queue_before, queue_fed = todo(), (saved() or {}).get('fed')
            fed_before = repr(((teacher.memory or {}).get('_fed_queue') or {}).get(str(seat)))[:300]
        tick = time.monotonic()
        decision, index = teacher.choose(snap)
        seconds = round(time.monotonic()-tick, 1)
        actor, action = snap['player'], snap['candidates'][index]['action']
        if mine:
            audit = getattr(teacher, 'last_audit', None) or {}
            plan = next((p for p in audit.get('plans') or () if p.get('goal') == fed_queue.NAME), None) if audit.get('decision_id') == snap['decision_id'] else None
            won = fed_queue.won(audit, snap, index)
            won_steps = [s.name for s in (won.steps if won is not None else ())] or None
        before = step(decision, index)
        count += 1
        if mine:
            turns.append({'round': before['state']['round'], 'decision': before['decision_id'], 'move': _move(action), 'seconds': seconds,
                          'round_queue_before': queue_before, 'round_queue_fed': queue_fed, 'fed_queue_before': fed_before, 'round_queue_after': todo(),
                          'compared': plan is not None, 'won': won is not None, 'won_steps': won_steps})
        old, new = before['state']['players'][seat], snap['state']['players'][seat]
        if to_r4 is None and charge_rounds.round_started(snap['state'], 4):
            to_r4 = round(charge_rounds.charges(snap['state'], seat)-start, 1)
        if first_fed is None and not old.get('federated_hexes') and new.get('federated_hexes'):
            hexes = {str(h) for h in action.get('hexes') or ()}
            kinds = {str(s['hex']): fed_queue._kind(s) for s in old['structures']}
            first_fed = {'round': before['state']['round'], 'buildings': len(hexes), 'mines': sum(kinds.get(h) == 'Mine' for h in hexes),
                         'satellites': len(action.get('satellite_hexes') or ()), 'decision': before['decision_id']}
            if actor == seat:
                break
    if to_r4 is None and charge_rounds.round_started(snap['state'], 4):
        to_r4 = round(charge_rounds.charges(snap['state'], seat)-start, 1)
    return {'game': scene['game'], 'row': scene['row'], 'faction': scene['faction'], 'keep': int(keep), 'k': k, 'turns': turns,
            'first_federation': first_fed, 'charges_to_r4': to_r4, 'decisions': count}


def toggle_table(rows):
    ok = [r for r in rows if 'error' not in r]
    for r in rows:
        if 'error' in r:
            print(r['game'], r['row'], r['faction'], 'keep', r['keep'], 'k', r['k'], 'ERROR', r['error'][-300:])
    by = {(r['game'], r['row'], r['k'], r['keep']): r for r in ok}
    differ = total = 0
    for game, row, k in sorted({key[:3] for key in by}):
        if (game, row, k, 0) not in by or (game, row, k, 1) not in by:
            continue
        off, on = by[game, row, k, 0], by[game, row, k, 1]
        a, b = off['turns'], on['turns']
        first = next((i for i, (x, y) in enumerate(zip(a, b)) if x['move'] != y['move']), None if len(a) == len(b) else min(len(a), len(b)))
        total += 1
        ff = {name: f and (f['round'], f['decision']) for name, f in (('off', off['first_federation']), ('on', on['first_federation']))}
        print(game, row, 'k', k, '| first federation', ff, '| charges to R4 off', off['charges_to_r4'], 'on', on['charges_to_r4'])
        if first is None:
            print('   moves of the seat: same')
            continue
        x, y = (a[first] if first < len(a) else None), (b[first] if first < len(b) else None)
        print(f'   first different turn index {first}:')
        for name, t in (('off', x), ('on ', y)):
            if t is None:
                print('   ', name, 'no turn (the run ended)')
                continue
            print('   ', name, f"R{t['round']} decision {t['decision']} move {t['move']}\n        round_queue_before {t['round_queue_before']} (fed {t['round_queue_fed']})\n        fed_queue_before {t['fed_queue_before']}")
        differ += 1        # the turns stop at the seat's first federation, so a difference is at or before it
    print('k where moves differ before the first federation:', differ, 'of', total)


def decide_table(rows):
    print('game row faction arm k | chosen move | queue compared/won | queue steps | seconds')
    for r in rows:
        if 'error' in r:
            print(r['game'], r['row'], r['faction'], r['arm'], r['k'], 'ERROR', r['error'][-300:])
            continue
        print(r['game'], r['row'], r['faction'], r['arm'], r['k'], '|', r['move'], '| compared', r['queue_compared'], 'won', r['queue_won'], '|', r['queue_steps'], '|', r['seconds'])
    by = {(r['game'], r['row'], r['arm'], r['k']): r for r in rows if 'error' not in r}
    for game, row in sorted({(g, w) for g, w, _, _ in by}):
        for arm in FREE:
            mine = [r for key, r in by.items() if key[:3] == (game, row, arm)]
            print(game, row, arm, 'queue won in', sum(r['queue_won'] for r in mine), 'of', len(mine), 'seeds')
        ks = sorted({key[3] for key in by if key[:3] == (game, row, 'narrow')} & {key[3] for key in by if key[:3] == (game, row, 'wide')})
        print(game, row, 'narrow and wide chose the same move, by k:', {k: by[game, row, 'narrow', k]['move'] == by[game, row, 'wide', k]['move'] for k in ks})


def child(*args):
    """The JSON a child process (one engine copy, one teacher) prints on its last line, or {'error': …}."""
    done = subprocess.run([sys.executable, __file__, *args], capture_output=True, text=True)
    if done.returncode:
        return {'error': done.stderr[-1500:]}
    return json.loads(done.stdout.splitlines()[-1])


def free_table(rows):
    print('turns of the seat before its first federation: queue compared / won / (wide) compared queue differs from the narrow one / won and differs')
    for r in rows:
        if 'error' in r:
            print(r['game'], r['row'], r['faction'], r['arm'], 'ERROR', r['error'][-300:])
            continue
        t, f = r['queue_turns'], r['first_federation']
        won = [x for x in t if x['won']]
        print(r['game'], r['row'], f"R{r['round']}", r['faction'], '|', r['arm'], '| turns', len(t), 'compared', sum(x['compared'] for x in t), 'won', len(won),
              '| differs', sum(bool(x.get('differs')) for x in t), 'won+differs', sum(bool(x.get('differs')) and x['won'] for x in t),
              '| round queue broken by a better federation queue', sum(bool(x.get('rescan')) for x in t),
              '| first won', won[0]['steps'] if won else None, '| charges to R4', r['charges_to_r4'], '| federations', r['federations'],
              f and f"(R{f['round']}: {f['buildings']} buildings, {f['mines']} mines, {f['satellites']} satellites)", '| over 60 s', r['over_60s'])
    for arm in FREE:
        mine = [r for r in rows if r['arm'] == arm and 'error' not in r]
        t = [x for r in mine for x in r['queue_turns']]
        print(arm, len(mine), 'scenes:', 'turns', len(t), 'compared', sum(x['compared'] for x in t), 'won', sum(x['won'] for x in t),
              'scenes where it won', sum(any(x['won'] for x in r['queue_turns']) for r in mine),
              'differs', sum(bool(x.get('differs')) for x in t), 'won+differs', sum(bool(x.get('differs')) and x['won'] for x in t),
              'rescans', sum(bool(x.get('rescan')) for x in t))
    by = {(r['game'], r['row'], r['arm']): [x['move'] for x in r['queue_turns']] for r in rows if 'error' not in r}
    changed = 0
    for game, row, arm in sorted(by):
        if arm != 'wide' or (game, row, 'narrow') not in by:
            continue
        a, b = by[game, row, 'narrow'], by[game, row, 'wide']
        first = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None if len(a) == len(b) else min(len(a), len(b)))
        changed += first is not None
        print(game, row, 'seat moves before its first federation, narrow vs wide:', 'same' if first is None else f'differ from turn {first+1}: {a[first:first+3]} vs {b[first:first+3]}')
    print('scenes where the seat played differently before its first federation:', changed)


def table(rows):
    print('received / spent = sums of the net increases / decreases of each step, not gross income and costs')
    print('game row round faction | arm | queue | received (power) ore credits qic knowledge charged | spent (power) | charges to R4, to the end | buildings | federations (first) | over 60 s')
    for r in rows:
        if 'error' in r:
            print(r['game'], r['row'], r['faction'], r['arm'], 'ERROR', r['error'][-300:])
            continue
        f = r['first_federation']
        print(r['game'], r['row'], f"R{r['round']}", r['faction'], '|', r['arm'], '|', r['queue'], '|', r['received_in_power'], *r['received'].values(), '|',
              r['spent_in_power'], '|', r['charges_to_r4'], r['charges_gained'], '|', r['buildings'], '|', r['federations'], f and f"(R{f['round']}: {f['buildings']} buildings, {f['mines']} mines, {f['satellites']} satellites)", '|', r['over_60s'])
    base = {(r['game'], r['row']): r for r in rows if r['arm'] == 'teacher' and 'error' not in r}
    for arm in MOVES:
        pairs = [(r, base[r['game'], r['row']]) for r in rows if arm in r['arm'].split('=') and 'error' not in r and (r['game'], r['row']) in base]
        if pairs:
            print(f"{arm} - teacher, {len(pairs)} scenes:", end=' ')
            for k in ('charges_to_r4', 'received_in_power', 'spent_in_power', 'charges_gained', 'buildings', 'federations', 'vp'):
                known = [r[k]-b[k] for r, b in pairs if r[k] is not None and b[k] is not None]
                print(k, f'{sum(known)/len(known):+.1f} ({len(known)})' if known else 'not measured', end=' ')
            print('| more resources in', sum(r['received_in_power'] > b['received_in_power'] for r, b in pairs))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--jobs', type=int, default=4)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--scenes', action='store_true')
    parser.add_argument('--only', action='append', help='one scene: game/row (may be given several times)')
    parser.add_argument('--decide', action='store_true', help="E587 (ㄱ'): narrow vs wide queue at the scene decision, same state and seeds")
    parser.add_argument('--seeds', type=int, default=5)
    parser.add_argument('--one', help='internal: JSON of {scene, arm, k}')
    parser.add_argument('--keep-toggle', action='store_true', help='E590: fed_round_keep off vs on from the scene, wide, no clock, serial (--seeds k)')
    parser.add_argument('--tog', help='internal: JSON of {scene, keep, k}')
    parser.add_argument('--end', help='round at whose start the games stop')
    parser.add_argument('--find')
    parser.add_argument('--play')
    parser.add_argument('--arm')
    parser.add_argument('--free', action='store_true', help='arms narrow and wide, the teacher chooses (E582)')
    parser.add_argument('--round-keep', action='store_true')
    args = parser.parse_args()
    if args.end:
        os.environ['FEDWIDE_END'] = args.end        # read by the child processes
    if args.round_keep:
        os.environ['FEDWIDE_ROUND_KEEP'] = '1'        # read by the child processes (E584 fed_round_keep)
    if args.find:
        print(json.dumps(find_scenes(args.find)))
        return
    if args.play:
        print(json.dumps(play(json.loads(args.play), args.arm)))
        return
    if args.one:
        print(json.dumps(decide(**json.loads(args.one))))
        return
    if args.tog:
        print(json.dumps(toggle(**json.loads(args.tog))))
        return
    with ThreadPoolExecutor(max(1, args.jobs)) as pool:
        found =list(pool.map(lambda g: child('--find', g), GAMES))
    for f in found:
        if isinstance(f, dict):
            sys.exit(f['error'])
    scenes = [s for f in found for s in f if not args.only or f"{s['game']}/{s['row']}" in args.only]
    for s in scenes:
        print(s['game'], s['row'], f"R{s['round']}", s['faction'], s['why'], 'narrow', s['narrow'], {a: [x['name'] for x in q] for a, q in s['arms'].items()})
    if args.scenes:
        return
    if args.keep_toggle:
        def tog(task):
            scene, keep, k = task
            r = child('--tog', json.dumps({'scene': scene, 'keep': keep, 'k': k}))
            r = {**{key: scene[key] for key in ('game', 'row', 'faction')}, 'keep': keep, 'k': k, **r}
            print('finished', scene['game'], scene['row'], 'keep', keep, k, r.get('error', ''), flush=True)
            return r
        with ThreadPoolExecutor(max(1, args.jobs)) as pool:
            rows = list(pool.map(tog, [(s, keep, k) for s in scenes for keep in (0, 1) for k in range(args.seeds)]))
        toggle_table(rows)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(json.dumps({'errors': sum('error' in r for r in rows), 'rows': rows}, indent=1))
        sys.exit(any('error' in r for r in rows))
    if args.decide:
        def one(task):
            scene, arm, k = task
            r = child('--one', json.dumps({'scene': scene, 'arm': arm, 'k': k}))
            r = {**{key: scene[key] for key in ('game', 'row', 'faction')}, 'arm': arm, 'k': k, **r}
            print('finished', scene['game'], scene['row'], arm, k, r.get('error', ''), flush=True)
            return r
        with ThreadPoolExecutor(max(1, args.jobs)) as pool:
            rows = list(pool.map(one, [(s, a, k) for s in scenes for a in FREE for k in range(args.seeds)]))
        decide_table(rows)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(json.dumps({'errors': sum('error' in r for r in rows), 'rows': rows}, indent=1))
        sys.exit(any('error' in r for r in rows))
    tasks = [(s, a) for s in scenes for a in (FREE if args.free else ('teacher', *s['arms']))]

    def run(task):
        scene, arm = task
        r = child('--play', json.dumps(scene), '--arm', arm)
        r = {**{k: scene[k] for k in ('game', 'row', 'round', 'faction')}, 'arm': arm, **r}
        print('finished', scene['game'], scene['row'], arm, r.get('error', ''), flush=True)
        return r
    with ThreadPoolExecutor(max(1, args.jobs//2)) as pool:         # two processes a game
        rows = list(pool.map(run, tasks))
    (free_table if args.free else table)(rows)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps({'errors': sum('error' in r for r in rows), 'rows': rows}, indent=1))
    sys.exit(any('error' in r for r in rows))


main()
