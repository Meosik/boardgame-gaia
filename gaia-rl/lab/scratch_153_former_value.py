"""153 BalTaks R1-R2: what the evaluation gives for one research step on each track, and for one more Gaiaformer alone.
Real engine forks of ResearchAdvance from the logged positions (knowledge set to 4 when short; also with Gaia set to 3 and
the former that level brings).  Evaluation = the function the rollouts end with (preparation, the guide factory of 154).
No rollouts, read only.
  scratch_153_former_value.py <game dir> [former_qic]
"""
import copy
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    import guide_value as gv
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens_fedup2_targetmine(
        result['seed'], bgg_openings=True, shared_factions=True)
    if len(sys.argv) > 2 and sys.argv[2] == 'former_qic':
        tp._guide['former_qic'] = True
    import four_factions.preparation as prep
    print('flags', {k: tp._guide.get(k) for k in ('lf_frozen', 'lf_more', 'lf_tables', 'track_income', 'qic_reach', 'former_qic')},
          'potential', prep.potential.__name__)
    env = Environment(result['seed'], 2000)
    seat = result['factions'].index('BalTaks')
    seen = set()

    def value(state):
        return prep.potential(state, seat)

    def steps(state, label):
        sub = Environment.from_state_json(json.dumps(state), 2000)
        snap = json.loads(sub.snapshot_json())
        base = value(snap['state'])
        out = {}
        for i, c in enumerate(snap['candidates']):
            a = c['action']
            if a.get('type') != 'ResearchAdvance':
                continue
            after = json.loads(sub.fork(snap['decision_id'], i).snapshot_json())
            out[a['track']] = round(value(after['state']) - base, 2)
        print('   ', label, dict(sorted(out.items(), key=lambda kv: -kv[1])))

    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st = snap['state']
        if st['round'] > 2:
            break
        if snap.get('player') == seat and st['round'] >= 1 and 'ActionPhase' in str(st['phase']):
            p = st['players'][seat]
            key = (st['round'], p['research_tracks']['gaia'], len(p['structures']), p['resources']['ore'])
            if key not in seen:
                seen.add(key)
                print(f"row{i} R{st['round']} tracks {p['research_tracks']} formers {p['gaiaformers_total']} value {value(st):.2f}")
                now = copy.deepcopy(st)
                now['players'][seat]['resources']['knowledge'] = max(4, p['resources']['knowledge'])
                steps(now, 'step now        ')
                three = copy.deepcopy(now)
                q = three['players'][seat]
                if q['research_tracks']['gaia'] < 3:
                    q['research_tracks']['gaia'] = 3
                    q['gaiaformers_total'] += 1
                steps(three, 'step from Gaia 3')
                more = copy.deepcopy(st)
                more['players'][seat]['gaiaformers_total'] += 1
                qic = gv.incomes_value(st, [0, 0, 0, 1, 0, 0, 0])
                print(f"    one more former alone {value(more)-value(st):+.2f}; 1 QIC every later round at the evaluation's own price {qic:+.2f}")
        env.step(row['decision_id'], row['index'])


main()
