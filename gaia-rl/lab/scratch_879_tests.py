"""Run tools unit tests with the teacher paths (no env assignment needed in bot turns).
Usage: gaia-rl/.venv/bin/python gaia-rl/lab/scratch_879_tests.py test_owner_bans [test_x ...]"""
import os
import sys
import unittest

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for sub in ('python', 'tools', 'baseline-teacher-20260917'):
    sys.path.insert(0, os.path.join(root, sub))
os.chdir(os.path.join(root, 'tools'))
suite = unittest.defaultTestLoader.loadTestsFromNames(sys.argv[1:])
result = unittest.TextTestRunner(verbosity=1).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
