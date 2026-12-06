"""Run the same Codex review inputs through several reviewer models and tabulate findings, time and failures.

Model ids are arguments (--models), never fixed in the comparison logic. The old reviewer answer in a results page
(the `## 검수` section) is cut from every prompt so it cannot leak into the new answer.

    gaia-rl/.venv/bin/python gaia-rl/tools/review_model_compare.py --output runs/x --models a,b
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402

DEFAULT_MODELS = 'gpt-6-astra,gpt-6.2-sol'
DEFAULT_ITEMS = ('review:review-000-charges-lab,review:review-001-e68-review-code,review:review-code-d60b9b0,'
                 'result:102-ships-vs-menu-tie-p2-full,design:103-ships-vs-menu80-4r,'
                 'design:106-ships-vs-menu1-allbase-1r')
OLD_REVIEW = '## 검수'


def stripped(text):
    """The page cut at the first line starting with `## 검수` (the old reviewer's answer)."""
    lines = []
    for line in text.splitlines(keepends=True):
        if line.startswith(OLD_REVIEW):
            break
        lines.append(line)
    return ''.join(lines)


def queue_spec(name):
    return json.loads((lab.LAB/'queue'/f'{name}.json').read_text())


def page_text(name):
    page = lab.LAB/'results'/f'{name}.md'
    return stripped(page.read_text()) if page.exists() else '(결과 파일 없음)'


def build_prompt(item):
    kind, _, name = item.partition(':')
    spec = queue_spec(name)
    if kind == 'review':
        result = spec.get('result')
        prompt = lab.code_prompt({k: v for k, v in spec.items() if k != 'result'})
        if result:
            prompt += f'\n반박할 A/B 결과: gaia-rl/lab/results/{result}.md\n\n{page_text(result)}'
        return prompt
    if kind == 'result':
        return lab.verdict_prompt(name, spec, page_text(name))
    if kind == 'design':
        return lab.design_prompt(name, {k: v for k, v in spec.items() if k != 'design_review'})
    raise SystemExit(f'알 수 없는 항목 종류: {item}')


def table(models, items, results):
    head = '| 항목 | ' + ' | '.join(models) + ' |'
    rows = [head, '|' + '---|'*(len(models)+1)]
    total = {m: [0, 0.0, 0] for m in models}
    for item in items:
        cells = []
        for m in models:
            r = results.get(item, {}).get(m)
            if not r:
                cells.append('-')
                continue
            cells.append(('실패' if r['failed'] else f"{r['findings']}") + f" · {r['seconds']:.0f}")
            total[m][0] += r['findings'] or 0
            total[m][1] += r['seconds']
            total[m][2] += r['failed']
        rows.append(f'| {item} | ' + ' | '.join(cells) + ' |')
    rows.append('| 합계 | ' + ' | '.join(f'{t[0]} · {t[1]:.0f} (실패 {t[2]})' for t in total.values()) + ' |')
    return '\n'.join(rows)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--models', default=DEFAULT_MODELS)
    ap.add_argument('--items', default=DEFAULT_ITEMS)
    ap.add_argument('--timeout-minutes', type=float, default=20)
    ap.add_argument('--output', required=True)
    args = ap.parse_args(argv)
    models = [m for m in args.models.split(',') if m]
    items = [i for i in args.items.split(',') if i]
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    results = {}
    for item in items:
        prompt = build_prompt(item)
        for model in models:
            lab.REVIEW_MODEL = model
            start = time.time()
            text, note = lab.codex_review(prompt, args.timeout_minutes*60)
            seconds = time.time() - start
            failed = text is None
            (out/f"{item.replace(':', '-')}--{model}.md").write_text(note if failed else text)
            results.setdefault(item, {})[model] = {
                'findings': None if failed else lab.findings(text), 'seconds': round(seconds, 1),
                'chars': len(text or ''), 'failed': failed, 'note': note}
            (out/'results.json').write_text(json.dumps({'models': models, 'items': results},
                                                       ensure_ascii=False, indent=1))
    print(table(models, items, results))
    return 0


if __name__ == '__main__':
    sys.exit(main())
