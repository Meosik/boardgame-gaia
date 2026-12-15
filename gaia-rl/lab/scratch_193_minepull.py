"""Do R1-R3 new mines move toward opponents (owner 12-16, E769)? Per run: new mines (not starting structures) and their
distance to the nearest opponent structure at build time; share within 2 (a later 3-credit trading station). In runs with
ts_cheap, also mines built by a seat after ts_cheap fired for it. Decision logs only. Args: run names."""
import gzip
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from scratch_place_diag import dist  # noqa: E402

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
MINE_TYPES_SKIP = {'Upgrade', 'GaiaFormation', 'TFMarsGaiaFormation', 'RebellionFreeTradingStation', 'FormFederation',
                   'PlaceStartingStructure'}
for name in sys.argv[1:]:
    all_d, after_d = [], []
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        fac = json.loads((g / 'result.json').read_text())['factions']
        own = {i: set() for i in range(len(fac))}
        fired = set()
        for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
            r = json.loads(line)
            if r['round'] > 3:
                break
            s = r['seat']
            if 'ts_cheap' in (r.get('switch_hits') or []):
                fired.add(s)
            a = (r.get('chosen') or {}).get('action') or {}
            c = a.get('coord')
            if not c:
                continue
            h = tuple(int(x) for x in c.split(','))
            t = a.get('type')
            new_mine = t not in MINE_TYPES_SKIP and h not in own[s] and r['round'] >= 1
            if new_mine:
                rivals = [x for j in own if j != s for x in own[j]]
                d = min((dist(h, x) for x in rivals), default=99)
                all_d.append(d)
                if s in fired:
                    after_d.append(d)
            if t not in ('GaiaFormation', 'TFMarsGaiaFormation', 'FormFederation'):
                own[s].add(h)

    def show(label, ds):
        if ds:
            print('  %-22s n=%3d median %.1f mean %.2f within2 %d/%d (%.0f%%)' % (
                label, len(ds), statistics.median(ds), statistics.mean(ds), sum(d <= 2 for d in ds), len(ds),
                100 * sum(d <= 2 for d in ds) / len(ds)))
    print(name)
    show('all new mines R1-3', all_d)
    show('after ts_cheap fired', after_d)
