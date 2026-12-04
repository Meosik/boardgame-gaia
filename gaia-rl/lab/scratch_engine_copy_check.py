"""E555: which engine does a teacher_ab worker import with GAIA_ENGINE_COPY?   scratch_engine_copy_check.py <engine copy>"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import teacher_ab  # noqa: E402

teacher = {'source': str(ROOT/'baseline-teacher-20260917')}
for copy in (None, sys.argv[1]):
    os.environ.pop('GAIA_ENGINE_COPY', None)
    if copy:
        os.environ['GAIA_ENGINE_COPY'] = copy
    code = "import gaia_rl; print(gaia_rl.__file__, gaia_rl.ENGINE_BUILD_ID[:12])"
    subprocess.run([sys.executable, '-c', code], cwd=teacher['source'], env=teacher_ab._worker_env(teacher), check=True)
