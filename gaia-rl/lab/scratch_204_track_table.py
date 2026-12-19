"""204: value of +1 research level per track, per seat and round, under the current guide_potential."""
import copy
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

game = next(RUN.glob('pair-*/game-*'))
fast_teacher.install()
import budget_teacher
gv = __import__('guide_value')
v = tp._value

# Pass 1: engine-only replay, first action-phase decision per (seat, round); keep a copy of the state.
_, seed, a_seats = ed.actor_at(game, 0)
env = Environment(seed, 2000)
with gzip.open(game/'decisions.jsonl.gz', 'rt') as f:
    rows = [json.loads(l) for l in f]
first = {}
for step, row in enumerate(rows):
    snap = json.loads(env.snapshot_json())
    st = snap['state']
    phase = st['phase']
    in_action = phase == 'ActionPhase' or (isinstance(phase, dict) and 'ActionPhase' in phase)
    texts = ' '.join(json.dumps(c['action']).lower() for c in snap['candidates'])
    if (in_action and 1 <= st['round'] <= 6 and not any(w in texts for w in ('leech', 'decline', 'charge'))
            and not st['players'][snap['player']]['passed']):
        first.setdefault((snap['player'], st['round']), (step, st))
    env.step(row['decision_id'], row['index'])

TRACKS = ['terraforming', 'navigation', 'ai', 'gaia', 'economy', 'science']
SHORT = {'terraforming': 'TF', 'navigation': 'Nav', 'ai': 'AI', 'gaia': 'Gaia', 'economy': 'Eco', 'science': 'Sci'}
print('game', game.name, 'a_seats', a_seats, 'tracks key sample',
      sorted(next(iter(first.values()))[1]['players'][0]['research_tracks']))


def key_for(tracks, name):
    for k in tracks:
        if k.lower().replace('_', '').startswith(name[:3]):
            return k
    return None


def potential(state, seat, home):
    return tp.guide_potential(state, seat, home=home)


def parts(state, seat):
    player = state['players'][seat]
    g = tp._guide
    raw = v.production(state, player, include_booster=False)
    adj = list(raw)
    ti = g['track_income']
    if ti is False and tp._part(player, 'track_income'):
        ti = 'sweet'
    if ti == 'sweet':
        adj = [a-b for a, b in zip(raw, tp._track_income_excess(state, player))]
    elif not ti:
        adj = [a-b for a, b in zip(raw, tp._track_income(state, player))]
    end = not max(0, 6-state['round']) and (g['endgame_prices'] or tp._part(player, 'endgame_prices'))
    rv = tp.endgame_stock_vp(player) if end else gv.research_value(state, player)
    return rv, gv.incomes_value(state, adj), bool(end)


CLASSES = ['all_tied', 'src_sole', 'src_shared', 'src_only_tied', 'nonsrc']
counts = []  # (round, class)
for arm in ('A', 'B'):
    seats = [s for s in range(4) if (s in a_seats) == (arm == 'A')]
    step0 = next(first[(s, 1)][0] for s in seats if (s, 1) in first)
    spec = ed.load_spec(game, arm, None)
    budget_teacher.install(spec.get('comparisons', 2))
    budget_teacher.set_horizon(spec.get('horizon_incomes', 1))
    module, _, name = spec['factory'].partition(':')
    getattr(importlib.import_module(module), name)(seed, **spec.get('kwargs', {}))
    print(f'arm {arm} seats {seats} factory {spec["factory"]} value.potential is guide_potential:',
          v.potential is tp.guide_potential)
    for seat in seats:
        p0 = first[min(k for k in first if k[0] == seat)][1]['players'][seat]
        fac = p0['faction']
        home = None
        if fac not in v.HOME:
            from faction_teachers.profiles import profiles
            home = profiles()[fac].home
        print(f'  seat {seat} {fac} track_income part={tp._part(p0, "track_income")} guide={tp._guide["track_income"]}')
        for rnd in range(1, 7):
            if (seat, rnd) not in first:
                print(f'{seat} {fac} R{rnd} -')
                continue
            step, state = first[(seat, rnd)]
            player = state['players'][seat]
            src = set(tp._faction_tracks(player))
            base = potential(state, seat, home)
            rv0, inc0, endp = parts(state, seat)
            d, drv, dinc = {}, {}, {}
            for tr in TRACKS:
                k = key_for(player['research_tracks'], tr)
                if k is None or player['research_tracks'][k] >= 5:
                    d[tr] = None
                    continue
                s2 = copy.deepcopy(state)
                s2['players'][seat]['research_tracks'][k] += 1
                d[tr] = potential(s2, seat, home) - base
                rv1, inc1, _ = parts(s2, seat)
                drv[tr], dinc[tr] = rv1-rv0, inc1-inc0
            ok = {t: x for t, x in d.items() if x is not None}
            is_src = lambda t: any(key_for([s], t) for s in src)
            cls, winners = '-', []
            if ok:
                top = max(ok.values())
                winners = [t for t in ok if abs(ok[t]-top) <= 1e-6]
                ws = [t for t in winners if is_src(t)]
                if len(winners) == len(ok):
                    cls = 'all_tied'
                elif not ws:
                    cls = 'nonsrc'
                elif len(winners) == 1:
                    cls = 'src_sole'
                elif len(ws) == len(winners):
                    cls = 'src_only_tied'
                else:
                    cls = 'src_shared'
                counts.append((rnd, cls))
            fmt = lambda x: '   -' if x is None else f'{x:5.2f}'
            cols = ' | '.join(f'{SHORT[t]}{"*" if any(key_for([s], t) for s in src) else " "} {fmt(d[t])}' for t in TRACKS)
            print(f'{seat} {fac[:8]} R{rnd} {step} | {cols} | src: {",".join(sorted(src))} | {cls}: {",".join(SHORT[t] for t in winners)}')
            print(f'    {"rv(end)" if endp else "rv"} ' + ' '.join(f'{SHORT[t]} {drv[t]:.2f}' for t in drv) + '  | inc ' +
                  ' '.join(f'{SHORT[t]} {dinc[t]:.2f}' for t in dinc))
for label, sel in (('all rounds', lambda r: True), ('excluding R6', lambda r: r != 6)):
    sub = [c for r, c in counts if sel(r)]
    print(label, len(sub), 'cells:', ', '.join(f'{c} {sub.count(c)}' for c in CLASSES))
