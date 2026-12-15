"""192d Terrans R3 (and R2 step 111/117): which moves each ban blocked, what was compared."""
import gzip
import json
import sys

path = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-192d-cap15-p4-seed2-one-game/pair-000/game-0-A02/decisions.jsonl.gz'
rows = [json.loads(line) for line in gzip.open(path)]
steps = {int(s) for s in sys.argv[1:]} or {117, 126, 130, 136}


def short(a):
    a = a.get('action', a) if isinstance(a, dict) else a
    if not isinstance(a, dict):
        return str(a)[:50]
    rest = {k: v for k, v in a.items() if k not in ('type', 'tech_tile_choice')}
    return f"{a.get('type')} {json.dumps(rest)[:45]}"


for r in rows:
    if r['seat'] != 1 or r['step'] not in steps:
        continue
    print('== R', r['round'], 'step', r['step'], 'chosen', short(r['chosen']), 'sel', r.get('selected'))
    for reason, moves in (r.get('blocked_reasons') or {}).items():
        if 'pruning' in reason:
            continue
        ms = moves if isinstance(moves, list) else [moves]
        print('  BLOCK', reason[:70], '->', '; '.join(short(m) for m in ms[:12]))
    for c in (r.get('compared') or [])[:6]:
        print('  CMP', json.dumps(c, ensure_ascii=False)[:160])
    print('  menu', json.dumps(r.get('menu'), ensure_ascii=False)[:200])
