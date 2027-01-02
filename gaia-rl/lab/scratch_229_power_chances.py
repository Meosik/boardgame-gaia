"""E931: the 11 'total short' seats of E901 - outside-federation building power growth per round and,
at every action-phase decision of the seat (passes included, codex memo), whether a move that raises
outside-federation building power existed, was open, or was blocked.

Building power here = federation building power (FormFederation needs 7), NOT power tokens/charges
(debate 1/1 of E930). Outside power = sum of evaluation_facts federation buildings (facts skip
federated buildings, E901). The gain of a candidate is exact: outside power of
env.preview_state_json(decision, index) minus outside power now.

One seat per process, teacher rebuilt from the run manifest like scratch_218 (E905), replaying the
recorded game and calling teacher.choose at the seat's decisions so its memory matches; block
reasons come from the final root scores ('conservation blocked: ...' or -inf).

  usage: scratch_229_power_chances.py RUN_DIR SEAT [MAX_ROUND=6] [conds]

conds mode (E932, debate 1/1: thresholds are in the queue note): every all_blocked decision is re-chosen
under clear_queue (seat round queue popped), prune_off (pruning tables E362 off) and both, then classified
again with the same gains; per condition: n, opened, chose_gain, len_mismatch, error (+ _nf = not formed).
joint (debate 1/1, E933): per-decision overlap of the conditions; both_only = opened only when both layers are off
miss lines (E934): per opened-but-no-gain re-choice, chosen vs best open gain move values and diff; miss_pick / miss_diff per condition
  explain mode (E936 / 229d): scratch_229_power_chances.py RUN_DIR SEAT MAX_ROUND explain STEP[,STEP...] - at those decision steps print the
  clear_queue re-choice ranking, chosen vs best open gain score entries and audit breakdown
  explain also prints, per compared plan, value terms (vp, research, materials, buildings, ships, rest) and own moves;
  env GAIA229_COMPARISONS / GAIA229_HORIZON (1 or 2) override the search budget and horizon (229e);
  GAIA229_OWN_LIMIT overrides teacher_patches.OWN_MOVE_LIMIT; explain also prints per plan stop reason,
  start/end round, incomes_crossed and rest_split (income, standings, expansion, gaia, tiles, ... other) (229f).
"""
import copy
import gzip
import json
import math
import os
import sys
from collections import Counter, defaultdict
from importlib import import_module
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_RESOURCE_BALANCE='1',
                  GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
ROOT = Path(__file__).resolve().parents[1]
ENGINE = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-211-gate-ordinal-chances-engine'   # 211's build
os.environ['GAIA_ENGINE_COPY'] = str(ENGINE)
sys.path[:0] = [str(ENGINE), str(ROOT/'python'), str(ROOT/'tools')]
run_dir, seat = Path(sys.argv[1]), int(sys.argv[2])
max_round = int(sys.argv[3]) if len(sys.argv) > 3 else 6
conds_mode = len(sys.argv) > 4 and sys.argv[4] == 'conds'
explain_steps = {int(s) for s in sys.argv[5].split(',')} if len(sys.argv) > 5 and sys.argv[4] == 'explain' else set()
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
from gaia_rl._native import evaluation_facts_json  # noqa: E402
from faction_teachers.clock import AdaptiveClock  # noqa: E402

comparisons = clock_spec.pop('comparisons', None)
clock_spec.pop('preset', None)
if spec.get('comparisons') is not None:
    comparisons = spec['comparisons']
if os.environ.get('GAIA229_COMPARISONS'):
    comparisons = int(os.environ['GAIA229_COMPARISONS'])
horizon = None
if comparisons is not None:
    import budget_teacher
    budget_teacher.install(comparisons, max_seconds=spec.get('max_seconds'))
    horizon = int(os.environ['GAIA229_HORIZON']) if os.environ.get('GAIA229_HORIZON') else spec.get('horizon_incomes')
    if horizon is not None:
        budget_teacher.set_horizon(horizon)
