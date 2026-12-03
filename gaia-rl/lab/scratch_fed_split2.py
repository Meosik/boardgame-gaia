"""Every federation formed: with the SAME buildings, how many mines turned into trading stations first would have made two federations that
stand together (at most 10 satellites in all, at most 5 each), and what those upgrades cost against the stock of that moment
(2 ore + 3 credits beside an opponent within 2, else 6).  Places only: tokens and the turns it takes are shown, not checked.
  scratch_fed_split2.py <run dir> [<run dir> ...]
"""
import gzip
import itertools
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
from gaia_rl import Environment
import fed_reach
import teacher_patches as tp

SHORT = {'Mine': 'M', 'TradingStation': 'TS', 'ResearchLab': 'RL', 'PlanetaryInstitute': 'PI', 'Academy': 'AC'}
total = Counter()
for run in sys.argv[1:]:
    for game in sorted(Path(run).glob('pair-*/game-*')):
        result = json.loads((game/'result.json').read_text())
        env, facs = Environment(result['seed'], 2000), result['factions']
        print('#', Path(run).name)
        for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
            row = json.loads(line)
            snap = json.loads(env.snapshot_json())
            st, seat = snap['state'], snap.get('player')
            a = snap['candidates'][row['index']]['action']
            if seat is not None and a.get('type') == 'FormFederation' and facs[seat] != 'Ivits':
                p = st['players'][seat]
                fed = {str(h) for h in p['federated_hexes']}
                kinds = {str(s['hex']): SHORT.get(tp._structure_kind(s), '?') for s in p['structures'] if str(s['hex']) not in fed and tp._structure_power(s)}
                own = {str(s['hex']): tp._fed_power(p, s) for s in p['structures'] if str(s['hex']) in kinds}
                closed = fed | {n for h in fed for n in fed_reach.neighbors(h)} | {str(c) for c in (st['board'].get('spaceship_tiles') or {}).values()}
                space = [h for h, c in st['board']['hexes'].items() if not c.get('planet') and not c.get('structures') and h not in closed]
                need, mines = tp._fed_threshold(p), [h for h, k in kinds.items() if k == 'M']
                used = [h for h in a['hexes'] if h in kinds]
                total['federations'] += 1
                total[f'{len(used)} buildings'] += 1
                total[f'{sum(kinds[h] == "M" for h in used)} mines'] += 1
                found = None
                stations = sum(k == 'TS' for k in kinds.values()) + sum(tp._structure_kind(s) == 'TradingStation' for s in p['structures'] if str(s['hex']) in fed)
                for k in range(0, min(4, len(mines), 4-stations)+1):
                    if sum(own.values())+k < 2*need:
                        continue
                    best = None
                    for ups in itertools.combinations(mines, k):
                        feds = fed_reach.plan(space, {**own, **dict.fromkeys(ups, 2)}, 10, need, 2)
                        if len(feds) == 2 and feds[1][0] >= need and max(f[1] for f in feds) <= 5:
                            sats = sum(f[1] for f in feds)
                            if best is None or sats < best[0]:
                                best = sats, ups, feds
                    if best:
                        found = k, best
                        break
                r, w = p['resources'], p['resources']['power']
                text = f"row{i} {facs[seat]} R{st['round']} outside {sum(own.values())} in {len(own)} | formed {'+'.join(sorted(kinds[h] for h in used))} sats {len(a['satellite_hexes'])}"
                if found:
                    k, (sats, ups, feds) = found
                    near = {str(s['hex']) for q in st['players'] if q is not p for s in q['structures']}
                    cost = sum(3 if any(tp._hex_distance(h, n) <= 2 for n in near) else 6 for h in ups)
                    total[f'two after {k} trading stations'] += 1
                    text += (f" | TWO after {k} TS {ups} (ore {2*k} credits {cost}; stock o{r['ore']} c{r['credits']} tokens {w['bowl1']+w['bowl2']+w['bowl3']}) "
                             f"sats {[f[1] for f in feds]} {['+'.join(sorted(kinds[h] if h not in ups else 'TS' for h in f[2])) for f in feds]}")
                print(text)
            env.step(row['decision_id'], row['index'])
print(dict(sorted(total.items())))
