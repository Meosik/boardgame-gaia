"""E538: which first-federation queue is seen at each own turn while the action queue of scratch_159_round_queue.py is kept.
  scratch_159_better_fed.py <game dir> <row>      (prints [mines, satellites] of the kept moves, of those compared, of the one found)"""
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import round_queue

inner, shown = round_queue.better_federation, set()


def better_federation(snapshot, saved, steps):
    player = snapshot['state']['players'][snapshot['player']]
    out = inner(snapshot, saved, steps)
    line = (f"    own {round_queue.first_federation(player, saved['todo'])} seen {saved.get('seen')} "
            f"found {round_queue.queue_federation(player, steps)} {[s.name for s in steps or ()]} -> {out}")
    if line not in shown:
        shown.add(line)
        print(line)
    return out


round_queue.better_federation = better_federation
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], 'queue', 'plain']
runpy.run_path(str(Path(__file__).with_name('scratch_159_round_queue.py')), run_name='__main__')
