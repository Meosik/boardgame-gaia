"""Are a seat's starting mines (setup-phase builds) inside its first federation? Read only.

  scratch_152_start_mines_fed.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    from gaia_rl import Environment
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    facs = result['factions']
    start = {}
    done = set()
    for i, row in enumerate(rows):
        env.step(row['decision_id'], row['index'])
        state = json.loads(env.snapshot_json())['state']
        for seat, p in enumerate(state['players']):
            if state['round'] in (0, None) or 'Setup' in str(state.get('phase')):
                start[seat] = [str(s['hex']) for s in p['structures']]
            fed = {str(h) for h in p.get('federated_hexes') or []}
            if fed and seat not in done:
                done.add(seat)
                inside = [h for h in start.get(seat, []) if h in fed]
                out = [str(s['hex']) for s in p['structures'] if str(s['hex']) not in fed]
                print(f"{facs[seat]} R{state['round']} row{i}: start {start.get(seat)} -> inside {len(inside)}/{len(start.get(seat, []))}, "
                      f"fed buildings {len([s for s in p['structures'] if str(s['hex']) in fed])}, outside {len(out)}")
                if len(sys.argv) > 2 and facs[seat] in sys.argv[2:]:
                    import teacher_patches as tp
                    st = start.get(seat, [])
                    print('  start distances', {f'{a}~{b}': tp._hex_distance(a, b) for k, a in enumerate(st) for b in st[k+1:]})
                    print('  federated hexes', sorted(fed), '| buildings', {str(s['hex']): s['kind'] for s in p['structures']})


if __name__ == '__main__':
    main()
