import json
json.load(open('gaia-rl/lab/queue/223-rs-queue-free-stage2-r3.json'))
H = 'gaia-rl/lab/HANDOFF.md'; A = 'gaia-rl/lab/HANDOFF-archive.md'
L = open(H).read().split('\n')
row = ("| 222 | **221 B팔 재생 — rs_queue_free 발동 때 큐 강제 수 vs 선택 — command**(E911 (ㄱ), `lab/scratch_221_replay.py` a9f7143) — 221 B 20좌석 R1–R3, **실패(종료 1) · 19/20좌석** | "
       "19좌석 agree = decisions, hits = 기록; **발타크(pair-001 s1) 재생 중 검색 롤아웃 ValueError(No eligible continuation, preparation.py:555), 실제 판은 정상, 원인 미조사 → 발동 32/36**. "
       "**그대로 15 · 광산으로 바뀜 5(파이락 · 아이타 · 제노스(c 판) · 스페이스 자이언트 2, range QIC 모두 1) · 비광산으로 바뀜 12(업그레이드 5 등)**. R1–R3 QIC 지출(`lab/scratch_222_qic.py`) A 69 → B 77(10판, 좌석 단위 참고) "
       "| 사전 분기: 비광산 12(발타크 4 전부 더해도 16) < 18 → 스위치 좁히지 않고 2단계. 코드 · 배포 변경 없음. **진행(E912 ⏩)**: 큐 223 2단계 충전 A/B(발타크 · 아이타 b · 파이락 a · 스페이스 자이언트 · 제노스 e, 새 6시드씩 × 좌석 교대 36판 R1–R3 ≈35분; 제노스는 e 한정, 코덱스 메모) |")
e = ("- E912(2027-01-01 16:30) **222-rs-queue-free-replay 실패(19/20좌석) → 부분 결과 기록** → 사이클 문서 `research/strategy/cycles/222-rs-queue-free-replay.md`. "
     "19좌석 재생 일치(agree = decisions, hits = 기록 hits); 발타크(pair-001/game-0-A23 s1)는 재생 검색 롤아웃에서 `ValueError: No eligible continuation`(`baseline-teacher-20260917/four_factions/preparation.py:555`, 봇 턴 재현, 실제 판은 정상 완주, 원인 미조사) → 발동 32/36. "
     "**분류: 그대로(선택 = 큐 next_index) 15 · 광산으로 바뀜 5(파이락 R1 · 아이타 R1 · 제노스 R1 쿼텟 c · 스페이스 자이언트 R1 · R2, range QIC 모두 1) · 비광산으로 바뀜 12(업그레이드 5 · 파워 행동 2 · 연구 · 우주선 · 돈 테라포밍 · 가이아 포밍 · 반란 타일 각 1).** 제노스 e 판 발동 1건은 업그레이드로 바뀜. "
     "R1–R3 QIC 지출(자기 수 QIC 순감소, 판당 한 줄, `lab/scratch_222_qic.py`) A 69 → B 77(발타크 4 → 9 · 팅커로이드 1 → 6, 좌석 하나씩이라 참고). "
     "읽기: 발동의 절반(15/32)은 큐를 버려도 같은 수; 사전 분기(비광산 ≥18/36이면 좁힘)는 발타크 4건을 다 비광산으로 쳐도 16 < 18 → 2단계. 코드 · 배포 변경 없음. "
     "**진행(2027-01-01, 코덱스 이상 없음, 메모: 제노스 판정은 e 한정 · 광산 변경 재현 기록)**: 큐 223-rs-queue-free-stage2-r3 — A = cmp4 cap15 스펙, B = + rs_queue_free, 쿼텟 a · b · e 새 6시드씩 × 좌석 교대 = 36판 R1–R3; 판정 종족별 충전 B−A ≥ +25 · B>A ≥4/6이면 채택 후보, ≤ −25 해로움, 사이는 읽을 수 없음; ≈35분. "
     "**사용자 답 대기(큐 안 넣음)**: (ㄱ) 발타크 재생 실패 explain(그 좌석 재생이 다시 필요할 때만, 봇 턴).")
i = next(i for i, l in enumerate(L) if l.startswith('| 221 |'))
L.insert(i + 1, row)
i203 = next(i for i, l in enumerate(L) if l.startswith('| 203 |'))
r203 = L.pop(i203)
i911 = next(i for i, l in enumerate(L) if l.startswith('- E911('))
L.insert(i911, e)
i889 = next(i for i, l in enumerate(L) if l.startswith('- E889('))
e889 = L.pop(i889)
s = '\n'.join(L)
old = 'E888은 E911 때 이동.'
assert old in s
s = s.replace(old, 'E888은 E911 때, E889는 E912 때 이동.', 1)
old = '**큐: 222(221 B팔 20좌석 재생 — 발동 36결정 큐 강제 수 vs 선택 · 광산 range QIC · 두 팔 R1–R3 QIC 지출, ≈15분)**'
assert old in s
s = s.replace(old, '**222 실패 · 19/20좌석(E912): 발동 32/36 = 그대로 15 · 광산 5 · 비광산 12 → 좁히지 않고 2단계, 발타크 재생 오류 미조사**, **큐: 223(rs_queue_free 2단계 충전 A/B, 발타크 · 아이타 · 파이락 · 스페이스 자이언트 · 제노스(e 한정), 36판 R1–R3, ≈35분)**', 1)
old = '사용자 답 대기: E911 (ㄴ)(ㄷ)'
assert old in s
s = s.replace(old, '사용자 답 대기: E912 (ㄱ) · E911 (ㄷ)', 1)
open(H, 'w').write(s)
arc = open(A).read().rstrip('\n')
arc += ("\n\n## 2장 결과표 203 (2027-01-01 HANDOFF 2장에서 그대로 이동, 222 정리 때)\n\n| 사이클 | 내용 | 결과 | 상태 |\n|---|---|---:|---|\n" + r203 +
        "\n\n## 5a E889 (2027-01-01 HANDOFF 5a에서 그대로 이동, E912 커밋 때)\n\n" + e889 + "\n")
open(A, 'w').write(arc)
print('ok')