clock = AdaptiveClock(**clock_spec)
module, _, attribute = spec['factory'].partition(':')
teacher = getattr(import_module(module), attribute)(
    result['seed'], target_seconds=clock.target_seconds, maximum_seconds=clock.long_seconds,
    adaptive_clock=clock, **spec['kwargs'])
import teacher_patches  # noqa: E402
if os.environ.get('GAIA229_OWN_LIMIT'):
    teacher_patches.OWN_MOVE_LIMIT = int(os.environ['GAIA229_OWN_LIMIT'])
print(f"settings comparisons {comparisons} horizon {horizon if comparisons is not None else None} "
      f"own_limit {teacher_patches.OWN_MOVE_LIMIT}")

import four_factions.preparation as prep  # noqa: E402
LEAVES = []
SUBTERM_KEYS = ('vp', 'standings', 'research', 'materials', 'income', 'buildings', 'ships', 'taklons', 'gaia',
                'expansion', 'research_options', 'advanced', 'tiles')


def leaf_subterms(state, actor):
    from four_factions import value as vv
    player = state['players'][actor]
    horizon = max(0, 6 - state['round'])
    income = vv.production(state, player, include_booster=False)
    future = dict(zip(vv.RESOURCE_KEYS, income[:4]))
    t = {'vp': player['vp'], 'standings': vv.standings(state, actor),
         'research': 4 * sum(max(0, level - 2) for level in player['research_tracks'].values())}
    resources, power = player['resources'], player['resources']['power']
    if horizon:
        t['materials'] = vv.materials(resources) + vv.power_value(power) + (
            .6 if player['faction'] == 'Terrans' else .2) * power['gaia_forming']
    else:
        t['materials'] = sum(resources[k] for k in ('ore', 'credits', 'knowledge')) / 3 + (
            power['bowl3'] + 3 * (power['brainstone'] == 'Area3')) / 3
    t['income'] = .7 * horizon * (vv.materials(future) + .5 * income[4] + .4 * income[5] + income[6])
    if horizon and (player['passed'] or state['round'] == 0):
        booster = vv.INCOME['boosters'].get(str(player['booster']), [0] * 7)
        t['income'] += .7 * (vv.materials(dict(zip(vv.RESOURCE_KEYS, booster[:4]))) + .5 * booster[4] + .4 * booster[5])
    t['buildings'] = min(horizon, 2) * 2 * len(player['structures'])
    t['ships'] = min(horizon, 2) * 2 * len(player['explored_ships'])
    t['taklons'] = 0
    if player['faction'] == 'Taklons' and any(s['kind'] == 'PlanetaryInstitute' for s in player['structures']):
        owners = {b['owner'] for c, cell in state['board']['hexes'].items()
                  if any(vv.distance(c, s['hex']) <= 2 for s in player['structures'])
                  for b in cell['structures'] if b['owner'] != actor}
        t['taklons'] = horizon * min(2, len(owners))
    t['gaia'] = vv.gaia_value(state, player)
    home = None
    if horizon:
        from faction_teachers.profiles import profiles
        prof = profiles().get(player['faction'])
        home = prof.home if prof is not None else None
    t['expansion'] = vv.expansion_value(state, player, home=home) if horizon and home is not None else 0
    t['research_options'] = vv.research_options(state, player)
    t['advanced'] = sum(vv.advanced_option(state, player, tile) for tile in player['advanced_tech_tiles'])
    active = set(player['tech_tiles']) - set(player['covered_tech_tiles'])
    t['tiles'] = .5 * horizon * len(active - {2, 3, 5, 4, 7, 9, 11, 13})
    return {k: float(v) for k, v in t.items()}


_inner_leaf = prep.leaf_value


