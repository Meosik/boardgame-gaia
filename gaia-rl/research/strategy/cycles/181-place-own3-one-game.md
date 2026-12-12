# Cycle 181 — teacher_current + place_rules + own3, 한 판 확인 — 시작 건물을 규칙표대로(롤아웃 없음), 4R 시작 종료

A = B = `tools/teacher-current-place-own3-cmp8-cap60-p2.json`(네 좌석 같은 교사, `--single`): teacher_current + `place_rules`
(시작 건물을 규칙표 `research/strategy/placement-rules-20261212.md` 키 1위로, 롤아웃 없음; 부스터는 이미 base `booster_tier`) + `own3`
(1–3R 비교를 내 차례 3번에서 멈춤). Queued 2026-12-12 by E635(사용자 「규칙표 만들고 그거 대로만 배치해 부스터까지. 그 후 own3 적용해」).
Pre-registered (판정 없음, 확인 한 판): ① 완주, 오류 · 타임아웃 · 폴백 0 ② 배치 결정 전부 switch_hits place_rules, 배치 결정 < 1초
③ 1–3R 결정 시간 p90 ≤ 20초 ④ 배치 자리와 키가 `lab/scratch_635_place.py` 재계산과 같음.
쿼텟 a(Lantids · Firaks · Nevlas · Ivits, 좌석 0–3), quartet-a-77579, 1판, 비교 8 · 60초 상한 · 2프로세스, 4R 시작 종료,
agentmaco, commit 019b0d04, 17:08 → 17:13(6분). Result: lab/results/181-place-own3-one-game.md.

**Health: clean.** 완주 1/1, 오류 · 타임아웃 · 폴백 0, 결정 142(R0 11 + R1–3 131). 1–3R 결정 시간 중앙 0.24 · **p90 8.7초** · 최대 27.4,
60초 이상 0/131, 20초 초과 2(180: p90 17.4 · 최대 29.0 · 20초 초과 10/142). 비교 미탐색 결정(unsearched > 0) 39/131(180 44/142)
(`lab/scratch_181_times.py`).

## Charges in rounds 1–3 (the verdict)

판정 없음(한 판 · 같은 교사 네 좌석). 충전은 180처럼 작업 트리 엔진 재생 불일치 문제로 세지 않음.
4R 시작 VP(참고, 판정 아님): Lantids 7 · Firaks 2 · Nevlas 2 · Ivits 15(180: 7 · 8 · 0 · 1) — 배치가 달라 판이 다름, 비교 안 함.

## Activation

| 항목 | 사전 등록 | 관측 | 도구 |
|---|---|---|---|
| 배치 결정 switch_hits place_rules | 전부 | **7/7**(4종족, 이바이츠 1개) | `scratch_181_times.py` |
| 배치 결정 시간 | < 1초 | **최대 0.03초**(180 중앙 5.6 · 최대 11.7, 179 53.5) | 같음 |
| 배치 자리 = 재계산 | 같음 | **7/7 같은 좌표 · 같은 순서**: Lantids -11,6 → -3,-1 · Firaks 2,0 → -7,1 · Nevlas -8,2 → 4,-4 · Ivits -1,-3 | `scratch_181_place.py` 대 `scratch_635_place.py` |
| 부스터 | 롤아웃 없음 | 4/4 0.00초, switch_hits 없음(base booster_tier) — Ivits 8 · Nevlas 9 · Firaks 13 · Lantids 3 | 같음 |
| own3 | — | switch_hits 3(R1, 본 프로세스만 = 하한; 180 5) | `scratch_181_times.py` |

180과 배치 비교(`scratch_181_place.py lab-180-own3-fixed-one-game`): 7자리 중 4자리 같음 — Firaks 둘(2,0 · -7,1, 순서만 바뀜),
Lantids -3,-1, Nevlas -8,2. 바뀐 것: Lantids -4,4 → -11,6, Nevlas 0,1 → 4,-4, Ivits -6,1 → -1,-3. 부스터는 Ivits 9 ↔ Nevlas 8이 서로 바뀜
(앞 배치가 달라져 고르는 순서의 상태가 바뀐 결과, 부스터 규칙 자체는 그대로).

## Reading (HANDOFF 1 order)

- 사전 등록 ①–④ 모두 충족. 배치는 규칙표 키대로만 두어지고(② 활성 7/7), 시간은 사실상 0 — 180에서 R0 배치에 걸리던 롤아웃(중앙 5.6초)이 사라짐.
- 1–3R p90 8.7초(180 17.4초)는 판 자체가 달라진 결과라(배치 3자리 · 부스터 2개가 다름) own3 효과나 place_rules 효과로 읽지 않음 — ① 한 판 · 한 시드.
- 배치 품질(그 자리가 좋은지)은 이 판으로 판단 불가 — 충전 미집계, 한 판, ⑤ 효과는 1–3R 수입 · 연방으로 나타남.
- 4R 시작 VP 이바이츠 15 · 파이락 2는 참고(최종 VP 아님, 한 판).
- 결과 쪽 검수 절 없음(command 종류).

코드 · 배포 변경 없음. lab 큐 비어 있음.

## Proposal (user decision, nothing queued)

- (ㄱ) 리플레이로 배치 확인(사용자 눈으로 4종족 시작 자리 · 부스터) — 봇 턴(리플레이 게시), 사용자가 자리 이상을 말하면 규칙표 수정.
- (ㄴ) place_rules + own3 대 teacher_current A/B(1–3R 충전) — 시드 수 · 충전 비열등 기준 · 시간 기준은 사용자(E629 · E633 (ㄱ)과 같은 미결 수치).
- (ㄷ) 쿼텟 d · e(확장 종족, E101) 시드로 배치 기록만 재계산 — 봇 턴(`scratch_635_place.py <seeds>`, 1분), 인터스페이스 선호가 코드에 없는 한계(E635) 확인.
Bot recommendation: (ㄱ) + (ㄷ) 먼저(봇 턴), (ㄴ)은 수치 받은 뒤.
