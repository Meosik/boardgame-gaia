"""204 step N: live guide_potential split, pass vs mine -3,1, E828."""
import gzip
import importlib
import json
import os
import sys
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

STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 226
want = sys.argv[2:] or ['Pass', '-3,1']
game = next(RUN.glob('pair-*/game-*'))

# Build the seat's teacher as explain_decision does (installs the patches and _guide flags).
fast_teacher.install()
import budget_teacher
actor, seed, a_seats = ed.actor_at(game, STEP)
arm = 'A' if actor in a_seats else 'B'
spec = ed.load_spec(game, arm, None)
budget_teacher.install(spec.get('comparisons', 2))
budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
module, _, name = spec['factory'].partition(':')
teacher = getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))

env = Environment(seed, 2000)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]
for row in rows[:STEP]:
    env.step(row['decision_id'], row['index'])
snap = json.loads(env.snapshot_json())
player0 = snap['state']['players'][actor]
fac = player0['faction']
v = tp._value
gv = __import__('guide_value')

print('arm', arm, 'seat', actor, fac, 'round', snap['state']['round'])
print('guide', {k: tp._guide.get(k) for k in ('track_income', 'resource_balance', 'ore_credit', 'lf_frozen',
                                               'endgame_prices', 'qic_reach', 'lf_tables', 'former_qic',
                                               'charge_vp', 'lf_more', 'lf_tiles')})
print('parts', {x: tp._part(player0, x) for x in ('track_income', 'mj01', 'endgame_prices')})
print('value.potential is guide_potential:', v.potential is tp.guide_potential)
import four_factions.preparation as prep
chain, fn = [], prep.leaf_value
while fn is not None and len(chain) < 8:
    chain.append(f'{getattr(fn, "__module__", "?")}.{getattr(fn, "__qualname__", fn)}')
    fn = getattr(fn, '__wrapped__', None)
print('leaf_value chain', chain)


def r(x):
    return round(x, 2)


