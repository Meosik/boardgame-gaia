"""A fed_only game (E504) read from its decision log: did the new evaluation do anything, and where did the federations come from?
  fed_only_report.py <game dir>
Per round, over the decisions with two or more finished comparisons: how often the compared futures differed in federations formed, in power
held, in neither; how often the new value picked another first move than the old value would have (same comparisons), and which key decided;
how many different first moves were compared.  The federations really formed: lab/scratch_151d_fedleft.py (engine replay).
"""
import gzip
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


def best(rows, key):
    return max(range(len(rows)), key=lambda i: (key(rows[i]), -i))


def summarize(rows):
    """Counter of one decision's comparisons (rows with `fed_only`), None with fewer than two."""
    rows = [r for r in rows if r.get('complete') and r.get('fed_only')]
    if len(rows) < 2:
        return None
    fed = [r['fed_only'] for r in rows]
    count = Counter(decisions=1)
    count['first moves 1'] += len({r['first'] for r in rows}) == 1
    count['first moves 2'] += len({r['first'] for r in rows}) == 2
    count['first moves 3+'] += len({r['first'] for r in rows}) >= 3
    formed, held = len({f['formed'] for f in fed}) > 1, len({f['held'] for f in fed}) > 1
    count['formed differs'] += formed
    count['only held differs'] += held and not formed
    count['all equal'] += not held and not formed
    old = best(rows, lambda r: r['fed_only']['old'])
    only_formed = best(rows, lambda r: (r['fed_only']['formed'], r['fed_only']['old']))
    new = best(rows, lambda r: (r['fed_only']['formed'], r['fed_only']['held'], r['fed_only']['old']))
    count['changed by formed'] += rows[only_formed]['first'] != rows[old]['first']
    count['changed (formed, then held)'] += rows[new]['first'] != rows[old]['first']
    return count


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    rounds, played = defaultdict(Counter), 0
    for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
        row = json.loads(line)
        count = summarize(row.get('compared') or [])
        if count:
            rounds[row['round']] += count
            rounds['all'] += count
            rows = [r for r in row['compared'] if r.get('complete') and r.get('fed_only')]
            played += row['index'] == rows[best(rows, lambda r: r['value'])]['first']
    for rnd, count in rounds.items():
        print('R', rnd, dict(count))
    print('the move with the highest new value was played', played, 'of', rounds['all']['decisions'])
    print(result['factions'], 'VP (reference only)', result.get('scores'))


if __name__ == '__main__':
    main()
