"""183: export one replay of a past game with the engine copy that game was played with
(the work-tree engine cannot replay it).

  {python} lab/scratch_183_replay.py --engine DIR --game GAME_DIR --output EXPORT_DIR [--focus best] --out metrics.json"""
import argparse, json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ['GAIA_ENGINE_FIXES_2'] = '1'
sys.path[:0] = [str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--engine', default=None)
    ap.add_argument('--game', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--focus', default='best')
    ap.add_argument('--jobs', default='1')        # accepted for the lab template, unused
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    if args.engine and Path(args.engine).exists():
        sys.path.insert(0, str(Path(args.engine).resolve()))
    import gaia_rl
    print('engine', gaia_rl.__file__, flush=True)
    import ab_replays
    sys.argv = ['ab_replays.py', 'export', args.game, '--output', args.output, '--focus', args.focus]
    ab_replays.main()
    out_dir = Path(args.output).resolve()
    files = sorted(p.name for p in out_dir.iterdir()) if out_dir.is_dir() else []
    metrics = {'engine': gaia_rl.__file__, 'output': str(out_dir), 'files': files}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(metrics, indent=1))


if __name__ == '__main__':
    main()
