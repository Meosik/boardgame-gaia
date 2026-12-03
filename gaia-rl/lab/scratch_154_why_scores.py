"""154: score and reason text of the tech tile choices and of the power actions at given rows.
Ranking = today's common rules with fresh memory (not the game's own scores).  Read only.
  scratch_154_why_scores.py <game dir> <row,row,...>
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
    game, rows = Path(sys.argv[1]), {int(x) for x in sys.argv[2].split(',')}
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_fedtokens_fedup2_targetmine')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    env = Environment(result['seed'], 2000)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        if i > max(rows):
            break
        row = json.loads(line)
        if i in rows:
            snap = json.loads(env.snapshot_json())
            st = snap['state']
            p = st['players'][snap['player']]
            print(f"== row{i} R{st['round']} {p['faction']} tracks {p['research_tracks']} tiles {p['tech_tiles']} slots {st['research_board']['tech_tile_slots']}")
            scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
            order = sorted(range(len(scores)), key=lambda j: (blocked(scores[j]), -scores[j][0], j))
            for n, j in enumerate(order):
                a = snap['candidates'][j]['action']
                c = a.get('choice')
                tile = isinstance(c, dict) and c.get('kind') == 'Standard'
                if not (tile or a['type'] in ('PowerAction', 'RebellionFreeTradingStation', 'TwilightFreeResearchLab', 'BurnPower')
                        or a.get('kind') == 'BurnPower' or n == 0 or j == row['index']):
                    continue
                name = f"tile {c['tile']} {c.get('advance_track')} {c.get('bonus_build_coord') or ''}" if tile else f"{a['type']} {a.get('id', '')} {a.get('coord') or ''}"
                print(f"{n}{' PLAYED' if j == row['index'] else ''} {name} | {scores[j][0]:.2f}{' BLOCKED' if blocked(scores[j]) else ''} | {str(scores[j][1])[:420]}")
        env.step(row['decision_id'], row['index'])


main()
