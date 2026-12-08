"""Run another lab script with a given engine copy imported first.
  scratch_engine_run.py <engine copy dir> <script.py> [its arguments]"""
import runpy
import sys
from pathlib import Path

COPY = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(COPY))
import gaia_rl  # noqa: E402

assert str(COPY) in gaia_rl.__file__, gaia_rl.__file__
sys.argv = sys.argv[2:]
sys.path.insert(0, str(Path(sys.argv[0]).resolve().parent))
runpy.run_path(sys.argv[0], run_name='__main__')
