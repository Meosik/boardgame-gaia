"""E526: could the Firaks of a game build lab + institute and use the ability in round 1, from the same start and booster?  Engine search over the Firaks
moves; every other seat plays its own logged round-1 moves in order (an illegal one is skipped, when none is left it passes), charges are accepted.
Not searched: new mines, knowledge to credits (owner rule).  Found = really possible against these replies; not found inside the limit = no proof.
  scratch_157_firaks_labpi.py <game dir> <seconds> [ships|twilight]      ships = exploring Twilight and its lab action are searched too; twilight = the lab only by that action
Round 2: 'lab again' = the lab can be built in the first own turn of round 2, with free actions only before it (engine).
A seat before the Firaks in round 2 plays what is left of its round-1 moves or passes, so nobody is tried as a rival for the Twilight action.
"""
import gzip
import heapq
import itertools
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
OWN = {'Upgrade', 'FreeAction', 'PowerAction', 'ResearchAdvance', 'FiraksDowngradeResearchLab', 'TechTileSpecialAction'}


def kinds(p):
    return sorted(next(iter(x['kind'])) if isinstance(x['kind'], dict) else x['kind'] for x in p['structures'])


def short(a):
    t = a.get('tech_tile_choice')
    out = [a['type']] + [str(a[k]) for k in ('coord', 'to', 'kind', 'count', 'id', 'track', 'ship') if a.get(k) is not None]
    return ' '.join(out) + (f" tile {t.get('tile')} track {t.get('advance_track')}" if t else '')