def _recording_leaf(snapshot, actor, root_player, *a, **kw):
    value = _inner_leaf(snapshot, actor, root_player, *a, **kw)
    try:
        state = snapshot['state']
        phase = state['phase']
        ended = isinstance(phase, dict) and 'Ended' in phase
        ctx = teacher_patches._own.get('ctx')
        if ended:
            stop = 'game_end'
        elif ctx is not None and ctx['n'] >= teacher_patches.OWN_MOVE_LIMIT:
            stop = 'own_limit'
        elif teacher_patches._charge.get('active'):
            stop = 'round4'
        else:
            stop = 'horizon'
        rec = {'value': float(value), 'round': state['round'], 'ended': ended, 'stop': stop, 'used': False}
        try:
            rec['sub'] = {} if ended else leaf_subterms(state, actor)
        except Exception as exc:  # noqa: BLE001
            rec['subterms_error'] = repr(exc)[:120]
        LEAVES.append(rec)
    except Exception:  # noqa: BLE001
        pass
    return value


prep.leaf_value = _recording_leaf

env = Environment(result['seed'], 2000)
teacher.bind(env)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(line) for line in f]
PREFIX = 'conservation blocked: '


def outside_power(state):
    facts = json.loads(evaluation_facts_json(json.dumps(state), seat))['federation']
    return sum(b['power'] for b in facts['buildings'])


def atype(c):
    a = c.get('action')
    return a.get('type', '') if isinstance(a, dict) else str(a)[:20]


def blocked_reasons(scores, gains):
    blocked, missing = {}, []
    for i in gains:
        if i < len(scores):
            reason = str(scores[i][1]) if len(scores[i]) > 1 else ''
            if reason.startswith(PREFIX) or (isinstance(scores[i][0], float) and math.isinf(scores[i][0])):
                blocked[i] = reason[len(PREFIX):][:70] if reason.startswith(PREFIX) else reason[:70]
        else:
            missing.append(i)
    return blocked, missing


def rechoose(cond, snapshot):
    import round_queue
    import teacher_patches as tp
    save, saved_audit = copy.deepcopy(teacher.memory), teacher.last_audit
    old_prune = tp.prune_indices
    try:
        if cond in ('clear_queue', 'both'):
            (teacher.memory.get(round_queue.KEY) or {}).pop(str(seat), None)
        if cond in ('prune_off', 'both'):
            tp.prune_indices = lambda snapshot: set()
        LEAVES.clear()
        _, idx = teacher.choose(snapshot)
        rechoose.audit = teacher.last_audit or {}
        scores_c = rechoose.audit.get('scores') or []
    finally:
        tp.prune_indices = old_prune
        teacher.memory, teacher.last_audit = save, saved_audit
    return idx, scores_c


tot = Counter()
conds = defaultdict(Counter)
by_round = defaultdict(Counter)
start_power = {}
dec_reasons = Counter()
open_missed = []
miss_lines = []
miss_diffs = defaultdict(list)
lines = []


def fmt(x):
    return f'{x:.3f}' if isinstance(x, float) else 'NA'


