"""211 review: move HANDOFF table row 198 and 5a E882 verbatim to the archive (section 7 size rule)."""
from pathlib import Path

h = Path("gaia-rl/lab/HANDOFF.md")
a = Path("gaia-rl/lab/HANDOFF-archive.md")
lines = h.read_text().split("\n")
row = [l for l in lines if l.startswith("| 198 |")]
e882 = [l for l in lines if l.startswith("- E882(")]
assert len(row) == 1 and len(e882) == 1
lines = [l for l in lines if l not in (row[0], e882[0])]
text = "\n".join(lines)
text = text.replace("197은 2026-12-30 210 정리 때)", "197은 2026-12-30 210 정리 때, 198은 2026-12-31 211 정리 때)", 1)
text = text.replace("E881은 E896 때 이동.", "E881은 E896 때, E882는 E897 때 이동.", 1)
text = text.replace("지금 목록은 E882부터;", "지금 목록은 E883부터;", 1)
h.write_text(text)

arc = a.read_text().rstrip("\n")
arc += (
    "\n\n## 2장 결과표 198 (2026-12-31 HANDOFF 2장에서 그대로 이동, 211 정리 때)\n\n"
    "| 사이클 | 내용 | 결과 | 상태 |\n|---|---|---:|---|\n" + row[0] + "\n"
    "\n## 5a E882 (2026-12-31 HANDOFF 5a에서 그대로 이동, E897 커밋 때)\n\n" + e882[0] + "\n"
)
a.write_text(arc)
print("moved 198 and E882")
