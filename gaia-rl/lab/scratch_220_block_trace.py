"""E907 (219 debate 1/1): trace every R1-R3 decision of one seat whose mine-like candidates are all blocked.

Same replay as scratch_218_mine_blocks.py (one seat per process, the seat's teacher rebuilt from the manifest,
teacher.choose at each of its decisions, observe after every move). Extra per all-blocked decision:
- round_queue (E537): the queue kept in teacher.memory before this decision (its remaining moves), the decision
  that made it (step, how many decisions ago, fresh plan or carried), and at that making decision: were mines
  live, the chosen plan's value and the best compared complete plan that has a mine among its moves this round.
  _block_out keeps the first reason only, so a mine tagged round_queue was live under every earlier layer.
- prune (E362): which pruning entry cut each mine, recomputed on the current state: P1 (2+ terraforming steps,
  terraforming research < 3) / P2 (2+ QIC range) / P4 (natural Gaia without the QIC) / P5 (Gleens) / Xenos R8-4a /
  fed_spread / fed_tokens / fed_up / other.

220c: for the decisions of the class 'no mine live and no compared plan had a mine', re-choose twice more with the
range_site ban switched off (owner_bans._range_site_banned patched to an empty set during the call): queue kept and
queue cleared. Per condition: the mine map (open or reasons), whether the chosen move is a mine, and the range QIC
each open mine needs. Lines go to scratch_220c_out.

  usage: scratch_220_block_trace.py RUN_DIR SEAT
"""
import copy
import gzip
import json
import math
import os
import sys
from collections import Counter
from importlib import import_module
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_RESOURCE_BALANCE='1',
                  GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
ROOT = Path(__file__).resolve().parents[1]
ENGINE = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-211-gate-ordinal-chances-engine'   # 211's build
os.environ['GAIA_ENGINE_COPY'] = str(ENGINE)
sys.path[:0] = [str(ENGINE), str(ROOT/'python'), str(ROOT/'tools')]
run_dir, seat = Path(sys.argv[1]), int(sys.argv[2])
if not run_dir.is_absolute():
    run_dir = Path.home()/'projects/gaia-lab/gaia-rl/runs'/run_dir
manifest = json.loads((run_dir/'manifest.json').read_text())
game = next(run_dir.glob('pair-*/game-*'))
result = json.loads((game/'result.json').read_text())
arm = 'A' if seat in result['a_seats'] else 'B'
spec = manifest['teachers'][arm]
sys.path.insert(0, spec['source'])
clock_spec = dict(manifest['clock'])
if clock_spec.pop('fast_copy', False):
    import fast_teacher
    fast_teacher.install()
from gaia_rl import Environment  # noqa: E402
from faction_teachers.clock import AdaptiveClock  # noqa: E402

comparisons = clock_spec.pop('comparisons', None)
clock_spec.pop('preset', None)
if spec.get('comparisons') is not None:
    comparisons = spec['comparisons']
if comparisons is not None:
    import budget_teacher
    budget_teacher.install(comparisons, max_seconds=spec.get('max_seconds'))
    if spec.get('horizon_incomes') is not None:
        budget_teacher.set_horizon(spec['horizon_incomes'])
clock = AdaptiveClock(**clock_spec)
module, _, attribute = spec['factory'].partition(':')
teacher = getattr(import_module(module), attribute)(
    result['seed'], target_seconds=clock.target_seconds, maximum_seconds=clock.long_seconds,
    adaptive_clock=clock, **spec['kwargs'])
import round_queue  # noqa: E402
import teacher_patches as tp  # noqa: E402

env = Environment(result['seed'], 2000)
teacher.bind(env)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(line) for line in f]
PREFIX = 'conservation blocked: '
RQ, PRUNE = 'round_queue', 'prune'


def is_mine(action):
    t = action.get('type', '') if isinstance(action, dict) else ''
    return 'Build' in t or 'Mine' in t


def reason_of(score):
    reason = str(score[1]) if len(score) > 1 else ''
    if reason.startswith(PREFIX):
        return reason[len(PREFIX):]
    if isinstance(score[0], float) and math.isinf(score[0]):
        return reason or 'blocked'
    return None