def split(state):
    player = state['players'][actor]
    horizon = max(0, 6-state['round'])
    g = tp._guide
    home = None
    if fac not in v.HOME:
        from faction_teachers.profiles import profiles
        home = profiles()[fac].home
    t = {'vp': player['vp'], 'standings': v.standings(state, actor)}
    end = not horizon and (g['endgame_prices'] or tp._part(player, 'endgame_prices'))
    raw = v.production(state, player, include_booster=False)
    if end:
        t['research'] = tp.endgame_stock_vp(player)
        t['stock'] = t['power'] = t['former_qic'] = 0.0
    else:
        t['research'] = gv.research_value(state, player)
        if g.get('resource_balance'):
            t['stock'] = gv.balanced_materials(state, player['resources'], raw[0], gv.credit_ratio(player),
                                               credit_income=raw[1] if g.get('ore_credit') else None)
        else:
            t['stock'] = gv.materials(state, player['resources'])
        t['power'] = tp.lf_power_value(state, player) if g['lf_frozen'] else gv.power_value(state, player)
        t['former_qic'] = tp.former_qic_value(state, player) if g.get('former_qic') else 0.0
    bs = gaia = 0.0
    if horizon:
        pw = player['resources']['power']
        bs = {'Area1': .5, 'Area2': 1.5, 'Area3': 4.2, 'Gaia': 0, None: 0}[pw['brainstone']]
        if not g['lf_frozen']:
            gaia = (.6 if fac == 'Terrans' else .2)*pw['gaia_forming']
    t['brainstone'], t['gaia_forming'] = bs, gaia
    adj = list(raw)
    ti = g['track_income']
    if ti is False and tp._part(player, 'track_income'):
        ti = 'sweet'
    if ti == 'sweet':
        adj = [a-b for a, b in zip(raw, tp._track_income_excess(state, player))]
    elif not ti:
        adj = [a-b for a, b in zip(raw, tp._track_income(state, player))]
    t['income'] = gv.incomes_value(state, adj)
    booster = 0.0
    if horizon and (player['passed'] or state['round'] == 0):
        booster = tp._booster_value(state, player, player['booster'])
    elif horizon and tp._action_phase(state):
        booster = max((tp._booster_value(state, player, b) for b in state['boosters']), default=0)
    t['booster'] = booster
    t['pass_vp'] = (tp.booster_pass_vp(state, player)
                    if state['round'] >= 1 and not player['passed'] and tp._action_phase(state) else 0.0)
    t['planets'] = gv.planet_value(state)*len(player['structures'])
    t['ships'] = (gv.ships_value(state, player) + gv.green_tokens_value(state, player) if g['lf_tables']
                  else gv.ship_value(state)*len(player['explored_ships']))
    tak = 0.0
    if (not g['lf_frozen'] and fac == 'Taklons'
            and any(s['kind'] == 'PlanetaryInstitute' for s in player['structures'])):
        owners = {b['owner'] for c, cell in state['board']['hexes'].items()
                  if any(v.distance(c, s['hex']) <= 2 for s in player['structures'])
                  for b in cell['structures'] if b['owner'] != actor}
        tak = horizon*min(2, len(owners))
    t['taklons_pi'] = tak
    if g['lf_frozen']:
        t['colony'] = tp.colony_options(state, player, home=home)
        t['research_opts'] = tp.lf_research_options(state, player)
        t['federation'] = tp.federation_progress(state, player)
        t['leech'] = tp.lf_leech_value(state, player)
    else:
        reach = player
        if not g['qic_reach']:
            reach = {**player, 'resources': {**player['resources'], 'qic': 0}}
        t['gaia_value'] = v.gaia_value(state, reach)
        t['expansion'] = v.expansion_value(state, reach, home=home) if horizon else 0
        if g['lf_more']:
            t['research_opts'] = tp.lf_research_options(state, player)
            t['federation'] = tp.federation_progress(state, player)
            t['leech'] = tp.leech_value(state, player)
        else:
            t['research_opts'] = v.research_options(state, player)
    t['tiles'] = tp._guide_tiles(state, player, horizon)
    total = tp.guide_potential(state, actor, home=home)
    t = {k: r(x) for k, x in t.items()}
    t['rest'] = r(total-sum(t.values()))
    t['TOTAL'] = r(total)
    res = player['resources']
    cratio = gv.credit_ratio(player)
    extra = {'credit_ratio': cratio,
             'booster_max_all': max((tp._booster_value(state, player, b) for b in state['boosters']), default=0)
             if horizon else 0,
             'pass_vp_raw': tp.booster_pass_vp(state, player) if state['round'] >= 1 else 0,
             'credit_cap': cratio*(res['ore'] + max(0, raw[0]))}
    extra = {k: r(x) for k, x in extra.items()}
    return t, [r(x) for x in raw], [r(x) for x in adj], res['ore'], res['credits'], extra


shown_rule = [False]


def show(label, state):
    t, raw, adj, ore, cr, extra = split(state)
    print(label, t)
    print('    production raw', raw, 'adjusted', adj, 'ore', ore, 'credits', cr)
    print('    extra', extra)


show('before', snap['state'])
for i, c in enumerate(snap['candidates']):
    text = json.dumps(c['action'])
    if 'FreeAction' in text or not any(w in text for w in want):
        continue
    after_env = env.fork(snap['decision_id'], i)
    shown = False
    for _ in range(10):
        s = json.loads(after_env.snapshot_json())
        texts = [json.dumps(x['action']) for x in s['candidates']]
        if not any(w in t_.lower() for t_ in texts for w in ('leech', 'decline', 'chargepower', 'charge')):
            break
        if not shown_rule[0]:
            shown_rule[0] = True
            print('  first leech decision: keys', sorted(s.keys()), 'candidates', texts)
        k = next((j for j, t_ in enumerate(texts) if 'decline' in t_.lower() or '"accept": false' in t_), None)
        if k is None:
            k = 0
            print('  no decline candidate, using 0')
        print('  leech seat', s.get('actor', s.get('player', '?')), '->', texts[k][:80])
        after_env = after_env.fork(s['decision_id'], k)
    after = json.loads(after_env.snapshot_json())
    show(f'{i} {text[:90]}', after['state'])
    print('    action_phase', tp._action_phase(after['state']))
