"""154, every seat: each federation (building mix, power, satellites, other legal mixes at that moment, the mixes one
mine -> trading station first would allow), and per round end the buildings inside / outside federations, power outside,
tokens and stock.  Also BalTaks row97 with a mine on the planet being formed (-7,-1) added: which federations include it.
Engine states only, opponents do not move in the what-if states, no rollouts, read only.
  scratch_154_all_feds.py <game dir>
"""
import copy
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
SHORT = {'Mine': 'M', 'TradingStation': 'TS', 'ResearchLab': 'RL', 'PlanetaryInstitute': 'PI', 'Academy': 'AC'}


def kind(s):
    return next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind']


def mix(p, hexes):
    at = {s['hex']: SHORT.get(kind(s), kind(s)) for s in p['structures']}
    return '+'.join(f'{n}{k}' for k, n in sorted(Counter(at.get(h, '?') for h in hexes).items()))


def fed_list(snap, p):
    best = {}
    for c in snap['candidates']:
        a = c['action']
        if a.get('type') == 'FormFederation':
            key = (mix(p, a['hexes']), len(a['satellite_hexes']), tuple(sorted(a['hexes'])))
            best[key] = 1
    return sorted({k for k in best}, key=lambda k: (k[1], k[0]))


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    facs = result['factions']
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    rnd, row97 = None, None
    sats = Counter()

    def end(label, st):
        for s, p in enumerate(st['players']):
            inside = set(p['federated_hexes'])
            ins = [x for x in p['structures'] if x['hex'] in inside]
            out = [x for x in p['structures'] if x['hex'] not in inside]
            r, w = p['resources'], p['resources']['power']
            print(f"  {label} {facs[s]}: in {mix(p, [x['hex'] for x in ins]) or '-'} | out {mix(p, [x['hex'] for x in out]) or '-'} "
                  f"power out {sum(tp._fed_power(p, x) for x in out)} (total {sum(tp._fed_power(p, x) for x in p['structures'])}) "
                  f"| out hexes {[x['hex'] for x in out]} | threshold {tp._fed_threshold(p)} tokens {w['bowl1']+w['bowl2']+w['bowl3']} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']}")

    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if st['round'] != rnd:
            if rnd is not None and rnd >= 2:
                print(f'end R{rnd}')
                end(f'R{rnd}', st)
            rnd = st['round']
        a = snap['candidates'][row['index']]['action']
        if seat is not None and a.get('type') == 'FormFederation':
            p = st['players'][seat]
            inside = set(p['federated_hexes'])
            r, w = p['resources'], p['resources']['power']
            power = sum(tp._fed_power(p, x) for x in p['structures'] if x['hex'] in a['hexes'])
            print(f"## row{i} {facs[seat]} R{rnd}: {mix(p, a['hexes'])} power {power} (need {tp._fed_threshold(p)}) satellites {len(a['satellite_hexes'])} "
                  f"| {[(x['hex'], SHORT[kind(x)]) for x in p['structures'] if x['hex'] in a['hexes']]} "
                  f"| stock o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} tokens {w['bowl1']+w['bowl2']+w['bowl3']} "
                  f"| left outside {mix(p, [x['hex'] for x in p['structures'] if x['hex'] not in inside and x['hex'] not in a['hexes']]) or '-'}")
            alts = fed_list(snap, p)
            print('   legal now:', [(k[0], k[1]) for k in alts[:8]], 'of', len(alts))
            for j, c in enumerate(snap['candidates']):
                b = c['action']
                if b.get('type') != 'Upgrade' or b['coord'] in inside or b['to'] != 'TradingStation':
                    continue
                after = json.loads(env.fork(snap['decision_id'], j).snapshot_json())['state']
                again = copy.deepcopy(st)
                again['players'][seat] = after['players'][seat]
                again['board']['hexes'][b['coord']] = after['board']['hexes'][b['coord']]
                q = again['players'][seat]
                sub = json.loads(Environment.from_state_json(json.dumps(again), 2000).snapshot_json())
                print(f"   TS first at {b['coord']} (o{q['resources']['ore']} c{q['resources']['credits']} left):", [(k[0], k[1]) for k in fed_list(sub, q)[:4]])
            if i == 97:
                row97 = copy.deepcopy(st)
        env.step(row['decision_id'], row['index'])
        if i == 106 and row97 is not None:          # the mine on the formed planet, as really built in round 3
            later = json.loads(env.snapshot_json())['state']
            what = row97
            what['board']['hexes']['-7,-1'] = later['board']['hexes']['-7,-1']
            q = what['players'][seat]
            q['structures'].append(next(s for s in later['players'][seat]['structures'] if s['hex'] == '-7,-1'))
            sub = json.loads(Environment.from_state_json(json.dumps(what), 2000).snapshot_json())
            print('## what if BalTaks row97 also had the mine on -7,-1:')
            for k in fed_list(sub, q):
                print('    ', k, 'left outside', [s['hex'] for s in q['structures'] if s['hex'] not in k[2]])
    print('final')
    end('final', json.loads(env.snapshot_json())['state'])


main()
