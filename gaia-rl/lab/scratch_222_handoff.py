import json
json.load(open('gaia-rl/lab/queue/222-rs-queue-free-replay.json'))
H = 'gaia-rl/lab/HANDOFF.md'
s = open(H).read()
old = '그대로 판정은 재생 필요**, lab 큐 비어 있음'
assert old in s
s = s.replace(old, '그대로 판정은 재생 필요**, **큐: 222(221 B팔 20좌석 재생 — 발동 36결정 큐 강제 수 vs 선택 · 광산 range QIC · 두 팔 R1–R3 QIC 지출, ≈15분)**', 1)
mark = '토론 1/1 정정: 발동 종족 14 → 10(종족별 합 36), (ㄱ)에 두 팔 R1–R3 QIC 지출 추가.'
assert mark in s
s = s.replace(mark, mark + ' **진행(2027-01-01, 토론 1/1 뒤 코덱스 이상 없음)**: (ㄱ) 스크립트 `lab/scratch_221_replay.py`(round_queue.next_index · _rs_queue_free 가로채 루트 발동만 셈, 봇 턴 시험 파이락 한 좌석 agree 37/37 · hits 2 = 기록 2) + 큐 222-rs-queue-free-replay(B팔 20좌석, ≈15분; 비광산으로 바뀜 ≥18/36이면 (ㄷ) 좁힘, 아니면 (ㄴ)).', 1)
s = s.replace('사용자 답 대기: E911 (ㄱ)(ㄴ)(ㄷ)', '사용자 답 대기: E911 (ㄴ)(ㄷ)', 1)
open(H, 'w').write(s)
print('ok')
