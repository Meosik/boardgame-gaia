"""156 (E513): one seat's moves in rounds 0-3 with its stock before each move, buildings and tracks at each round end, and the compared futures
(federations / power / old value) where the new value changed the first move.  Engine replay, read only.
  scratch_156_seat_rounds.py <game dir> <faction> [last round]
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


def stock(p):
    r, w = p['resources'], p['resources']['power']
    return f"o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']} g{w['gaia_bowl']}+{w['gaia_forming']}"


def short(a):
    return ' '.join(f'{v}' if k == 'type' else f'{k}={json.dumps(v)}' for k, v in a.items() if v not in (None, '', [], {}))[:170]


def main():
    import fed_only_report as rep
    from gaia_rl import Environment
    game, faction = Path(sys.argv[1]), sys.argv[2]
    last = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    result = json.loads((game/'result.json').read_text())
    seat, env, rnd = result['factions'].index(faction), Environment(result['seed'], 2000), 0
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        s = json.loads(env.snapshot_json())
        st, p = s['state'], s['state']['players'][seat]
        if st['round'] != rnd:
            kinds = Counter(str(x['kind'] if isinstance(x['kind'], str) else next(iter(x['kind']))) for x in p['structures'])
            print(f"== start R{st['round']} {stock(p)} | {dict(kinds)} | tracks {p['research_tracks']} | tiles {p.get('tech_tiles')} | vp {p.get('victory_points', p.get('vp'))}")
            rnd = st['round']
        if rnd > last:
            break
        if s.get('player') == seat:
            a = s['candidates'][row['index']]['action']
            rows = rep.finished(row.get('compared'))
            why = rep.changed_by(rows) if len(rows) > 1 else None
            print(f"row{i} R{rnd} {stock(p)} | {short(a)} | {row['selected']}" + (f' | CHANGED by {why}' if why else ''))
        env.step(row['decision_id'], row['index'])


main()
