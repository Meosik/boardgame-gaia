"""159: what a seat could still do in rounds 4-6 (legal builds / upgrades per decision), also after turning all ore into credits
(engine forks, opponents do not move, knowledge and power untouched); decision times; federation power by the engine's rule.  Read only.
  scratch_159_idle.py <game dir> <faction> [first round]
"""
import gzip
import json
import os
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
BUILD = ('Build', 'Upgrade', 'FormFederation', 'GaiaFormation')


def name(a):
    to = a.get('to')
    to = '>'+(to if isinstance(to, str) else next(iter(to.items()))[0]+':'+str(next(iter(to.values())))) if to else ''
    return a['type'][:7]+'@'+str(a.get('coord') or len(a.get('satellite_hexes', [])))+to


def legal(s):
    return sorted({name(c['action']) for c in s['candidates'] if c['action']['type'] in BUILD or 'Build' in c['action']['type'] or 'Mine' in c['action']['type']})


def main():
    import fed_plan
    from gaia_rl import Environment
    game, who, first = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4
    result = json.loads((game/'result.json').read_text())
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    t = [r['seconds'] for r in rows]
    print(f'decisions {len(rows)} max {max(t):.1f} median {statistics.median(t):.1f} mean {statistics.mean(t):.1f} over 60 {sum(x > 60 for x in t)}',
          'fallback', sum(bool(r['fallback_timeout']) for r in rows), 'final', result.get('scores') or result.get('final_scores'))
    print('lead', {i: type(v).__name__ for i, v in (rows[100].get('blocked_reasons') or {}).items()})
    for i, row in enumerate(rows):
        s = json.loads(env.snapshot_json())
        st, seat = s['state'], s.get('player')
        a = s['candidates'][row['index']]['action']
        if seat is not None and result['factions'][seat] == who and st['round'] >= first and a['type'] not in ('ChargePower', 'ChooseIncomeOrder'):
            p = st['players'][seat]
            r, w = p['resources'], p['resources']['power']
            print(f"row{i} R{st['round']} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']} {row['seconds']:.0f}s PLAYED {name(a) if a['type'] in BUILD else a['type']}")
            now = legal(s)
            print('    legal', now)
            fork, n = env, 0
            while n < 12:
                snap = json.loads(fork.snapshot_json())
                j = next((j for j, c in enumerate(snap['candidates']) if c['action'].get('kind') == 'OreToCredit'), None)
                if j is None or snap['state']['players'][seat]['resources']['ore'] <= 3:
                    break
                fork, n = fork.fork(snap['decision_id'], j), n+1
            if n:
                print(f'    after {n} ore -> credits, more:', [x for x in legal(json.loads(fork.snapshot_json())) if x not in now])
            if a['type'] == 'FormFederation':
                print('    engine power of the federation', sum(fed_plan.hex_power(st, p, c, False) for c in a['hexes']), 'satellites', len(a['satellite_hexes']))
        env.step(row['decision_id'], row['index'])


main()
