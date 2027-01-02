"""E915/224: run scratch_221_replay.py in this process and dump the failing rollout frame on 'No eligible continuation'
(the replay searches in-process, so parallel_search's dump hook never runs).

  usage: scratch_224_dump.py DUMP_DIR <scratch_221_replay.py args...>
"""
import runpy
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent/'tools'))
import rollout_dump  # noqa: E402

out = sys.argv[1]
sys.argv = [str(here/'scratch_221_replay.py'), *sys.argv[2:]]
try:
    runpy.run_path(sys.argv[0], run_name='__main__')
except ValueError as exc:
    print('ValueError:', exc, '-> dump', rollout_dump.dump_no_continuation(exc, out))
