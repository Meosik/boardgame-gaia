# Cycle 220c — 막힌 33결정 range_site 끔 재선택(큐 유지 / 큐 지움) — command, 재생만, R1–R3

A/B 아님. `lab/scratch_220_block_trace.py`(5b23647) 셋째 인자 `lines`로 220b와 같은 8좌석(206 s2 · s3, 207 s2, 208 s1,
209 s0 · s3, 210 s0 · s1) R1–R3 기록을 재생하고, 220의 33결정(큐 만든 때 필터 통과 광산 0 · 비교 계획에도 광산 없음)마다
range_site(사용자 12-21, E858: QIC 거리 점프는 연방 계획 자리만)를 끄고 두 번 더 재선택: ⓐ keep = 좌석 round_queue 유지
(완화 A/B와 같은 조건) ⓑ clear = 큐 지움. Queued 2027-01-01 by E908 (ㄱ) ⏩(코덱스 이상 없음).
Pre-registered verdict: range_site가 유일 기록 사유였던 29결정 기준, keep에서 15결정 이상 광산이 열리고 교사가 광산을 고르면
→ range_site 완화 A/B 후보. 미달은 후보 탈락일 뿐 원인 부정 아님; clear에서 열리고 keep에서 안 열리면 「큐와 range_site가 함께 막음」.
새 판 없음, agentmaco, commit a07f20e8, 14:43 → 14:53 (10분). Result: lab/results/220c-mine-block-range-site-off.md.

**Health: 깨끗.** 종료 0, 8좌석 모두 agree = decisions, stale check 줄이 220b와 같음, rs_left 0(range_site가 남은 결정 없음 = 끄기 발동).
결과 페이지는 꼬리 6좌석만 담아 206 s2 · s3은 상세 줄 `lab/scratch_220c_out/lab-206-*-s{2,3}.txt`(gaia-lab)에서 셈(3결정).

## 결과 (판정 = 사전 기준, 충전 아님)

| 좌석 | 결정 | keep 열림 | keep 광산 고름 | clear 열림 | clear 광산 고름 |
|---|---:|---:|---:|---:|---:|
| 206 s2 · s3 (상세 줄) | 3 | 0 | 0 | 3 | 1 |
| 207 s2 | 5 | 0 | 0 | 5 | 2 |
| 208 s1 제노스 | 9 | 0 | 0 | 6 | 2 |
| 209 s0 팅커로이드 | 3 | 0 | 0 | 2 | 0 |
| 209 s3 타클론 | 5 | 0 | 0 | 3 | 3 |
| 210 s0 테란 | 5 | 0 | 0 | 4 | 1 |
| 210 s1 다카니안 | 3 | 0 | 0 | 1 | 0 |
| **합** | **33** | **0** | **0** | **24** | **9** |

- keep: 33/33 결정에서 range_site를 끈 뒤 다음 사유가 round_queue(좌석 줄 'keep next round_queue' 합 30 + 206 상세 3).
- clear: 열림 24/33, 광산 고름 9/33(같은 상태가 연속 결정으로 반복된 것 포함: 좌표 -5,-3 ×2 · -1,-3 ×2 · -5,-2 ×3 → 서로 다른 상태 5).
  안 열린 9결정 · 열린 결정 안의 남은 금지: B01-S47 · 가지치기 표 · owner 12-16 · owner 12-14 · terrans R9-5.
- 고른 광산의 필요 QIC는 상세 줄 `qic` 칸이 비어 있어 기록 안 됨(스크립트가 열린 좌표에 QIC를 적지 않음).

## Activation

rs_left 0 전 좌석(range_site 실제로 꺼짐). 220b(큐만 지움, range_site 켬) 열림 2/33과 나란히: **큐만 풀면 2 · range_site만 풀면 0 · 둘 다 풀면 24**.

## Reading (HANDOFF 1 order)

- 사전 기준: keep 0/29 < 15 → **range_site 단독 완화 A/B 후보 탈락**. ② 발동은 확인(rs_left 0), ③ 범위 문제 아님 — range_site 밑에
  낡은 round_queue가 그대로 있어 range_site만 풀어선 아무 결정도 안 바뀜.
- 사전 등록 읽기대로 clear에서만 열림 → **round_queue와 range_site가 함께 막음**(둘 중 하나만 풀면 거의 안 열림, 둘 다 풀면 24/33).
  220b 「막힘은 낡은 큐가 아니라 금지」는 반쪽: 큐를 지워도 range_site가 막고, range_site를 꺼도 큐가 막음.
- 둘 다 풀어도 교사가 광산을 고른 건 9/33(상태 5개) — 열린 15결정은 다른 수를 더 높게 봄. A/B에서 바뀔 결정이 적을 수 있음
  (읽기 선 25충전, 088) → A/B는 좌석을 이 33결정이 나온 8좌석 시드로 좁혀야 읽힘.
- range_site가 틀렸다는 근거는 아직 없음(QIC 비용 미기록, 그 광산이 이후 충전·연방에 준 효과 미측정).
- 검수 절 없음(결과 페이지에 `## 검수` 없음).

코드 · 배포 변경 없음. lab 큐 비어 있음.

## Proposal (user decision, nothing queued)

- (ㄱ) 묶음 스위치 A/B: 「round_queue에 필터 통과 광산이 0이고 연방 계획 자리 광산도 하나도 안 열릴 때 → 큐 버리고 QIC 점프 허용」
  (기본 꺼짐, R1–R3), 220의 8좌석 시드 A/B, 판정 = 그 좌석 종족 R1–R3 충전(읽기 선 25) + 발동 결정 수 · 광산 수 · 쓴 QIC. 봇 턴 코드 + lab ≈35분.
- (ㄴ) 먼저 고른 9결정의 필요 QIC · 그 뒤 QIC 사용처를 상세 줄로 셈(스크립트 qic 칸 고침, 봇 턴) — (ㄱ)의 비용 읽기용.
- (ㄷ) round_queue 단독 재계획 스위치는 계속 보류(220b 2/33).
Bot recommendation: (ㄴ)을 (ㄱ) 코드 턴에 같이 넣고 (ㄱ) A/B.
