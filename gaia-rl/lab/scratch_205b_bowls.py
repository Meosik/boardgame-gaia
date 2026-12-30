"""Power bowls of the federating seat right after each FormFederation (R1-3), by arm. Run via tools/lab_env_run.py."""
import gzip, json, sys
from pathlib import Path
from gaia_rl import Environment

run = Path(sys.argv[1])
low = 0; total = 0; skipped = 0; counts = {}
for g in sorted(run.glob('pair-*/game-*')):
    res = json.loads((g/'result.json').read_text())
    env = Environment(res['seed'], 2000)
    rows = [json.loads(l) for l in gzip.open(g/'decisions.jsonl.gz', 'rt')]
    ok = True
    for row in rows:
        snap = json.loads(env.snapshot_json())
        st = snap['state']
        fed = None
        if snap.get('player') is not None and row['index'] < len(snap.get('candidates') or []):
            a = snap['candidates'][row['index']]['action']
            if a.get('type') == 'FormFederation' and st['round'] <= 3:
                fed = (snap['player'], st['round'], a.get('token'))
        try:
            env.step(row['decision_id'], row['index'])
        except RuntimeError:
            ok = False; break
        if fed:
            seat, rnd, tok = fed
            p = json.loads(env.snapshot_json())['state']['players'][seat]
            pw = p['resources']['power']
            n = pw['bowl1'] + pw['bowl2'] + pw['bowl3'] + (1 if pw.get('brainstone') is not None else 0)
            arm = 'A' if seat in res['a_seats'] else 'B'
            total += 1
            if n < 2:
                low += 1
                print('LOW', g.parent.name, g.name, res['factions'][seat], arm, 'R%d' % rnd, tok, pw)
            counts.setdefault(arm, []).append(n)
    if not ok:
        skipped += 1
print('federations', total, 'below 2 tokens', low, 'skipped games', skipped)
for arm, v in sorted(counts.items()):
    print(arm, 'n', len(v), 'min', min(v), 'mean', round(sum(v) / len(v), 1), 'hist', {k: v.count(k) for k in sorted(set(v))})
