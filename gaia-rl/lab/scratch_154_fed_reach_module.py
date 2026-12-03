"""tools/fed_reach.py against the first exact script (scratch_154_fed_reach.sets) on every decision of 154 before a seat's first
federation: same front, and the time of one uncached call.   scratch_154_fed_reach_module.py <game dir>
"""
import gzip
import json
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import scratch_154_fed_reach as first      # sets sys.path and the engine fixes; main() runs only as a script
import fed_reach
import teacher_patches as tp
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
env, same, different, times = Environment(result['seed'], 2000), 0, 0, []
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    snap = json.loads(env.snapshot_json())
    st, seat = snap['state'], snap.get('player')
    if seat is not None and 'ActionPhase' in str(st['phase']) and not st['players'][seat].get('federated_hexes'):
        p = st['players'][seat]
        power = {str(s['hex']): tp._fed_power(p, s) for s in p['structures'] if tp._structure_power(s)}
        ships = {str(c) for c in (st['board'].get('spaceship_tiles') or {}).values()}
        space = {h for h, c in st['board']['hexes'].items() if not c.get('planet') and not c.get('structures') and h not in ships}
        fed_reach._fronts.clear()
        t = time.perf_counter()
        new = fed_reach.front(space, power)
        times.append((time.perf_counter()-t, len(fed_reach._groups(power))))
        old, top = [], 0
        for s, q, _ in sorted(first.sets(st, p), key=lambda x: (x[0], -x[1])):
            if q > top and s < 99:
                top = q
                old.append((s, q))
        if tuple(old) == new:
            same += 1
        else:
            different += 1
            print(f'row{i}', old, new)
    env.step(row['decision_id'], row['index'])
print('same', same, 'different', different)
for k in sorted({g for _, g in times}):
    ts = [1000*t for t, g in times if g == k]
    print(f'{k} groups: {len(ts)} calls, mean {sum(ts)/len(ts):.1f} ms, max {max(ts):.1f} ms')
