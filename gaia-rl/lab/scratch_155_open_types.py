"""Experiment 155 (its ONE game): decisions with >= 4 comparisons in which an action type had a candidate the ranking does not block, against
those in which a comparison started with it.  Re-ranked with today's code of the 155 factory and an empty memory (no rollouts), so the
blocked count is checked against the log.  Read only.   scratch_155_open_types.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_formtokens_creditpaths')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    env = Environment(result['seed'], 2000)
    legal, open_, looked, chosen = (defaultdict(Counter) for _ in range(4))
    check = Counter()
    for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
        row = json.loads(line)
        compared = row.get('compared') or []
        if row['round'] >= 1 and len(compared) >= 4:
            snap = json.loads(env.snapshot_json())
            inside = set(snap['state']['players'][snap['player']]['federated_hexes'])
            scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)

            def kinds(j):
                a = snap['candidates'][j]['action']
                name = a['type']
                if name == 'Upgrade':
                    name += ':'+('Academy' if isinstance(a['to'], dict) else a['to'])
                    return {name, name+(' inside a federation' if a['coord'] in inside else ' outside')}
                return {name}
            group = 'R1-3' if row['round'] <= 3 else 'R4-6'
            first = {c['first'] for c in compared}
            shut = {j for j, s in enumerate(scores) if blocked(s)}
            check['decisions'] += 1
            check['blocked count same as the log'] += len(shut) == sum(row['blocked_reasons'].values())
            check['a compared first move is blocked now'] += bool(first & shut)
            legal[group].update(set().union(*(kinds(j) for j in range(len(scores)))))
            open_[group].update(set().union(*(kinds(j) for j in range(len(scores)) if j not in shut or j in first)))
            looked[group].update(set().union(*map(kinds, first)))
            chosen[group].update(kinds(row['index']))
        env.step(row['decision_id'], row['index'])
    print(dict(check))
    for group in legal:
        print(group, 'type: looked at / not blocked / legal, chosen')
        for kind, n in sorted(legal[group].items()):
            if n >= 9:
                print('   ', kind, looked[group][kind], '/', open_[group][kind], '/', n, 'chosen', chosen[group][kind])


main()
