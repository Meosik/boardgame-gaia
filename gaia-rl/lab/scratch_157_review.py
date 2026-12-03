"""157 activation review: round-start stock / buildings / tracks per seat, decisions where the new rules blocked something (what was played, what the
seat still played that round), 3-charge ties, decisions whose completed comparisons are all passes, seat pass order.  Engine replay of the log, read only.
  scratch_157_review.py <game dir> [rounds|rules]
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
NEW = ('ts_onward', 'burn_short', 'start_spread')
SHORT = {'Mine': 'M', 'TradingStation': 'TS', 'ResearchLab': 'RL', 'PlanetaryInstitute': 'PI', 'Academy': 'AC'}


def stock(p):
    r, w = p['resources'], p['resources']['power']
    return f"o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']}"


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'booster_id', 'accept', 'target') if a.get(k) not in (None, ''))


def main():
    from gaia_rl import Environment
    game, what = Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else 'rounds'
    result = json.loads((game/'result.json').read_text())
    facs, env, rnd, count = result['factions'], Environment(result['seed'], 2000), None, Counter()
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    for i, row in enumerate(rows):
        s = json.loads(env.snapshot_json())
        st, seat = s['state'], s.get('player')
        if st['round'] != rnd:
            rnd = st['round']
            if what == 'rounds':
                print(f'== start R{rnd}')
                for q, p in enumerate(st['players']):
                    k = Counter(SHORT.get(x['kind'] if isinstance(x['kind'], str) else next(iter(x['kind'])), 'other') for x in p['structures'])
                    print(f"  {facs[q]} {stock(p)} | {' '.join(f'{n}{b}' for b, n in sorted(k.items()))} | vp {p['vp']} | {p['research_tracks']}")
        if seat is not None:
            p, act = st['players'][seat], [c['action'] for c in s['candidates']]
            a = act[row['index']]
            hit = [x for x in row.get('blocked_reasons') or {} if x.startswith(NEW)]
            done = [c for c in row.get('compared') or [] if c.get('complete')]
            passes = len(done) > 1 and all(act[c['first']]['type'] == 'Pass' for c in done)
            count[f'all compared are passes R{rnd}'] += passes
            if a['type'] == 'Pass' and rnd >= 1:
                count[f'pass {facs[seat]}'] += 1
            if a['type'] == 'ChargePower' and 1 <= rnd <= 5:
                q = json.loads(env.fork(s['decision_id'], next(j for j, x in enumerate(act) if x.get('accept'))).snapshot_json())['state']['players'][seat]
                w, v = p['resources']['power'], q['resources']['power']
                got = (v['bowl2']+2*v['bowl3'])-(w['bowl2']+2*w['bowl3'])
                key = f"charge offer {got} power for {p['vp']-q['vp']} VP"
                count[key+(' accepted' if a['accept'] else ' declined')] += 1
            if what == 'rules' and (hit or passes):
                then = [short(r['chosen']['action']) for r in rows[i+1:] if r['seat'] == seat and r['round'] == rnd
                        and r['chosen']['action']['type'] != 'ChargePower'][:4]
                print(f"row{i} {facs[seat]} R{rnd} {stock(p)} | {[x.split(':')[0] for x in hit]}{' ALL-PASS' if passes else ''} | {short(a)} <- {row['selected']} | then {then}")
        env.step(row['decision_id'], row['index'])
    for k, v in sorted(count.items()):
        if v:
            print(v, k)


main()
