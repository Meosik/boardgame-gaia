"""E888: move 5a E873 to the archive (section 7 size rule)."""
from pathlib import Path

H = Path("gaia-rl/lab/HANDOFF.md")
A = Path("gaia-rl/lab/HANDOFF-archive.md")
lines = H.read_text().split("\n")
j = next(i for i, l in enumerate(lines) if l.startswith("- E873("))
e873 = lines.pop(j)
text = "\n".join(lines)
old = "지금 목록은 E873부터; E868–E872는 2026-12-30 206 정리 때 이동."
assert old in text
text = text.replace(old, "지금 목록은 E874부터; E868–E872는 2026-12-30 206 정리 때, E873은 E888 때 이동.", 1)
H.write_text(text)
A.write_text(A.read_text().rstrip("\n") + "\n\n## 5a E873 (2026-12-30 HANDOFF 5a에서 그대로 이동, E888 커밋 때)\n\n" + e873 + "\n")
print("ok")
