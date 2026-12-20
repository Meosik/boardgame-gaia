"""213 (E854 follow-up, codex clean): game 204 (one game) Mine and TradingStation candidates, current income (next x 0.7).
Stock term split: credits / ore (base 1 or 2 ore vs extra = terraforming) / QIC / knowledge (uncapped), balance cap,
and what the 3 follow-up moves add. Federation progress (fed_progress3) split: raw power, component cap,
unconnectable (fed_next), satellite burden, remaining cap, goal cap. Machinery as scratch_212.
"""
import collections
import gzip
import importlib
import json
import os
import sys
import time
from pathlib import Path

RUN = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-204-gimt-e823-one-game'
HERE = Path(__file__).resolve().parents[1]
os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_RESOURCE_BALANCE='1', GAIA_FEDERATION_SATELLITE_CAP='4,5',
                  GAIA_FEDERATION_ONE_ROUTE='1')
sys.path[:0] = [str(RUN.parent/(RUN.name + '-engine')), str(HERE/'baseline-teacher-20260917'), str(HERE/'tools')]
from gaia_rl import Environment
import explain_decision as ed
import fast_teacher
import teacher_patches as tp

LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else 300
game = next(RUN.glob('pair-*/game-*'))
fast_teacher.install()
import budget_teacher
import guide_value as gv
v = tp._value
CH = 1.5
REC = collections.Counter()
DEPTH = [0]
BASE_ORE = {'Mine': 1, 'TradingStation': 2}


def wrap(mod, name, label=None):
    f = getattr(mod, name)

    def g(*a, **k):
        DEPTH[0] += 1
        try:
            r = f(*a, **k)
        finally:
            DEPTH[0] -= 1
        if DEPTH[0] == 1 and isinstance(r, (int, float)):
            REC[label or name] += r
        return r
    setattr(mod, name, g)


_bm = gv.balanced_materials


def balanced_materials(state, resources, *a, **k):
    r = _bm(state, resources, *a, **k)
    if DEPTH[0] == 2:     # called from guide_potential through wrap()
        for key in gv.CHARGE:
            REC['raw_' + key] += gv.to_vp(state, gv.CHARGE[key]*resources.get(key, 0))
        REC['cap'] += r - gv.materials(state, resources)
    return r


gv.balanced_materials = balanced_materials
wrap(gv, 'balanced_materials', 'stock')
wrap(gv, 'materials', 'stock')
for n in ('research_value', 'power_value', 'ships_value', 'green_tokens_value'):
    wrap(gv, n)
for n in ('standings', 'gaia_value', 'expansion_value', 'research_options'):
    wrap(v, n)
for n in ('endgame_stock_vp', 'lf_power_value', 'former_qic_value', 'income_term', '_booster_value',
          'booster_pass_vp', 'colony_options', 'lf_research_options', 'federation_progress',
          'lf_leech_value', 'leech_value', '_guide_tiles'):
    if hasattr(tp, n):
        wrap(tp, n)

_fp3 = tp._federation_progress3
SPLIT_UNCONN = '--split' in sys.argv
FREE, BIG = int(os.environ.get('SPLIT_FREE', '12')), 99


def _plan_held(state, player, left, limit, caps, enough):
    """teacher_patches._fed_next with the satellite limit, caps and threshold replaced."""
    import fed_reach
    power = {str(s['hex']): tp._fed_power(player, s, state) for s in left}
    board = state['board']
    federated = {str(h) for h in player.get('federated_hexes') or ()}
    closed = federated | {str(n) for h in federated for n in tp._hex_neighbors(h)}
    closed |= {str(c) for c in (board.get('spaceship_tiles') or {}).values()}
    space = [h for h, c in board['hexes'].items() if not c.get('planet') and not c.get('structures') and h not in closed]
    count = max(0, tp.FED_PROGRESS_GOAL - tp._federations_formed(player))
    feds = fed_reach.plan(space, power, limit, enough, count, tp._fed_two_cap(state, player, power), caps)
    return sum(f[0] for f in feds)


