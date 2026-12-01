"""152 Firaks R1-R4: at each own decision, resources, buildings, PI upgrade candidates and the chosen action. Read only.
  scratch_firaks_pi_152.py
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]
G = LAB/'runs/lab-152-fedtokens-one-game/pair-000/game-0-A02'

import teacher_patches as tp
from gaia_rl import Environment

result = json.loads((G/'result.json').read_text())
FS = result['factions'].index('Firaks')
tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
    result['seed'], bgg_openings=True, shared_factions=True)
env = Environment(result['seed'], 2000)
rows = [json.loads(l) for l in gzip.open(G/'decisions.jsonl.gz', 'rt')]
shown = False


def short(a):
    s = json.dumps(a, separators=(',', ':'))
    return s[:100]


for i, row in enumerate(rows):
    snap = json.loads(env.snapshot_json())
    st, seat = snap['state'], snap.get('player')
    if st['round'] > 6:
        break
    cands = snap['candidates']
    if len(cands) <= row['index'] or cands[row['index']]['action'] != row['chosen']['action']:
        print('diverged at row', i, 'round', st['round']); break
    if seat == FS and st['round'] >= 1:
        p = st['players'][seat]
        if not shown:
            shown = True
            print('player keys', sorted(p.keys()))
            print('sample struct', str(p.get('structures', [])[:1])[:200])
        kinds = Counter(str(s.get('kind')) for s in p.get('structures', []))
        pi_c = [c['action'] for c in cands if 'PlanetaryInstitute' in json.dumps(c['action'])]
        res = p.get('resources')
        if pi_c or 'Upgrade' in json.dumps(row['chosen']) or 'Pass' in json.dumps(row['chosen']):
          print(f"R{st['round']} row{i} res={res} pow={p.get('power')} bld={dict(kinds)} PIcand={len(pi_c)} "
              f"chosen={short(row['chosen']['action'])} sel={row.get('selected')}")
    env.step(row['decision_id'], row['index'])