def explain_block(rnd, row, cls, cands, gains, snap):
    idx_c, scores_c = rechoose('clear_queue', snap)
    audit = rechoose.audit
    print(f"explain R{rnd} step {row['step']} cls {cls} recorded {atype(cands[row['index']])} "
          f"rechosen {atype(cands[idx_c])} idx {idx_c}")
    print(f"  audit keys {sorted(audit)}")
    for k, v in audit.items():
        if not isinstance(v, (list, dict)):
            print(f'  audit {k} = {str(v)[:200]}')
    plans = audit.get('plans')
    for p in (list(plans.items()) if isinstance(plans, dict) else list(plans or []))[:8]:
        if isinstance(p, dict):
            print(f"  plan goal {p.get('goal')} family {p.get('family')} first {p.get('first')} complete {p.get('complete')} value {p.get('value')}")
            if p.get('complete') is not True or p.get('value') is None:
                print('    terms skipped (incomplete)')
                continue
            try:
                from four_factions.value import materials, power_value
                ep = p['end_player']
                h = max(0, 6 - p['end_round'])
                vp = ep['vp']
                research = 4 * sum(max(0, l - 2) for l in ep['research_tracks'].values())
                mats = materials(ep['resources']) + power_value(ep['resources']['power']) if h else 0
                buildings = min(h, 2) * 2 * len(ep['structures'])
                ships = min(h, 2) * 2 * len(ep.get('explored_ships', []))
                known = vp + research + mats + buildings + ships
                rest = None if p.get('value') is None else p['value'] - known
                rest_s = 'NA' if rest is None else f'{rest:.2f}'
                print(f"    terms end_round {p.get('end_round')} decisions {p.get('decisions')} goal_acquired {p.get('goal_acquired')} "
                      f"vp {vp} research {research} materials {mats:.2f} buildings {buildings} ({len(ep['structures'])}) "
                      f"ships {ships} rest(income·standings·expansion·gaia·tiles) {rest_s}")
                res = {k: ep['resources'][k] for k in ('ore', 'credits', 'knowledge', 'qic') if k in ep['resources']}
                print(f"    kinds {dict(Counter(str(s.get('kind')) for s in ep['structures']))} res {res}")
                print("    moves " + ' '.join(f"R{a['round']}:{atype({'action': a['action']})}" for a in p.get('actions', [])[:14]))
                loss = p.get('fixed_opening_utility_loss', 0) or 0
                match = next((r for r in LEAVES if not r['used'] and r['round'] == p['end_round']
                              and abs(r['value'] - loss - p['value']) < 1e-6), None)
                root_round = snap['state']['round']
                if match is None:
                    print(f"    stop unmatched start_round {root_round} end_round {p['end_round']} "
                          f"incomes_crossed {p['end_round'] - root_round}")
                    print('    rest_split NA unmatched leaf')
                else:
                    match['used'] = True
                    print(f"    stop {match['stop']} start_round {root_round} end_round {p['end_round']} "
                          f"incomes_crossed {p['end_round'] - root_round}")
                    if 'subterms_error' in match or 'sub' not in match:
                        print(f"    rest_split NA {match.get('subterms_error', 'no subterms')}")
                    else:
                        s = match['sub']
                        other = p['value'] - sum(s.values()) if s else None
                        if not s:
                            print('    rest_split NA game ended')
                        else:
                            print(f"    rest_split income {s['income']:.2f} standings {s['standings']:.2f} "
                                  f"expansion {s['expansion']:.2f} gaia {s['gaia']:.2f} tiles {s['tiles']:.2f} "
                                  f"research_options {s['research_options']:.2f} advanced {s['advanced']:.2f} "
                                  f"taklons {s['taklons']:.2f} other {other:.2f}")
            except Exception as exc:
                print(f'    terms error {exc!r}')
        else:
            print(f'  plan {repr(p)[:300]}')
    blocked_c, missing_c = blocked_reasons(scores_c, gains)
    opened_c = [i for i in gains if i not in blocked_c and i not in missing_c]

    def val(i):
        v = scores_c[i][0] if i < len(scores_c) else None
        return v if isinstance(v, (int, float)) and math.isfinite(v) else float('-inf')
    order = sorted(range(len(scores_c)), key=lambda i: -val(i))
    best = max(opened_c, key=val) if opened_c else None
    show = list(order[:8]) + [i for i in (idx_c, best) if i is not None and i not in order[:8]]
    for i in show:
        rank = order.index(i) + 1 if i in order else -1
        print(f"  rank {rank} idx {i} type {atype(cands[i])} val {fmt(scores_c[i][0] if i < len(scores_c) else None)} "
              f"gain {gains.get(i, 0)} blocked {'yes' if i in blocked_c else 'no'} "
              f"reason {str(scores_c[i][1:] if i < len(scores_c) else 'missing')[:90]}")
    found = False
    for name, i in (('chosen', idx_c), ('best_gain', best)):
        if i is None:
            continue
        print(f"  {name} idx {i} score {repr(scores_c[i] if i < len(scores_c) else None)[:400]}")
        for k, v in audit.items():
            if k != 'scores' and isinstance(v, (list, dict)):
                try:
                    e = v[i] if isinstance(v, list) else v.get(i, v.get(str(i)))
                except Exception:  # noqa: BLE001
                    e = None
                if e is not None and isinstance(v, (list, dict)) and (isinstance(v, dict) or len(v) == len(cands)):
                    found = True
                    print(f'    {k}[{i}] {repr(e)[:400]}')
    if not found:
        print(f'  breakdown none; audit keys {sorted(audit)}')
    print(f"explain_check chosen_is_top {bool(order) and val(idx_c) == val(order[0])}")