def main():
    from gaia_rl import Environment
    game, limit, ships = Path(sys.argv[1]), float(sys.argv[2]), 'ships' in sys.argv or 'twilight' in sys.argv
    result = json.loads((game/'result.json').read_text())
    me, env = result['factions'].index('Firaks'), Environment(result['seed'], 2000)
    rows = [json.loads(x) for x in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    script = {i: [] for i in range(4)}
    for row in rows:
        s = json.loads(env.snapshot_json())
        if s['state']['round'] > 1:
            break
        if s['state']['round'] == 1:
            a = s['candidates'][row['index']]['action']
            if a['type'] != 'ChargePower':
                script[s['player']].append(a)
        env.step(row['decision_id'], row['index'])
    # the search starts before the first round-1 move: replay again up to it
    env = Environment(result['seed'], 2000)
    for row in rows:
        s = json.loads(env.snapshot_json())
        if s['state']['round'] == 1:
            break
        env.step(row['decision_id'], row['index'])

    def advance(e, ptr):
        """other seats reply until the Firaks have a real choice"""
        while not e.is_terminal():
            s = json.loads(e.snapshot_json())
            if s['state']['round'] != 1:
                return None
            c, who = s['candidates'], s['player']
            charge = [i for i, x in enumerate(c) if x['action']['type'] == 'ChargePower' and x['action'].get('accept')]
            if charge:
                e.step(s['decision_id'], charge[0])
                continue
            if who == me:
                return s, ptr
            pick = None
            for j in range(ptr[who], len(script[who])):
                hit = [i for i, x in enumerate(c) if x['action'] == script[who][j]]
                if hit:
                    pick, ptr = hit[0], ptr[:who]+(j+1,)+ptr[who+1:]
                    break
            if pick is None:
                pick = next((i for i, x in enumerate(c) if x['action']['type'] == 'Pass'), 0)
            e.step(s['decision_id'], pick)

    def rank(p, path):
        k = kinds(p)
        done = 3*('PlanetaryInstitute' in k)+3*('ResearchLab' in k)+('TradingStation' in k)+k.count('TradingStation')
        return -2*done+len(path)*0.5

    count, seen, heap, found = itertools.count(), set(), [], []
    s, ptr = advance(env, (0, 0, 0, 0))
    print('start', json.dumps(s['state']['players'][me]['resources']), kinds(s['state']['players'][me]))
    heapq.heappush(heap, (0, next(count), env, s, ptr, ()))
    t0, nodes, both = time.time(), 0, 0
    while heap and time.time()-t0 < limit:
        _, _, e, s, ptr, path = heapq.heappop(heap)
        nodes += 1
        for i, c in enumerate(s['candidates']):
            a = c['action']
            if a['type'] not in OWN and not (ships and (a.get('ship') == 'Twilight' or a['type'] == 'TwilightFreeResearchLab')):
                continue
            if a['type'] == 'FreeAction' and 'Knowledge' in str(a.get('kind')):
                continue
            if 'twilight' in sys.argv and a['type'] == 'Upgrade' and 'ResearchLab' in str(a['to']):
                continue
            f =e.fork(s['decision_id'], i)
            way = path+(short(a),)
            if a['type'] == 'FiraksDowngradeResearchLab':
                q = json.loads(f.snapshot_json())['state']['players'][me]
                found.append((way, q['resources'], kinds(q), q['research_tracks'], f, ptr))
                continue
            nxt = advance(f, ptr)
            if not nxt:
                continue
            t, ptr2 = nxt
            q = t['state']['players'][me]
            key = json.dumps([q['resources'], q['structures'], q['research_tracks'], q['tech_tiles'], q['explored_ships'], t['state']['used_power_actions'], ptr2,
                              t['state']['current_player']], sort_keys=True)
            if key in seen:
                continue
            seen.add(key)
            both += {'PlanetaryInstitute', 'ResearchLab'} <= set(kinds(q))
            heapq.heappush(heap, (rank(q, way), next(count), f, t, ptr2, way))
    print(f'nodes {nodes} states {len(seen)} open {len(heap)} lab+institute states {both} ability lines {len(found)} seconds {time.time()-t0:.0f}',
          'SEARCH COMPLETE' if not heap else 'cut by time')
    shown = set()
    for way, r, k, *_ in sorted(found, key=lambda x: (sum(w.startswith('FreeAction') for w in x[0]), len(x[0]), -x[1]['ore']-x[1]['credits']/3)):
        sig = tuple(sorted(w for w in way if not w.startswith('FiraksDowngrade')))
        if sig in shown:
            continue
        shown.add(sig)
        print(f"- o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} {r['power']['bowl1']}/{r['power']['bowl2']}/{r['power']['bowl3']} {k}")
        print('    '+' > '.join(way))
        if len(shown) >= 6:
            break

    def next_round(e, ptr, booster):
        """the Firaks pass with this booster, the others go on; the stock at the first real Firaks choice of round 2"""
        while True:
            s = json.loads(e.snapshot_json())
            if s['state']['round'] == 2 and s['player'] == me and s['candidates'][0]['action']['type'] != 'ChooseIncomeOrder':
                return s['state']['players'][me], s['state']
            c, who = s['candidates'], s['player']
            pick = next((i for i, x in enumerate(c) if x['action']['type'] == 'ChargePower' and x['action'].get('accept')), None)
            if pick is None and who == me:
                pick = next((i for i, x in enumerate(c) if x['action']['type'] == 'Pass' and x['action'].get('booster_id') == booster), None)
            if pick is None and who != me:
                for j in range(ptr[who], len(script[who])):
                    hit = [i for i, x in enumerate(c) if x['action'] == script[who][j]]
                    if hit:
                        pick, ptr = hit[0], ptr[:who]+(j+1,)+ptr[who+1:]
                        break
            if pick is None:
                pick = next((i for i, x in enumerate(c) if x['action']['type'] == 'Pass'), 0)
            e.step(s['decision_id'], pick)

    def lab_again(e):
        """the ways to a lab in this turn: free actions first, then the lab; one shortest way for each kind of lab action"""
        todo, known, out = [(e, ())], set(), {}
        while todo:
            e, way = todo.pop(0)
            s = json.loads(e.snapshot_json())
            if s['player'] != me:
                return f"not first in round 2 (seat {s['player']})"
            for i, c in enumerate(s['candidates']):
                a = c['action']
                if a['type'] == 'TwilightFreeResearchLab' or (a['type'] == 'Upgrade' and 'ResearchLab' in str(a['to'])):
                    out.setdefault(a['type'], ' > '.join(way) or 'at once')
                elif a['type'] == 'FreeAction' and 'Knowledge' not in str(a.get('kind')) and len(way) < 4:
                    f = e.fork(s['decision_id'], i)
                    key = json.dumps(json.loads(f.snapshot_json())['state']['players'][me]['resources'])
                    if key not in known:
                        known.add(key)
                        todo.append((f, way+(short(a),)))
        return out or 'no'

    print('## round 2 start, per ability track and booster (first line found for each track)')
    tracks = {}
    for x in sorted(found, key=lambda x: (sum(w.startswith('FreeAction') for w in x[0]), len(x[0]))):
        tracks.setdefault(x[0][-1].split()[-1], x)
    for track, x in tracks.items():
        e, ptr = x[4], x[5]
        while True:                 # to the next own turn
            got = advance(e, ptr)
            if got is None:
                break
            s, ptr = got
            boosters = [c['action']['booster_id'] for c in s['candidates'] if c['action']['type'] == 'Pass']
            for b in boosters:
                i = next(i for i, c in enumerate(s['candidates']) if c['action']['type'] == 'Pass' and c['action']['booster_id'] == b)
                g = e.fork(s['decision_id'], i)
                p, _ = next_round(g, ptr, b)
                r = p['resources']
                print(track, 'booster', b, f"o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} {r['power']['bowl1']}/{r['power']['bowl2']}/{r['power']['bowl3']} vp {p['vp']}", kinds(p), 'lab again:', lab_again(g))
            break
    env = Environment(result['seed'], 2000)
    for row in rows:
        s = json.loads(env.snapshot_json())
        if s['state']['round'] == 2 and s['player'] == me and s['candidates'][0]['action']['type'] != 'ChooseIncomeOrder':
            p = s['state']['players'][me]
            print('log: round 2', json.dumps(p['resources']), kinds(p), 'booster', p['booster'])
            break
        env.step(row['decision_id'], row['index'])


main()
