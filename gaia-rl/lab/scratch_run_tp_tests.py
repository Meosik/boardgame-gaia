"""Run gaia-rl/tools/test_teacher_patches.py with the engine flag and paths set (bot turns cannot prefix env vars).
Args: unittest -k patterns (none = whole file)."""
import os
import sys
import unittest

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = ['gaia-rl/python', 'gaia-rl/baseline-teacher-20260917', 'gaia-rl/tools']
loader = unittest.TestLoader()
loader.testNamePatterns = [f'*{p}*' for p in sys.argv[1:]] or None
suite = loader.loadTestsFromName('test_teacher_patches')
result = unittest.TextTestRunner(verbosity=1).run(suite)
sys.exit(not result.wasSuccessful())