snapshot = json.loads(env.snapshot_json())
for row in rows:
    state = snapshot['state']
    rnd = state['round']
    if rnd > max_round:
        break
    if rnd not in start_power and 'ActionPhase' in str(state['phase']):
        start_power[rnd] = outside_power(state)
    if snapshot.get('player') == seat:
        _, index = teacher.choose(snapshot)
        if 'ActionPhase' in str(state['phase']):
            audit = teacher.last_audit or {}
            scores = audit.get('scores') or []
            cands = snapshot['candidates']
            did = snapshot['decision_id']
            now = outside_power(state)
            gains = {}
            for i, c in enumerate(cands):
                t = atype(c)
                if t in ('Pass', 'FreeAction', 'FormFederation') or 'Research' == t:
                    continue
                try:
                    after = json.loads(env.preview_state_json(did, i))
                except Exception as e:  # noqa: BLE001
                    tot['preview_error'] += 1
                    continue
                g = outside_power(after) - now
                if g > 0:
                    gains[i] = g
            blocked, missing = blocked_reasons(scores, gains)
            opened = [i for i in gains if i not in blocked and i not in missing]
            rec = row['index']
            rec_gain = gains.get(rec, 0)
            cls = ('no_cand' if not gains else 'open' if opened else 'missing_only' if missing else 'all_blocked')
            if row['step'] in explain_steps:
                explain_block(rnd, row, cls, cands, gains, snapshot)
            if conds_mode and cls == 'all_blocked':
                formed_dec = atype(cands[rec]) == 'FormFederation'
                op = {}
                sfx = [''] if formed_dec else ['', '_nf']
                for cond in ('clear_queue', 'prune_off', 'both'):
                    cc = conds[cond]
                    op[cond] = False
                    try:
                        idx_c, scores_c = rechoose(cond, snapshot)
                    except Exception:  # noqa: BLE001
                        for s in sfx:
                            cc['n' + s] += 1
                            cc['error' + s] += 1
                        continue
                    blocked_c, missing_c = blocked_reasons(scores_c, gains)
                    opened_c = [i for i in gains if i not in blocked_c and i not in missing_c]
                    op[cond] = bool(opened_c)
                    for s in sfx:
                        cc['n' + s] += 1
                        cc['opened' + s] += bool(opened_c)
                        cc['chose_gain' + s] += gains.get(idx_c, 0) > 0
                        cc['len_mismatch' + s] += len(scores_c) != len(cands)
                    if opened_c:
                        cc['pick:' + atype(cands[idx_c])] += 1
                        if gains.get(idx_c, 0) == 0:
                            cc['miss_pick:' + atype(cands[idx_c])] += 1
                            v = scores_c[idx_c][0] if idx_c < len(scores_c) else None
                            top = max(opened_c, key=lambda i: scores_c[i][0] if i < len(scores_c) else float('-inf'))
                            vt = scores_c[top][0] if top < len(scores_c) else None
                            ok = isinstance(v, float) and isinstance(vt, float) and math.isfinite(v) and math.isfinite(vt)
                            diff = v - vt if ok else None
                            if diff is not None:
                                miss_diffs[cond].append(diff)
                            miss_lines.append(
                                f"    miss {cond} R{rnd} step {row['step']} chose {atype(cands[idx_c])} val {fmt(v)}; "
                                f"best open {atype(cands[top])} gain {gains[top]} val {fmt(vt)} diff {fmt(diff)} "
                                f"({len(opened_c)} open){' formed' if formed_dec else ''}")
                    else:
                        for r in set(blocked_c.values()):
                            cc['left:' + r] += 1
                qo, po = op['clear_queue'], op['prune_off']
                for s in sfx:
                    jj = conds['joint']
                    jj['n' + s] += 1
                    jj['q_only' + s] += qo and not po
                    jj['p_only' + s] += po and not qo
                    jj['q_and_p' + s] += qo and po
                    jj['union' + s] += qo or po
                    jj['both_only' + s] += op['both'] and not qo and not po
                    jj['both_closed_single_open' + s] += (not op['both']) and (qo or po)
            tot['decisions'] += 1
            tot['agree'] += index == rec
            tot['len_mismatch'] += len(scores) != len(cands)
            tot[cls] += 1
            br = by_round[rnd]
            br['dec'] += 1
            br[cls] += 1
            br['chosen_gain'] += rec_gain
            if cls == 'all_blocked':
                for r in set(blocked.values()):
                    dec_reasons[r] += 1
            if atype(cands[rec]) == 'FormFederation':  # debate 1/1 (E931): the goal itself, never a miss
                tot['formed'] += 1
                br['formed'] += 1
                tot['formed_' + cls] += 1
            elif opened:
                best = max(gains[i] for i in opened)
                br['best_open_sum'] += best
                if rec_gain < best:
                    tot['open_chosen_less'] += 1
                    br['open_chosen_less'] += 1
                    top = max(opened, key=lambda i: gains[i])
                    open_missed.append(f"  R{rnd} step {row['step']} chose {atype(cands[rec])} gain {rec_gain}; "
                                       f"open best {atype(cands[top])} gain {best} ({len(opened)} open)")
            if atype(cands[rec]) == 'Pass':
                res = state['players'][seat]['resources']
                lines.append(f"  pass R{rnd} ore {res.get('ore')} credits {res.get('credits')} qic {res.get('qic')}: "
                             f"{cls} cands {len(gains)} open {len(opened)} "
                             f"blocked {dict(Counter(blocked.values()).most_common(3))}")
    before = snapshot
    env.step(row['decision_id'], row['index'])
    snapshot = json.loads(env.snapshot_json())
    teacher.observe(before, row['index'], snapshot)

