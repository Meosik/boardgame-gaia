import os, sys, runpy
os.environ['GAIA_ENGINE_FIXES_2'] = '1'
ENG = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-171-fedround-161-offon-engine'
sys.path[:0] = [ENG, 'gaia-rl/python', 'gaia-rl/baseline-teacher-20260917', 'gaia-rl/tools']
import gaia_rl
print(gaia_rl.__file__)
for arm in ('off', 'on'):
    print('==', arm)
    sys.argv = ['charge_rounds.py', '--games', '/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-171-fedround-161-offon/' + arm]
    runpy.run_path('gaia-rl/tools/charge_rounds.py', run_name='__main__')
