"""federation_chances.py with the 192e/192f engine flags (federation cap 4,5 + one route)."""
import os
import runpy
import sys

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.argv = ['federation_chances.py', *sys.argv[1:]]
runpy.run_path('gaia-rl/tools/federation_chances.py', run_name='__main__')