def queue_of():
    return ((getattr(teacher, 'memory', None) or {}).get(round_queue.KEY) or {}).get(str(seat))


def prune_code(state, player, cands, i):
    action = cands[i]['action']
    try:
        verdict = tp._prune_mine(state, player, action)
    except Exception as e:        # noqa: BLE001
        return f'error {type(e).__name__}'
    if verdict:
        from economy.teacher import RING, path_distance
        from four_factions.value import navigation
        coord = action['coord']
        kind = state['board']['hexes'][coord]['planet']['planet_type']
        starts = [s['hex'] for s in player['structures']]
        qic = max(0, (path_distance(state, starts, coord)-navigation(player)+1)//2) if starts else 0
        if kind == 'Gaia':
            return 'P4 natural Gaia without QIC' if player['faction'] != 'Xenos' or player['resources']['qic'] < qic+1 \
                else 'Xenos R8-4a'
        if qic >= 2:
            return 'P2 range 2+ QIC'
        if player['faction'] == 'Gleens':
            return 'P5 Gleens terraform'
        return 'P1 2+ steps, terraforming < 3'
    for name, fn in (('fed_spread', lambda: tp._fed_spread_out(state, player, cands)),
                     ('fed_tokens', lambda: tp._fed_tokens_out(state, seat, cands)[0]),
                     ('fed_up', lambda: tp._fed_up_out(state, seat, cands))):
        try:
            if i in (fn() or ()):
                return name
        except Exception:         # noqa: BLE001
            pass
    return 'other (power_tf/tile/conv/family restore)'


def making_info(audit, before, index):
    """At the decision that made a queue: mines live, chosen plan value, best compared plan with a mine this round."""
    scores = (audit or {}).get('scores') or []
    cands = before['candidates']
    live_mines = sum(1 for i, c in enumerate(cands) if is_mine(c['action']) and i < len(scores) and reason_of(scores[i]) is None)
    plan = round_queue.chosen(audit, before, index)
    rnd = before['state']['round']
    best_mine, n_plans = None, 0
    for p in (audit or {}).get('plans') or ():
        if not p.get('complete'):
            continue
        n_plans += 1
        first = cands[p['first']]['action'] if isinstance(p.get('first'), int) and p['first'] < len(cands) else {}
        if is_mine(first) or any(is_mine(a) for a in round_queue.moves(p, rnd)):
            if best_mine is None or p['value'] > best_mine:
                best_mine = p['value']
    todo = round_queue.moves(plan, rnd) if plan else []
    from four_factions.value import navigation
    mine_idx = [i for i, c in enumerate(cands) if is_mine(c['action'])]
    mine_reasons = Counter(reason_of(scores[i]).split(':')[0] for i in mine_idx
                           if i < len(scores) and reason_of(scores[i]) is not None)
    mine_map = {}
    for i in mine_idx:
        r = reason_of(scores[i]) if i < len(scores) else 'noscore'
        mine_map.setdefault(str(cands[i]['action'].get('coord')), set()).add('open' if r is None else r.split(':')[0])
    mine_map = {c: sorted(v) for c, v in mine_map.items()}
    player = before['state']['players'][seat]
    res = {k: player['resources'].get(k) for k in ('ore', 'credits', 'knowledge', 'qic')}
    return {'step': before.get('step'), 'live_mines': live_mines, 'plans': n_plans, 'mine_map': mine_map,
            'mine_cands': len(mine_idx), 'mine_reasons': dict(mine_reasons), 'res': res, 'nav': navigation(player),
            'chosen': round(plan['value'], 1) if plan else None,
            'best_mine': round(best_mine, 1) if best_mine is not None else None,
            'todo': [a['type'] for a in todo]}


def rs_off_choose(cond, mines, cands, snapshot, state, player, recorded):
    """Re-choose with the range_site ban off; cond 'keep' leaves the seat queue, 'clear' pops it."""
    import owner_bans
    from economy.teacher import range_qic
    save, saved_audit = copy.deepcopy(teacher.memory), teacher.last_audit
    old_fn = owner_bans._range_site_banned
    try:
        if cond == 'clear':
            (teacher.memory.get(round_queue.KEY) or {}).pop(str(seat), None)
        owner_bans._range_site_banned = lambda *a, **k: set()
        _, idx = teacher.choose(snapshot)
        scores_c = (teacher.last_audit or {}).get('scores') or []
    finally:
        owner_bans._range_site_banned = old_fn
        teacher.memory, teacher.last_audit = save, saved_audit
    cmap, qic = {}, {}
    for i in mines:
        r = reason_of(scores_c[i]) if i < len(scores_c) else 'noscore'
        coord = str(cands[i]['action'].get('coord'))
        cmap.setdefault(coord, set()).add('open' if r is None else r.split(':')[0])
        if r is None:
            action = cands[i]['action']
            try:
                q = range_qic(state, player, action['coord'],
                              3 if action['type'] in ('RoundBoosterRangeBuild', 'TwilightRangeBuild') else 0)
            except Exception:         # noqa: BLE001
                q = 'err'
            if coord not in qic or (isinstance(q, int) and (not isinstance(qic[coord], int) or q < qic[coord])):
                qic[coord] = q
    cmap = {c: sorted(v) for c, v in cmap.items()}
    chosen = cands[idx]['action']
    chose_mine = is_mine(chosen)
    return {'map': cmap, 'has_open': any('open' in v for v in cmap.values()), 'chose_mine': chose_mine,
            'index': idx, 'chosen_type': chosen.get('type'), 'changed': idx != recorded,
            'type': chosen.get('type') if chose_mine else None,
            'coord': chosen.get('coord') if chose_mine else None, 'qic': qic,
            'rs_left': any(x.startswith('owner 2026-12-21') for v in cmap.values() for x in v)}


tot, rq_kind, prune_codes, lines, stale = Counter(), Counter(), Counter(), [], Counter()
rs_off = Counter()
made, seat_dec = None, 0
snapshot = json.loads(env.snapshot_json())
for row in rows:
    state = snapshot['state']
    if state['round'] > 3:
        break
    ours = snapshot.get('player') == seat
    if ours:
        saved = queue_of()
        _, index = teacher.choose(snapshot)
        audit = teacher.last_audit or {}
        if 'ActionPhase' in str(state['phase']):
            seat_dec += 1
            scores = audit.get('scores') or []
            cands = snapshot['candidates']
            mines = [i for i, c in enumerate(cands) if is_mine(c['action'])]
            reasons = {i: reason_of(scores[i]) for i in mines if i < len(scores)}
            tot['agree'] += index == row['index']
            tot['decisions'] += 1
            if mines and len(reasons) == len(mines) and all(reasons.values()):
                tot['dec_all_blocked'] += 1
                kinds = {r.split(':')[0] for r in reasons.values()}
                now_map = {}
                for i, r in reasons.items():
                    now_map.setdefault(str(cands[i]['action'].get('coord')), set()).add(r.split(':')[0])
                now_map = {c: sorted(v) for c, v in now_map.items()}
                player = state['players'][seat]
                codes = Counter(prune_code(state, player, cands, i) for i, r in reasons.items() if r.startswith(PRUNE))
                prune_codes.update(codes)
                desc = f"  R{state['round']} step {row['step']} mines {len(mines)} {sorted(kinds)}"
                if RQ in kinds:
                    tot['dec_rq'] += 1
                    if not saved or made is None:
                        kind = 'queue without a recorded making'
                    elif any(is_mine(a) for a in saved.get('todo') or ()):     # the moves still left, not those played
                        kind = 'the queue itself has a mine later'
                    elif made['best_mine'] is not None:
                        kind = 'a mine plan was compared and lost or tied'
                    elif made['live_mines'] == 0:
                        kind = 'no mine live and no compared plan had a mine'
                    else:
                        kind = 'mines live, no compared plan had a mine'
                    rq_kind[kind] += 1
                    # re-choose without the seat queue so round_queue no longer masks the other bans
                    save, saved_audit = copy.deepcopy(teacher.memory), teacher.last_audit
                    try:
                        (teacher.memory.get(round_queue.KEY) or {}).pop(str(seat), None)
                        teacher.choose(snapshot)
                        scores2 = (teacher.last_audit or {}).get('scores') or []
                        unmasked_map = {}
                        for i in mines:
                            r = reason_of(scores2[i]) if i < len(scores2) else 'noscore'
                            unmasked_map.setdefault(str(cands[i]['action'].get('coord')), set()).add(
                                'open' if r is None else r.split(':')[0])
                        unmasked_map = {c: sorted(v) for c, v in unmasked_map.items()}
                    finally:
                        teacher.memory, teacher.last_audit = save, saved_audit
                    if kind == 'no mine live and no compared plan had a mine':
                        old_map = made['mine_map']
                        has_open = any('open' in v for v in unmasked_map.values())
                        has_new = any(c not in old_map for c in unmasked_map)
                        key = ('open without queue' if has_open else 'still banned without queue') + \
                              (', new coords' if has_new else ', same coords')
                        stale[key] += 1
                        for cond in ('keep', 'clear'):
                            res_c = rs_off_choose(cond, mines, cands, snapshot, state, player, row['index'])
                            rs_off[f'{cond} decisions'] += 1
                            rs_off[f'{cond} open'] += res_c['has_open']
                            rs_off[f'{cond} chose mine'] += res_c['chose_mine']
                            rs_off[f'{cond} rs_left'] += res_c['rs_left']
                            if res_c['changed']:
                                rs_off[f'{cond} changed'] += 1
                                rs_off[f'{cond} changed to {res_c["chosen_type"]}'] += 1
                            if not res_c['has_open']:
                                for reason in {x for v in res_c['map'].values() for x in v}:
                                    rs_off[f'{cond} next {reason}'] += 1
                            desc += f" | rs_off {cond} {res_c['map']} chose {res_c['type']}@{res_c['coord']} qic {res_c['qic']}" \
                                    f" changed {res_c['changed']} to {res_c['chosen_type']} recorded {cands[row['index']]['action'].get('type')}"
                    desc += f" | unmasked {unmasked_map}"
                    left = [a['type'] for a in (saved or {}).get('todo') or ()]
                    desc += f" | queue left {left} made step {made and made['step']} ({seat_dec-made['dec']} dec ago); " \
                            f"at making live mines {made and made['live_mines']} of {made and made['mine_cands']} {made and made['mine_reasons']}, " \
                            f"res {made and made['res']} nav {made and made['nav']}, " \
                            f"plans {made and made['plans']}, chosen {made and made['chosen']}, best mine plan {made and made['best_mine']}, " \
                            f"making mine map {made and made['mine_map']}" \
                            if made else ' | no making recorded'
                if codes:
                    desc += f" | prune {dict(codes)}"
                from four_factions.value import navigation
                now_res = {k: player['resources'].get(k) for k in ('ore', 'credits', 'knowledge', 'qic')}
                desc += f" | now res {now_res} nav {navigation(player)} mines now {now_map}"
                lines.append(desc)
    before = snapshot
    env.step(row['decision_id'], row['index'])
    snapshot = json.loads(env.snapshot_json())
    teacher.observe(before, row['index'], snapshot)
    if ours and 'ActionPhase' in str(before['state']['phase']):
        entry = queue_of()
        if entry is None:
            made = None
        elif audit.get('decision_id') == before['decision_id'] and any(p.get('complete') for p in audit.get('plans') or ()):
            # round_queue.after_move: a decision with a completed comparison makes the queue anew (even when it equals the old rest)
            made = {**making_info(audit, before, row['index']), 'step': row['step'], 'dec': seat_dec}
            tot['queues_made'] += 1

# Three lines per seat by default: the lab result page keeps only the output's tail (219 lost 9 of 11 seats).
# TRACE_LINES=1 adds one line per all-blocked decision (the remaining queue, when it was made, the prune entries).
print(f"{run_dir.name[4:7]} s{seat} {result['factions'][seat]} {dict(tot)}")
print(f"  rq by making: {dict(rq_kind.most_common())}")
print(f"  prune entries (mine x decision): {dict(prune_codes.most_common())}")
if os.environ.get('TRACE_LINES') or (len(sys.argv) > 3 and sys.argv[3] == 'lines'):
    out = Path(__file__).resolve().parent/'scratch_220c_out'/f'{run_dir.name}-s{seat}.txt'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('\n'.join(lines) + '\n')
    print(f'  lines -> {out}')
print(f'  stale check (33 class): {dict(stale)}')
print(f'  range_site off (33 class): {dict(rs_off)}')