def federation_progress3(state, player, left, capped, weight, federated=frozenset()):
    r = _fp3(state, player, left, capped, weight, federated)
    thr = tp._fed_threshold(player)
    formed = tp._federations_formed(player)
    remaining = max(0, tp.FED_PROGRESS_GOAL - formed)
    raw = sum(tp._fed_power(player, s, state) for s in left)
    total = tp._capped_components(state, player, left, capped, thr)
    held, sats, limit = total, 0, 0
    if tp._guide.get('fed_next') and remaining and left and player['faction'] not in tp.FED_TS_FIRST_EXCEPT:
        held, sats, limit = tp._fed_next(state, player, {str(s['hex']): tp._fed_power(player, s, state) for s in left})
        if SPLIT_UNCONN:
            # codex debate 1/1: held-total mixes satellite budget/caps, the per-plan threshold and connectivity.
            # Telescoping split: held-free (limit FREE, no caps) = satellite limits; free-big (enough BIG) = plan threshold;
            # big-total = connectivity against the component-capped total.
            free = _plan_held(state, player, left, FREE, None, thr)
            big = _plan_held(state, player, left, FREE, None, BIG)
            REC['u_satlim'] += gv.to_vp(state, tp.FED_PROGRESS_PER_POWER*(held-free))
            REC['u_thr'] += gv.to_vp(state, tp.FED_PROGRESS_PER_POWER*(free-big))
            REC['u_conn'] += gv.to_vp(state, tp.FED_PROGRESS_PER_POWER*(big-total))
    near = held - (sats/(limit+1) if sats else 0)
    open_share = min(near, remaining*thr)
    goal = min(formed*thr + total, tp.FED_PROGRESS_GOAL*thr)
    w1 = weight - 1
    P = tp.FED_PROGRESS_PER_POWER
    parts = {'f_raw': weight*raw, 'f_compcap': weight*(total-raw), 'f_unconn': held-total,
             'f_sat': near-held, 'f_remcap': open_share-near,
             'f_goalcap': w1*(goal-formed*thr-total), 'f_formed': w1*formed*thr}
    for key, x in parts.items():
        REC[key] += gv.to_vp(state, P*x)
    REC['n_sats'] += sats
    return r


tp._federation_progress3 = federation_progress3
_gp = tp.guide_potential


def terms(state, seat, home):
    REC.clear()
    DEPTH[0] = 1
    try:
        tot = _gp(state, seat, home=home)
    finally:
        DEPTH[0] = 0
    out = dict(REC)
    out['vp'] = state['players'][seat]['vp']
    main = ('stock', 'research_value', 'power_value', 'ships_value', 'green_tokens_value', 'standings', 'gaia_value',
            'expansion_value', 'research_options', 'endgame_stock_vp', 'lf_power_value', 'former_qic_value',
            'income_term', '_booster_value', 'booster_pass_vp', 'colony_options', 'lf_research_options',
            'federation_progress', 'lf_leech_value', 'leech_value', '_guide_tiles', 'vp')
    out['misc'] = tot - sum(out.get(k, 0) for k in main)
    return out


def is_action(st):
    phase = st['phase']
    return phase == 'ActionPhase' or (isinstance(phase, dict) and 'ActionPhase' in phase)


def target(c):
    a = c['action']
    if not isinstance(a, dict):
        return None
    t = a.get('type')
    if t == 'Upgrade':
        to = a.get('to')
        return next(iter(to)) if isinstance(to, dict) else to
    if t in ('Build', 'BuildMine', 'Mine'):
        return 'Mine'
    return None


def settle(e):
    for _ in range(10):
        s = json.loads(e.snapshot_json())
        texts = [json.dumps(x['action']) for x in s['candidates']]
        if not any(w in t.lower() for t in texts for w in ('leech', 'decline', 'chargepower', 'charge')):
            return e, s
        k = next((j for j, t in enumerate(texts) if 'decline' in t.lower() or '"accept": false' in t), 0)
        e = e.fork(s['decision_id'], k)
    return e, json.loads(e.snapshot_json())


def followup(e, s, seat, home):
    for _ in range(3):
        types = [x['action'].get('type') if isinstance(x['action'], dict) else str(x['action']) for x in s['candidates']]
        if s['player'] != seat or not types or 'Pass' in types:
            break
        best = None
        for j in range(len(types)):
            e2, s2 = settle(e.fork(s['decision_id'], j))
            p = _gp(s2['state'], seat, home=home)
            if best is None or p > best[0]:
                best = (p, e2, s2)
        e, s = best[1], best[2]
    return e, s


def diff(a, b):
    return {k: (b.get(k, 0)-a.get(k, 0))*CH for k in set(a) | set(b)}


_, seed, a_seats = ed.actor_at(game, 0)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]

