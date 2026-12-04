"""A copy of python/gaia_rl with the engine library just built, for one job: the installed engine of the checkout stays as it is.
  cargo build --release --features python --config "env.PYO3_PYTHON='<venv python>'"      (in gaia-rl)
  engine_copy.py <new directory>          then PYTHONPATH=<new directory>:..."""
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    out = Path(sys.argv[1]).resolve()
    if (out/'gaia_rl').exists():
        raise SystemExit(f'{out}/gaia_rl exists')
    shutil.copytree(ROOT/'python'/'gaia_rl', out/'gaia_rl', ignore=shutil.ignore_patterns('__pycache__', '_native*'))
    shutil.copy2(ROOT/'target'/'release'/'libgaia_rl.so', out/'gaia_rl'/('_native'+sysconfig.get_config_var('EXT_SUFFIX')))
    check = 'import sys; sys.path.insert(0, sys.argv[1]); import gaia_rl; print(gaia_rl.__file__, gaia_rl.ENGINE_BUILD_ID)'
    subprocess.run([sys.executable, '-c', check, str(out)], check=True)


if __name__ == '__main__':
    main()
