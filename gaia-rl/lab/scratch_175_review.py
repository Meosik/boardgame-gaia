"""175 review from decision rows only (replay fails in the work tree: candidate index out of bounds)."""
import gzip, json, sys
from collections import Counter, defaultdict
from pathlib import Path

run = Path(sys.argv[1]).expanduser()
dec = defaultdict(list)
fed = defaultdict(list)
seats = Counter(); first = defaultdict(list); fedseat = defaultdict(Counter)
cap = defaultdict(list); capk = defaultdict(Counter)
hits = Counter(); kinds = Counter(); fedin = Counter(); dup = 0; bdec = 0; probe = None
for g in sorted(run.glob('pair-*/game-*')):
    res = json.loads((g/'result.json').read_text())
    if not res.get('complete'):
        print('incomplete', g); continue
    for s in range(len(res['factions'])):
        seats['A' if s in res['a_seats'] else 'B'] += 1
    seen = set()
    rows = sorted((json.loads(l) for l in gzip.open(g/'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))
    for row in rows:
        rnd = int(row['round']); a = row['arm']; seat = int(row['seat'])
        act = (row.get('chosen') or {}).get('action') or {}
        if act.get('type') == 'FormFederation':
            fed[a].append(rnd); fedseat[a][(g.name, seat)] += 1
            if (g, seat) not in seen:
                seen.add((g, seat)); first[a].append(rnd)
        if not 1 <= rnd <= 3:
            continue
        dec[a].append((float(row.get('seconds') or 0), int(row.get('completed_comparisons') or 0)))
        if float(row.get('seconds') or 0) > 60:
            comp = row.get('compared') or []
            cap[a].append((len(comp), int(row.get('completed_comparisons') or 0), row['round']))
            capk[a].update(str(c.get('family')) for c in comp if c.get('complete') in (True, 'True'))
        if a == 'B':
            bdec += 1
            for h in row.get('switch_hits') or []:
                hits[str(h)[:50]] += 1
            comp = row.get('compared') or []
            if probe is None and len(comp) > 2:
                probe = comp[1]
            kinds.update(str(c.get('kind') or c.get('slot') or c.get('family')) for c in comp)
            if any('Federation' in json.dumps(c) for c in comp):
                fedin[rnd] += 1
            keys = [json.dumps(c.get('first'), sort_keys=True) + str(c.get('goal')) for c in comp]
            dup += len(keys) - len(set(keys))
print('probe', {k: str(v)[:60] for k, v in (probe or {}).items()})
for a in 'AB':
    d = dec[a]; n = len(d); secs = sorted(s for s, _ in d)
    print(a, 'R1-3 dec', n, 'completed/dec %.2f' % (sum(c for _, c in d)/n),
          '>60s %.2f%%' % (100*sum(s > 60 for s in secs)/n), '>100s', sum(s > 100 for s in secs),
          '>300s', sum(s > 300 for s in secs), 'med %.2f p90 %.2f max %.1f' % (secs[n//2], secs[int(n*.9)], secs[-1]))
    f = fed[a]
    print(a, 'seats', seats[a], 'feds R1-3', sum(r <= 3 for r in f), 'per seat %.2f' % (sum(r <= 3 for r in f)/seats[a]),
          'by round', sorted(Counter(f).items()), 'first', sorted(Counter(first[a]).items()),
          'seats with 0', seats[a] - len(first[a]))
for a in 'AB':
    c = cap[a]
    print(a, 'cap-hit', len(c), 'compared/dec %.2f completed/dec %.2f' % (sum(x[0] for x in c)/len(c), sum(x[1] for x in c)/len(c)),
          'by round', sorted(Counter(x[2] for x in c).items()), 'completed families', capk[a].most_common(6))
print('B R1-3 decisions', bdec, 'switch_hits', hits.most_common(8))
print('compared kinds', kinds.most_common(14))
print('B decisions with a federation in compared, by round', sorted(fedin.items()), 'dup', dup)
