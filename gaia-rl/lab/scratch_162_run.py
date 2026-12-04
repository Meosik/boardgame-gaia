"""Run another lab script with the engine copy of game 162 (its candidate numbers differ from the installed engine's once Nevlas has the institute).
  scratch_162_run.py <script.py> [its arguments]"""
import runpy
import sys
from pathlib import Path

COPY = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-162-nevlas-institute-one-game-engine'
sys.path.insert(0, str(COPY))
import gaia_rl  # noqa: E402  (stays in sys.modules, whatever the script puts in front of sys.path)

assert str(COPY) in gaia_rl.__file__, gaia_rl.__file__
sys.argv = sys.argv[1:]
sys.path.insert(0, str(Path(sys.argv[0]).resolve().parent))
runpy.run_path(sys.argv[0], run_name='__main__')
