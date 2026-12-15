"""193: one seat's building moves R1-R3 (step, round, type, coord, distance to nearest own and nearest rival building).
Args: seed faction."""
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from scratch_place_diag import dist  # noqa: E402

RUN = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-193-fedroom-183seeds-r3')
seed, want = sys.argv[1], sys.argv[2]
sys.argv = sys.argv[:1]
for g in sorted(RUN.glob('pair-*/game-*')):
    res = json.loads((g / 'result.json').read_text())
    if res['seed'] != seed:
        continue
    print(g.relative_to(RUN), res['factions'], res['scores'])
    seat = res['factions'].index(want)
    own, rival = [], []
    for n, line in enumerate(gzip.open(g / 'decisions.jsonl.gz', 'rt')):
        r = json.loads(line)
        a = (r.get('chosen') or {}).get('action') or {}
        c = a.get('coord')
        if r['seat'] == seat and a.get('type') not in (None,):
            if c or a.get('type') in ('Pass', 'Research', 'PowerAction', 'SpecialAction'):
                pass
        if not c:
            if r['seat'] == seat and a.get('type') in ('Pass', 'Research', 'FormFederation'):
                print('  step %3d R%d %s %s' % (n, r['round'], a.get('type'), {k: v for k, v in a.items() if k != 'type'}))
            continue
        h = tuple(int(x) for x in c.split(','))
        if r['seat'] == seat:
            do = min((dist(h, x) for x in own if x != h), default=None)
            dr = min((dist(h, x) for x in rival), default=None)
            print('  step %3d R%d %-26s %-7s %s own %s rival %s n=%d' % (
                n, r['round'], a.get('type'), c, a.get('to') if a.get('to') else '', do, dr,
                len(r.get('candidates') or []) if isinstance(r.get('candidates'), list) else -1))
            if h not in own:
                own.append(h)
        elif a.get('type') not in ('Upgrade',) and h not in rival:
            rival.append(h)
