"""156 (E512): per seat and round, the federations in the compared futures - already formed now, the most in any finished comparison, in the
future of the move played - and how many decisions had a future with a new federation at all. Also the old-value gap where the choice changed,
and health (decision seconds).  Engine replay, read only.
  scratch_156_future_feds.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import fed_only_report as rep
    import teacher_patches as tp
    from gaia_rl import Environment
    env, facs, table, secs, changed, keys = Environment(result['seed'], 2000), result['factions'], defaultdict(Counter), [], [], None
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        keys = keys or sorted(row)
        secs += [row[k] for k in ('seconds', 'elapsed', 'elapsed_seconds') if isinstance(row.get(k), (int, float))][:1]
        rows = rep.finished(row.get('compared'))
        if len(rows) >= 2:
            p = json.loads(env.snapshot_json())['state']['players'][row['seat']]
            now, most = tp._federations_formed(p), max(r['fed_only']['formed'] for r in rows)
            played = rep.expected(row)
            c = table[facs[row['seat']], row['round']]
            c['decisions'] += 1
            c[f'now {now} most {most}'] += 1
            c['a future with a new federation'] += most > now
            c['played future has fewer than the most'] += bool(played) and played['formed'] < most
            why = rep.changed_by(rows)
            if why:
                changed.append(f"row{i} R{row['round']} {facs[row['seat']]} {why}: " + ' ; '.join(
                    f"{'*' if r['first'] == row['index'] else ''}{r.get('goal')} f{r['fed_only']['formed']} h{r['fed_only']['held']} old {r['fed_only']['old']}" for r in rows))
        env.step(row['decision_id'], row['index'])
    for (f, r), c in sorted(table.items()):
        print(f, 'R', r, dict(c))
    total = sum(table.values(), Counter())
    print('all', {k: total[k] for k in ('decisions', 'a future with a new federation', 'played future has fewer than the most')})
    print('decisions', i+1, 'seconds max / median', (max(secs), median(secs)) if secs else keys)
    print('\n'.join(changed))


main()