t0 = time.time()
recs = []
stopped = False
for arm in ('A', 'B'):
    seats = [s for s in range(4) if (s in a_seats) == (arm == 'A')]
    spec = ed.load_spec(game, arm, None)
    budget_teacher.install(spec.get('comparisons', 2))
    budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
    module, _, name = spec['factory'].partition(':')
    getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
    homes = {}
    env = Environment(seed, 2000)
    for step, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        st = snap['state']
        seat = snap['player']
        if step == 0:
            for s_ in seats:
                fac = st['players'][s_]['faction']
                homes[s_] = None
                if fac not in v.HOME:
                    from faction_teachers.profiles import profiles
                    homes[s_] = profiles()[fac].home
        if seat in seats and is_action(st) and st['round'] >= 1 and snap['candidates']:
            idx = [(i, target(c)) for i, c in enumerate(snap['candidates']) if target(c) in BASE_ORE]
            if idx:
                if time.time()-t0 > LIMIT:
                    stopped = True
                    break
                home = homes[seat]
                t_b = terms(st, seat, home)
                for i, kind in idx:
                    e1, s1 = settle(env.fork(row['decision_id'], i))
                    t_i = terms(s1['state'], seat, home)
                    _, s2 = followup(e1, s1, seat, home)
                    t_a = terms(s2['state'], seat, home)
                    r0 = st['players'][seat]['resources']
                    r1 = s1['state']['players'][seat]['resources']
                    spent = {k: r0.get(k, 0)-r1.get(k, 0) for k in ('ore', 'credits', 'qic')}
                    recs.append(dict(round=st['round'], kind=kind, real=(row['index'] == i), spent=spent,
                                     imm=diff(t_b, t_i), fol=diff(t_i, t_a), all=diff(t_b, t_a)))
        env.step(row['decision_id'], row['index'])
    if stopped:
        break

print(f'candidates {len(recs)} real {sum(r["real"] for r in recs)} seconds {time.time()-t0:.0f}'
      + (' STOPPED (limit)' if stopped else ''))


def mean(rs, f):
    return sum(f(x) for x in rs)/len(rs) if rs else 0.0


for kind in BASE_ORE:
    print(f'== {kind}: immediate (build only) stock split | follow-up | fed split (charges) ==')
    for r in range(1, 7):
        rs = [x for x in recs if x['round'] == r and x['kind'] == kind]
        if not rs:
            continue
        g = lambda key, part='imm': mean(rs, lambda x: x[part].get(key, 0))

        def ore_split(x, base):
            o = x['imm'].get('raw_ore', 0)
            sp = x['spent']['ore']
            return o*min(1, base/sp) if (sp > 0 and base) else (o if base else 0)
        base_ore = mean(rs, lambda x: ore_split(x, BASE_ORE[kind]))
        tf_ore = g('raw_ore') - base_ore
        print(f'R{r} n{len(rs)} real{sum(x["real"] for x in rs)} stock(all) {g("stock", "all"):+.1f}'
              f' | imm stock {g("stock"):+.1f} = credits {g("raw_credits"):+.1f} ore-base {base_ore:+.1f}'
              f' ore-extra {tf_ore:+.1f} qic {g("raw_qic"):+.1f} know {g("raw_knowledge"):+.1f} cap {g("cap"):+.1f}'
              f' | spent ore {mean(rs, lambda x: x["spent"]["ore"]):.2f} cr {mean(rs, lambda x: x["spent"]["credits"]):.2f}'
              f' qic {mean(rs, lambda x: x["spent"]["qic"]):.2f}'
              f' | follow-up stock {g("stock", "fol"):+.1f}')
        print(f'    fed(all) {g("federation_progress", "all"):+.1f} = raw {g("f_raw", "all"):+.1f} compcap {g("f_compcap", "all"):+.1f}'
              f' unconn {g("f_unconn", "all"):+.1f} sat {g("f_sat", "all"):+.1f} remcap {g("f_remcap", "all"):+.1f}'
              f' goalcap {g("f_goalcap", "all"):+.1f} formed {g("f_formed", "all"):+.1f}'
              f' | sats {g("n_sats", "all")/CH:+.2f} | fed(imm) {g("federation_progress"):+.1f}'
              + (f' | unconn = satlim {g("u_satlim", "all"):+.1f} thr {g("u_thr", "all"):+.1f} conn {g("u_conn", "all"):+.1f}'
                 if SPLIT_UNCONN else ''))
