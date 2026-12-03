"""155 (E494): every building a seat placed outside its federations after the first one (mines and Gaia formations): the satellites that
join ALL its outside buildings afterwards (tokens ignored), for the place it took and for every other legal place, with the price.
  joins = the place touches an old federation (absorbed, no use for the next one);  - = cannot be joined at all
  scratch_155_mine_sites.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment
import fed_reach
import teacher_patches as tp


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    facs, env = result['factions'], Environment(result['seed'], 2000)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        act = [c['action'] for c in snap['candidates']]
        a = act[row['index']]
        if seat is not None and 'ActionPhase' in str(st['phase']) and st['players'][seat]['federated_hexes']:
            p = st['players'][seat]
            fed = {str(h) for h in p['federated_hexes']}
            own = {str(s['hex']) for s in p['structures']}
            places = {}
            for j, x in enumerate(act):
                c = x.get('coord')
                if c and c not in own and (st['board']['hexes'].get(c) or {}).get('planet') and x['type'] != 'GaiaformerToQic':
                    places.setdefault((c, 'form' if 'Formation' in x['type'] else 'mine'), []).append(j)
            mine = (a.get('coord'), 'form' if 'Formation' in a.get('type', '') else 'mine')
            if mine in places:
                near = fed | {n for h in fed for n in fed_reach.neighbors(h)}
                ships = {str(c) for c in (st['board'].get('spaceship_tiles') or {}).values()}
                space = frozenset(h for h, c in st['board']['hexes'].items() if not c.get('planet') and not c.get('structures')
                                  and h not in ships and h not in near)
                # planets on their way count as buildings already
                coming = {c for c, cell in st['board']['hexes'].items()
                          if (cell.get('planet') or {}).get('owner') == seat and c not in own and c not in near}
                out = (own-fed) | coming

                def sats(c):
                    if c in near:
                        return 'joins'
                    t = fed_reach.tree(space, fed_reach._groups({h: 1 for h in out | {c}}))
                    return '-' if t is None else len(t)

                def price(js):
                    best = None
                    for j in js:
                        q = json.loads(env.preview_state_json(snap['decision_id'], j))['players'][seat]['resources']
                        r = p['resources']
                        cost = tuple(r[k]-q[k] for k in ('ore', 'credits', 'qic'))
                        best = min(best, cost) if best else cost
                    return 'o%d c%d q%d' % best
                r = p['resources']
                others = sorted(((sats(c), c, k, price(js)) for (c, k), js in places.items() if (c, k) != mine),
                                key=lambda x: (not isinstance(x[0], int), x[0] if isinstance(x[0], int) else 99, x[3]))
                now = fed_reach.tree(space, fed_reach._groups({h: 1 for h in out})) if out else frozenset()
                print(f"row{i} {facs[seat]} R{st['round']} o{r['ore']} c{r['credits']} q{r['qic']} out {sorted(out)} joined now by "
                      f"{'-' if now is None else len(now)} | took {mine[1]} {mine[0]} {price(places[mine])} -> {sats(mine[0])} | won by {row['selected']}")
                print('      others', [f'{c} {k} {cost} -> {s}' for s, c, k, cost in others][:9], 'of', len(others))
        env.step(row['decision_id'], row['index'])


main()