end_state = snapshot['state']
print(f"{run_dir.name[4:7]} s{seat} {result['factions'][seat]} {dict(tot)}")
print(f"  outside power at round start {dict(sorted(start_power.items()))}, at stop {outside_power(end_state)}")
for cond, cc in conds.items():
    print(f"  conds {cond} {({k: v for k, v in cc.items() if not k.startswith(('left:', 'pick:', 'miss_pick:'))})}")
    if cond == 'joint':
        continue
    print(f"    left {dict(Counter({k[5:]: v for k, v in cc.items() if k.startswith('left:')}).most_common(6))}")
    print(f"    pick { {k[5:]: v for k, v in cc.items() if k.startswith('pick:')} }")
    print(f"    miss_pick { {k[10:]: v for k, v in cc.items() if k.startswith('miss_pick:')} }")
    md = sorted(miss_diffs[cond])
    if md:
        q = [md[0], md[(len(md) - 1) // 4], md[(len(md) - 1) // 2], md[3 * (len(md) - 1) // 4], md[-1]]
        print(f"    miss_diff n={len(md)} min/p25/median/p75/max {[round(x, 3) for x in q]}")
    else:
        print('    miss_diff n=0')
for ml in miss_lines:
    print(ml)
for rnd in sorted(by_round):
    print(f"  R{rnd} {dict(by_round[rnd])}")
print('  all-blocked decisions by reason (each reason once per decision):')
for r, n in dec_reasons.most_common():  # debate 1/1 memo: every reason, every missed decision
    print(f'    {n:4d}  {r}')
print(f'  open but a smaller gain chosen, FormFederation excluded (all {len(open_missed)}):')
print('\n'.join(open_missed))
print('\n'.join(lines))
