# Cycle 151d — 4좌석 같은 교사 `…_gather3_fedprog2` — fed_progress3(가중치 2) + 결성 손해 보정 한 판 관찰, 6R

A = B = `tools/teacher-a-search4-h1-guide-r1-charge3-lf-more-vm-lf-ts-ships-menu1-all-tier-prune-fedplan-balance-formedmine-fednav-cutbad-fedspread-gather3-fedprog2-cap60-p2.json`
(150b 교사 + fed_progress3: 직접 인접 덩어리마다 문턱 7(Xenos PI 6)까지 합산 · 남은 연방 수 상한 · 4파워 타일 +1, 가중치 2(0560c68);
결성 손해 보정 8f8676d + 409db81: 연방마다 평가 진척 − 문턱 초과분 유지). Queued 2026-12-01, 사용자 「그렇게 해」(이론 단계 한 판 예외, E410/E411).
151c 단위 테스트 202/202 통과 → 유효.
Pre-registered verdict: 없음(관찰). 볼 것: ① 완주 ② 좌석별 연방 수(목표 ≥3, E406; 150b 1 · 2 · 1 · 2) · 결성 라운드
③ R1–3 광산 수 · R4 시작 건물 전력(150b 8 · 9 · 9 · 8) ④ 4파워 타일 선택 ⑤ 최종 VP · 1–3R 충전(참고).
e362-20388 Firaks/Itars/BalTaks/Xenos(150b와 같은 시드), 1판(`--single`), 비교 4, cap60-p2, 6R, agentmaco, commit 70b6f95,
2026-12-01 12:54 → 13:47(53분). Result: lab/results/151d-fedform-one-game.md.

**Health: 깨끗.** 완주 1/1, 종료 코드 0, 오류 · 타임아웃 · 폴백 0, 결정 311(150b 312), 최대 60.1초 · 중앙 3.3초(150b 60.2 · 5.5; 결정 로그 `seconds`).
비교 미탐색 결정 207/311(교사 공통, 150b와 같은 구조).

## Charges in rounds 1–3 (the verdict)

관찰 판이라 A/B 쌍 없음 — 판정 표 없음. 1–3R 충전(참고, `lab/scratch_151d_charges.py` = lab 빌드로 `charge_rounds.game_charges`;
작업 트리 빌드 `charge_rounds.py`는 E367대로 갈라짐): Firaks 121.7 · Itars 130.3 · BalTaks 117.3 · Xenos 117.1. 150b는 미집계라 비교 없음.
최종 VP(참고): Firaks 51 · Itars 68 · BalTaks 99 · Xenos 122(150b: 64 · 99 · 110 · 65; 합 340 대 338).

## Activation (`fed_split.py`, `lab/scratch_146_buildings.py`, `lab/scratch_151d_charges.py`; 151d vs 150b 같은 시드)

| 좌석 | 연방(라운드) 151d | 150b | 결성 때 전력 · 초과 | 최종 건물 전력 합 · 안 · 밖 |
|---|---|---|---|---|
| Firaks | 1 (R5) | 1 (R4) | 7 · +0 | 15 · 9 · 6 |
| Itars | 1 (R4) | 2 (R4 · R6) | 7 · +0 | 15 · 8 · 7(무리 3개, OUT7) |
| BalTaks | 2 (R4 · R6) | 1 (R2) | 7 · +0 / 7 · +0 | 20 · 17 · 3 |
| Xenos | **3 (R5 · R5 · R6)** | 2 (R5 · R6) | 7 · +0 ×3 | 23 · 22 · 1 |
| 합 | **7**, 좌석 ≥3 **1/4** | 6, 0/4 | 초과 평균 0.00 | |

- 7개 연방 모두 전력 정확히 7(초과 0) — 결성 손해 보정 **의도와 일치하는 결과 관찰**(토론 1/1 정정: 보정이 이 판의 후보 점수 · 선택을 바꿨다는 근거는 아님; 보정 단위는 151c 테스트, 판 안 발동은 결성 직전 상태 보정 전후 평가값 재생 비교로 따로 확인).
- Xenos가 이 계열에서 처음 3연방(전력 23 ≥ 21). Firaks · Itars는 전력 합 15 < 21이라 건물 수부터 모자람(150b 사용자 지적과 같은 1차 원인).
- BalTaks 첫 연방 R2 → R4로 늦어짐(결성 지연, known-bad 37 관찰 대상) — 원인은 이 판으로 못 가름.

R4 시작 건물(`scratch_146_buildings.py`, R3 끝 상태):

| 좌석 | 151d | 전력 | 150b 전력 |
|---|---|---:|---:|
| Firaks | 광산 6 · 아카데미 1 | 9 | 8 |
| Itars | 광산 4 · 아카데미 1 | 7 | 9 |
| BalTaks | 광산 4 · 연구소 1 · 아카데미 1 | 9 | 9 |
| Xenos | 광산 7 · 아카데미 1 | 10 | 8 |
| 합 | 광산 21(150b 18) | **35** | 34 |

R4 시작 전력 ≥11 좌석 0/4(150b 0/4). 4파워 타일(엔진 6번): BalTaks만 R6에 가져감, R1–3 0건 → 가중치 2로 타일 과다 선택은 안 보임.

## Reading (HANDOFF 1 order)

- 연방 수 7 대 6 · ≥3 좌석 1/4 대 0/4: ① 한 판이라 잡음 범위(좌석별로 오르내림: Itars −1, BalTaks · Xenos +1). 방향은 목표 쪽이나 판정 아님.
- ② 발동: 미확인 — 초과 0 결성 7/7 · Xenos 3연방은 의도와 일치하는 결과일 뿐(토론 1/1), 결정 단위 발동 증거 없음. ③ 범위: 연방 수를 막는 건 여전히 건물 수 —
  Firaks · Itars 최종 전력 15. R4 시작 전력 합 35(150b 34)로 R1–3 성장은 거의 그대로; Xenos는 광산 7로 늘고 Itars는 9→7로 줄음.
- ④ 상호작용: BalTaks 첫 연방 R2→R4 지연, Itars 연방 밖 7(무리 3개)이 안 이어짐 — 이번 판으로 원인 미판정.
- 검수: 결과 페이지에 `## 검수` 절 없음(관찰 command 잡이라 검수 없음).

코드 · 배포 변경 없음. 큐 비어 있음, 이론 단계 유지.

## Proposal (user decision, nothing queued)

- (ㄱ) 광산 비교 보장 구현(7daf528 설계: 보장 후보별 선정 · 시작 · 완료 · 시간 초과 누락 기록 + 시간 초과 단위 테스트) — 봇 턴 구현 + 단위 테스트 큐(≈1분). R1–3 건물 수가 1차 병목이므로 다음 레버.
- (ㄴ) BalTaks 결성 지연(R2→R4) · Itars 밖 7 미연결 결정 재생 진단(봇 턴, 게임 없음).
- (ㄷ) 같은 시드 1판 더(≈1시간) — 한 판 잡음 확인용, 이론 단계라 사용자 확인.
Bot recommendation: (ㄱ), 그 다음 (ㄱ)+fedprog2 합친 같은 시드 1판(사용자 확인).
