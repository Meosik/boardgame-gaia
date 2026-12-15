"""Run any gaia-rl/tools/<tool>.py with 193's engine flags (satellite cap 4,5, one route) and engine copy.
Args: <tool name without .py> then the tool's own args."""
import os
import runpy
import sys

RUN = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-193-fedroom-183seeds-r3'
os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
rl = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RUN + '-engine', os.path.join(rl, 'baseline-teacher-20260917'), os.path.join(rl, 'tools')]
sys.argv = [os.path.join(rl, 'tools', sys.argv[1] + '.py')] + sys.argv[2:]
runpy.run_path(sys.argv[0], run_name='__main__')
