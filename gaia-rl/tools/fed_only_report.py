"""A fed_only game (E504): did the new evaluation do anything, and did what it expected happen?
  fed_only_report.py <game dir>
1. Per round, over the decisions with two or more finished comparisons: how often the compared futures differed in federations formed, only in
   power held, in neither; how many different first moves were compared; how often the new value picked another first move than the old value
   would have (same comparisons), because of federations formed or only because of power held.
2. Expected against real (engine replay, debate 1/1): the future of the move played, against the same seat in the real game at the same point (the
   horizon: start of round 4 from rounds 0-3, the next round later, the end from round 6). Only `formed expected > real` is a forecast that did
   not happen. A future that expected 1 and got 1 is right, however often the choice changed.
3. Decisions changed only by power held: was that power there at the horizon, and did the seat form another federation after the decision (by the
   horizon / by the end)? No control game: this shows whether it was followed by one, not that the power caused it.
"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path


def best(rows, key):
    return max(range(len(rows)), key=lambda i: (key(rows[i]), -i))


def finished(rows):
    return [r for r in rows or [] if r.get('complete') and r.get('fed_only')]


def changed_by(rows):
    """'formed' / 'held' when the new value picks another first move than the old one (what the winner has more of), else None."""
    old = rows[best(rows, lambda r: r['fed_only']['old'])]
    new = rows[best(rows, lambda r: (r['fed_only']['formed'], r['fed_only']['held'], r['fed_only']['old']))]
    if new['first'] == old['first']:
        return None
    return 'formed' if new['fed_only']['formed'] > old['fed_only']['formed'] else 'held'


def summarize(rows):
    """Counter of one decision's comparisons (rows with `fed_only`), None with fewer than two."""
    rows = finished(rows)
    if len(rows) < 2:
        return None
    fed, moves = [r['fed_only'] for r in rows], len({r['first'] for r in rows})
    formed, held = len({f['formed'] for f in fed}) > 1, len({f['held'] for f in fed}) > 1
    why = changed_by(rows)
    return Counter({'decisions': 1, 'first moves 1': moves == 1, 'first moves 2': moves == 2, 'first moves 3+': moves >= 3,
                    'formed differs': formed, 'only held differs': held and not formed, 'all equal': not held and not formed,
                    'changed by formed': why == 'formed', 'changed only by held': why == 'held'})


def expected(row):
    """The future of the move that was played: the highest value among the finished comparisons starting with it."""
    rows = [r for r in finished(row.get('compared')) if r['first'] == row['index']]
    return rows[best(rows, lambda r: r['value'])]['fed_only'] if rows else None


def target_round(rnd):
    """The round at whose start the comparisons of round `rnd` end (7: the end of the game)."""
    return 4 if rnd <= 3 else rnd+1


def against_real(item, at, end):
    """One decision {'now', 'fed', 'why'}: `at` the seat's real {'formed', 'held'} at the horizon, `end` its federations at the end."""
    fed, count = item['fed'], Counter(decisions=1)
    count['formed expected > real'] += fed['formed'] > at['formed']
    count['formed expected = real'] += fed['formed'] == at['formed']
    count['formed expected < real'] += fed['formed'] < at['formed']
    if item['why'] == 'held':
        count['held-changed'] += 1
        # power may have become a federation by then: that is not missing power
        count['held-changed: power not there at the horizon'] += at['formed'] <= fed['formed'] and at['held'] < fed['held']
        count['held-changed: another federation by the horizon'] += at['formed'] > item['now']
        count['held-changed: another federation by the end'] += end > item['now']
    return count


def main():
    root = Path(__file__).resolve().parents[1]
    os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
    sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(root/'baseline-teacher-20260917'), str(root/'tools')]
    import teacher_patches as tp
    from gaia_rl import Environment
    from research_plans.teacher import reached_horizon
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    # the factory only for its switches: the power held is counted as in the game
    getattr(tp, next(n for n in dir(tp) if n.endswith('_fednext_fedonly')))(result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rounds, items, at, formed_in = defaultdict(Counter), [], {}, defaultdict(list)

    def look(state):
        for target in range(4, 8):
            if target not in at and reached_horizon(state, target):
                at[target] = [tp.fed_only_leaf(state, p, target == 7) for p in state['players']]
    for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
        row = json.loads(line)
        state = json.loads(env.snapshot_json())['state']
        look(state)
        now = [tp._federations_formed(p) for p in state['players']]
        count = summarize(row.get('compared'))
        if count:
            rounds[row['round']] += count
            rounds['all'] += count
            fed = expected(row)
            if fed:
                items.append({'round': row['round'], 'seat': row['seat'], 'now': now[row['seat']], 'fed': fed,
                              'why': changed_by(finished(row['compared']))})
            else:
                rounds['all']['the move played was not compared'] += 1
        env.step(row['decision_id'], row['index'])
        after = json.loads(env.snapshot_json())['state']
        for seat, p in enumerate(after['players']):
            formed_in[seat] += [state['round']]*(tp._federations_formed(p)-now[seat])
    look(after)
    print('1. comparisons')
    for rnd, count in rounds.items():
        print('  R', rnd, dict(count))
    print('2-3. expected for the move played against the real game')
    real = defaultdict(Counter)
    for item in items:
        target, seat = target_round(item['round']), item['seat']
        if target in at and 7 in at:
            count = against_real(item, at[target][seat], at[7][seat]['formed'])
            real[f"R{item['round']}"] += count
            real[result['factions'][seat]] += count
            real['all'] += count
        else:
            real['all']['horizon not reached'] += 1
    for name, count in real.items():
        print('  ', name, dict(count))
    print('federations formed in round', {result['factions'][s]: formed_in[s] for s in sorted(formed_in)}, '| VP (reference only)', result.get('scores'))


if __name__ == '__main__':
    main()
