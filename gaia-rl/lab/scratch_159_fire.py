"""159: Bescods gray (Titanium) buildings and engine power per round start, outside buildings per seat and round, mines in supply,
round of each lab / institute / academy / trading station, rule names in the log.  Engine replay, read only.
  scratch_159_fire.py <game dir>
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


def kind(s):
    return next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind']


def main():
    import fed_plan
    from gaia_rl import Environment
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    env, rnd, facs, ups = Environment(result['seed'], 2000), None, result['factions'], []
    text = gzip.open(game/'decisions.jsonl.gz', 'rt').read()
    print({k: text.count(k) for k in ('fed_ts_first', 'fed_ts_spare', 'lab_two', 'fed_engine_power', 'No eligible', 'pi_after_lab')})
    rows = [json.loads(line) for line in text.splitlines()]

    def show(st, label):
        for p in st['players']:
            inside, hexes = set(p['federated_hexes']), st['board']['hexes']
            mines = sum(kind(x) == 'Mine' for x in p['structures'])
            types = Counter(str((hexes[x['hex']].get('planet') or {}).get('kind') or (hexes[x['hex']].get('planet') or {}).get('planet_type')) for x in p['structures'])
            print(f"  {label} {p['faction']}: mines {mines}/8, outside federations {sum(x['hex'] not in inside for x in p['structures'])} of {len(p['structures'])}, "
                  f"engine power {sum(fed_plan.hex_power(st, p, c, False) for c in hexes)}{' planets '+str(dict(types)) if p['faction'] == 'Bescods' else ''}")
    for i, row in enumerate(rows):
        s = json.loads(env.snapshot_json())
        st = s['state']
        if st['round'] != rnd:
            rnd = st['round']
            if rnd >= 3:
                show(st, f'start R{rnd}')
        a = s['candidates'][row['index']]['action']
        if a['type'] in ('Upgrade', 'RebellionFreeTradingStation', 'TwilightFreeResearchLab'):
            ups.append(f"R{rnd} {facs[s['player']]} {a.get('to') or a['type']}")
        env.step(row['decision_id'], row['index'])
    show(json.loads(env.snapshot_json())['state'], 'final')
    print(ups)


main()
