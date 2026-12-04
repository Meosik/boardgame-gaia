"""E546: E543's six scenes of 159 and the stop position of 160 with the fixed queue_order, one after another (scratch_159_round_queue.py ... order plain).
  scratch_160_scenes.py <159 game dir> <160 game dir>"""
import subprocess
import sys
from pathlib import Path

tool = Path(__file__).with_name('scratch_159_round_queue.py')
for game, rows in ((sys.argv[1], (57, 91, 92, 96, 22, 150)), (sys.argv[2], (192,))):
    for row in rows:
        done = subprocess.run([sys.executable, str(tool), game, str(row), 'order', 'plain'], capture_output=True, text=True)
        lines = done.stdout.splitlines()
        print('row', row, 'exit', done.returncode, *[x[:230] for x in lines if x.startswith(('##', 'end')) or 'plans 0' not in x and ' plans ' in x or ', was ' in x],
              sep='\n  ', flush=True)
        if done.returncode:
            print(done.stderr[-600:], flush=True)
