"""153 BalTaks R1 ore path: per decision resources, power bowls, chosen action, menu. Read only.
  scratch_153_r1_ore.py <game dir> <seat>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game = Path(sys.argv[1])
    seat = int(sys.argv[2])
    result = json.loads((game/'result.json').read_text())
    from gaia_rl import Environment
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    for i, row in enumerate(rows):
        if row['round'] > 1:
            break
        if row['seat'] == seat and i >= int(sys.argv[3]):
            st = json.loads(env.snapshot_json())['state']
            p = st['players'][seat]
            r = p['resources']
            pw = r['power']
            kinds = {}
            for s in p.get('structures', []):
                k = str(s['kind'])
                kinds[k] = kinds.get(k, 0) + 1
            a = row['chosen']['action']
            short = {k: v for k, v in a.items() if v is not None and k != 'type'}
            print(f"row{i} st{row['step']} o{r.get('ore')} c{r.get('credits')} k{r.get('knowledge')} q{r.get('qic')} "
                  f"pw{pw.get('bowl1')}/{pw.get('bowl2')}/{pw.get('bowl3')} {kinds} tr{p['research_tracks']} "
                  f"| {a['type']} {short} | sel {row['selected']} | menu {row['menu']} drop {row['menu_dropped']}")
        env.step(row['decision_id'], row['index'])


main()
