"""Entries of HANDOFF 5a whose text says something was proposed / agreed but not built: entry number + the words around it. Read only.
  scratch_open_items.py <first entry number> <word> [<word> ...]
"""
import re
import sys
from pathlib import Path

text = (Path(__file__).parent/'HANDOFF.md').read_text(encoding='utf-8').splitlines()
first, words = int(sys.argv[1]), sys.argv[2:]
for line in text:
    m = re.match(r'- E(\d+)\(', line)
    if not m or int(m[1]) < first:
        continue
    last = -200
    for w in re.finditer('|'.join(map(re.escape, words)), line):
        if w.start()-last > 160:
            print(f'E{m[1]}: …{line[max(0, w.start()-110):w.end()+90]}…')
            last = w.start()
