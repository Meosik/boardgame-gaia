"""154 Itars after the first federation: every action decision with a legal mine -> trading station upgrade outside federations -
rank, score, block reason, whether the search compared it and its value against the move played; stock and tokens.
At each decision also the fewest satellites of a legal second federation with unlimited tokens (30 in bowl 1), as it stands and
with the outside mines turned into trading stations for free (fewest of them that give a legal one).
Engine and ranking only (current common rules, fresh memory, so ranks may differ from the game), no rollouts, read only.
  scratch_154_itars_second.py <game dir>
"""
import copy
import gzip
import itertools
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def short(a):
    to = a.get('to')
    return ' '.join(str(x) for x in (a.get('type'), a.get('coord') or a.get('track') or a.get('ship') or a.get('kind') or a.get('id') or '',
                                     to if to else '') if x != '')


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_fedtokens_fedup2_targetmine')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    env, facs = Environment(result['seed'], 2000), result['factions']

    def fewest(st, seat, ts=()):
        """(satellites, buildings) of the cheapest legal federation, tokens unlimited."""
        st = copy.deepcopy(st)
        p = st['players'][seat]
        p['resources']['power']['bowl1'] += 30
        for s in p['structures']:
            if s['hex'] in ts:
                s['kind'] = 'TradingStation'
        for h in ts:
            for s in st['board']['hexes'][h]['structures']:
                if s.get('kind') == 'Mine':
                    s['kind'] = 'TradingStation'
        snap = json.loads(Environment.from_state_json(json.dumps(st), 2000).snapshot_json())
        return min(((len(c['action']['satellite_hexes']), sorted(c['action']['hexes'])) for c in snap['candidates']
                    if isinstance(c['action'], dict) and c['action'].get('type') == 'FormFederation'), default=None)

    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if seat is not None and facs[seat] == 'Itars' and 'ActionPhase' in str(st['phase']) and st['players'][seat]['federated_hexes']:
            p, cands = st['players'][seat], snap['candidates']
            inside, r = set(p['federated_hexes']), p['resources']
            w = r['power']
            out = [s for s in p['structures'] if s['hex'] not in inside and tp._structure_power(s)]
            power = sum(tp._fed_power(p, s) for s in out)
            mines = [s['hex'] for s in out if tp._structure_kind(s) == 'Mine']
            print(f"row{i} R{st['round']} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} bowls {w['bowl1']}/{w['bowl2']}/{w['bowl3']} "
                  f"gaia {w['gaia_forming']} | out power {power} {[(s['hex'], tp._structure_kind(s)) for s in out]}")
            comp = row.get('compared') or []
            print(f"   played {short(row['chosen']['action'])} ({row.get('selected')}) | compared "
                  f"{[(c['goal'], short(cands[c['first']]['action']) if c.get('first') is not None else None, c.get('value')) for c in comp]}")
            ups = [j for j, c in enumerate(cands) if c['action'].get('type') == 'Upgrade' and c['action']['to'] == 'TradingStation'
                   and c['action']['coord'] in mines]
            if ups:
                scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
                live = sorted((j for j in range(len(scores)) if not blocked(scores[j])), key=lambda j: (-scores[j][0], j))
                print('   top', [(short(cands[j]['action']), round(scores[j][0], 1)) for j in live[:4]], 'live', len(live))
                for j in ups:
                    q = json.loads(env.preview_state_json(snap['decision_id'], j))['players'][seat]['resources']
                    tag = f"BLOCKED {scores[j][1]}" if blocked(scores[j]) else f"rank {live.index(j)} score {scores[j][0]:.1f} {scores[j][1]}"
                    print(f"   TS {cands[j]['action']['coord']} cost o{r['ore']-q['ore']} c{r['credits']-q['credits']} {tag}"
                          f"{' COMPARED' if j in {c.get('first') for c in comp} else ''}")
            else:
                print('   no legal outside mine -> TS')
            found = fewest(st, seat)
            note = None
            for n in range(1, len(mines)+1):
                tries = [(f, ts) for ts in itertools.combinations(mines, n) if (f := fewest(st, seat, ts))]
                if tries:
                    note = n, min(tries)
                    break
            print('   second federation, tokens unlimited: as is', found, '| with fewest free TS', note)
        env.step(row['decision_id'], row['index'])
    st = json.loads(env.snapshot_json())['state']
    seat = facs.index('Itars')
    p = st['players'][seat]
    print('final', [(s['hex'], tp._structure_kind(s)) for s in p['structures'] if s['hex'] not in set(p['federated_hexes'])], p['resources'])


main()
