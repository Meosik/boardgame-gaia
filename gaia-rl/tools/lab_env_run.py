"""Run an analysis/replay tool with a lab run's engine environment.

Usage:
    gaia-rl/.venv/bin/python gaia-rl/tools/lab_env_run.py <run dir> <tool.py> [tool args...]

The GAIA_* variables are read from the run's queue file (gaia-rl/lab/queue/<name>.json)
or results file (gaia-rl/lab/results/<name>.json), where <name> is the run dir name
without the leading "lab-". A sibling "<run dir>-engine" directory, if present, becomes
GAIA_ENGINE_COPY and is put first on sys.path. Then the tool runs as __main__.
"""
import json
import os
import re
import runpy
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1] / 'lab'
QUEUE_DIR = LAB / 'queue'
RESULTS_DIR = LAB / 'results'
_ASSIGN = re.compile(r'\b(GAIA_[A-Z0-9_]+)=("[^"]*"|[^\s;]*)')


def parse_env(text):
    env = {}
    for name, value in _ASSIGN.findall(text):
        if name == 'GAIA_ENGINE_COPY':
            continue
        env[name] = value.strip('"')
    return env


def _script(cmd):
    if isinstance(cmd, str):
        return cmd
    cmd = list(cmd)
    if '-c' in cmd:
        i = cmd.index('-c')
        if i + 1 < len(cmd):
            return str(cmd[i + 1])
    return ' '.join(str(x) for x in cmd)


def find_command(name, queue_dir=None, results_dir=None):
    queue_dir = Path(queue_dir or QUEUE_DIR)
    results_dir = Path(results_dir or RESULTS_DIR)
    q = queue_dir / f'{name}.json'
    if q.is_file():
        data = json.loads(q.read_text())
        if 'run' in data:
            return _script(data['run'])
    r = results_dir / f'{name}.json'
    if r.is_file():
        data = json.loads(r.read_text())
        if 'command' in data:
            return _script(data['command'])
    raise SystemExit(f'lab_env_run: no run command for {name!r} in {q} or {r}')


def engine_copy(run_dir):
    run_dir = Path(str(run_dir).rstrip('/'))
    p = run_dir.parent / (run_dir.name + '-engine')
    return p.resolve() if p.is_dir() else None


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    run_dir = Path(argv[0].rstrip('/'))
    tool = argv[1]
    name = run_dir.name
    if name.startswith('lab-'):
        name = name[4:]
    env = parse_env(find_command(name))
    os.environ.update(env)
    print('lab_env_run: ' + ', '.join(f'{k}={v}' for k, v in env.items()), file=sys.stderr)
    root = Path(__file__).resolve().parents[1]
    paths = [root / 'python', root / 'baseline-teacher-20260917', root / 'tools',
             Path(tool).resolve().parent]
    eng = engine_copy(run_dir)
    if eng is not None:
        os.environ['GAIA_ENGINE_COPY'] = str(eng)
        paths.insert(0, eng)
        print(f'lab_env_run: GAIA_ENGINE_COPY={eng}', file=sys.stderr)
    for p in reversed(paths):
        sys.path.insert(0, str(p))
    if eng is not None:
        # Cache the copy's gaia_rl in sys.modules now: tools that later prepend
        # python/ to sys.path then keep the run's engine.
        import gaia_rl
        gfile = Path(gaia_rl.__file__).resolve()
        print(f'lab_env_run: gaia_rl={gfile}', file=sys.stderr)
        build = getattr(gaia_rl, 'ENGINE_BUILD_ID', None)
        if build is None:
            for attr in dir(gaia_rl):
                if 'BUILD' in attr:
                    build = f'{attr}={getattr(gaia_rl, attr)}'
                    break
        if build is not None:
            print(f'lab_env_run: ENGINE_BUILD_ID={build}', file=sys.stderr)
        if eng != gfile and eng not in gfile.parents:
            raise SystemExit(f'lab_env_run: gaia_rl imported from {gfile}, not from the '
                             f'engine copy {eng}')
    sys.argv = [tool] + list(argv[2:])
    runpy.run_path(tool, run_name='__main__')


if __name__ == '__main__':
    main(sys.argv[1:])
