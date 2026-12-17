"""204: explain_decision with the run's engine env (satellite cap, one route, resource balance) and engine copy.

  scratch_204_explain.py <step> [--top N]
"""
import os
import runpy
import sys
from pathlib import Path

RUN = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-204-gimt-e823-one-game'
HERE = Path(__file__).resolve().parents[1]
os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_RESOURCE_BALANCE='1', GAIA_FEDERATION_SATELLITE_CAP='4,5',
                  GAIA_FEDERATION_ONE_ROUTE='1')
sys.path[:0] = [str(RUN.parent/(RUN.name + '-engine')), str(HERE/'baseline-teacher-20260917'), str(HERE/'tools')]
game = next(RUN.glob('pair-*/game-*'))
sys.argv = ['explain_decision.py', str(game), '--step', *sys.argv[1:]]
runpy.run_path(str(HERE/'tools/explain_decision.py'), run_name='__main__')
