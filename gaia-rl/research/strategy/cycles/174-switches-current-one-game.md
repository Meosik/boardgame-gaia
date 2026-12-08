# Cycle 174 — teacher_current(pi_now · fill_short) 한 판 — 스위치 통합(E606)이 172 교사와 같은가, 6R

A = B = `tools/teacher-current-pinow-fillshort-cap60-p2.json` (새 공장 `teacher_current` = current_base `…_nevlastracks_qicore`
+ SWITCHES 표의 pi_now(E571) · fill_short(E581), cap60-p2 비교 4). 비교 대상은 172(옛 긴 이름 공장 `…_qicore_pinow_fillshort`).
Queued 2026-12-08 by E606(사용자 「진행해.」). Pre-registered verdict: 없음(command 한 판). 볼 것: ① 건강 ② 새 기록 칸
`switch_hits` — pi_now가 네블라 1R에 찍히는지, fill_short가 몇 번 찍히는지(172 재셈 비교 0) ③ 172와 첫 갈림 step(cap60 시간 제한
비교 때문에 끝까지 같을 필요는 없음, E602).
e362-20388 Bescods/Nevlas/BalTaks/Xenos(172와 같은 시드 · 예산 · 엔진 사본 만드는 법), 1판, `--single`, 6R, agentmaco,
commit bac3bf50, 12:04 → 12:37(33분). Result: lab/results/174-switches-current-one-game.md.

**Health: 깨끗.** 완주 1/1, 결정 347(172: 347), 오류 · 타임아웃 · 폴백 0, 연방 후보 누락 0. 결정 시간 최대 60.82초 · 중앙 0.26초
(172: 60.10 · 0.25). 비교 미탐색 결정 31 / 31(좌석 표의 A/B는 `--single`의 좌석 배정일 뿐 두 팔이 아님).

## Charges in rounds 1–3 (the verdict)

판정 없음(한 판, 두 교사가 같은 설계). 수가 172와 전부 같으므로 1–3R 충전도 172와 같다:
Bescods 167.7 · Nevlas 124.0 · BalTaks 210.5 · Xenos 138.2. 최종 VP 68 · 89 · 137 · 101(172와 같음, 결과 페이지).

## Activation (172 → 174)

`lab/scratch_174_switch.py`(두 판의 `decisions.jsonl.gz` 직접 대조):

- **347결정 모두 `chosen` · `digest` 같음** — 첫 갈림 없음. cap60 시간 제한 비교가 있어도 이 판에서는 끝까지 같았다.
- `switch_hits`: 347행 모두 기록됨(list). **pi_now 1번** = 네블라(좌석 1) R1 step 21 `Upgrade -6,0 → PlanetaryInstitute`(예상 자리).
  **fill_short 0번** = 172 재셈(fill-short 비교 0)과 같음.

## Reading (HANDOFF 1 order)

- 통합 확인: 새 공장 + 플래그 경로가 옛 공장과 같은 수를 낸다는 E606의 단위 테스트 결과를 실제 판 하나에서도 확인(347/347).
  ① 잡음: 해당 없음(같은 수) ② 발동: pi_now는 기대한 결정에서 기록됨, fill_short는 0 — E606 규칙대로 **fill_short 효과는 판단하지 않음**
  (172에서 본 대로 부족한데 그 파워 행동이 닫힌 차례가 병목, E605).
- `switch_hits`가 0이 아닌 것이 pi_now 한 번뿐이라, fill_short의 기록 연결이 실제로 찍히는지는 이 판으로 확인되지 않음(단위 테스트
  test_switches만 근거). fed_queue_wide는 아직 기록 미연결(E606).
- 건강 · 시간 172와 같은 수준.

코드 · 배포 변경 없음. lab 큐 비어 있음.

## Proposal (user decision, nothing queued)

- (ㄱ) 옛 긴 이름 공장 `…_qicore_pinow_fillshort`를 새 spec으로 대신 쓰기(새 실험은 teacher_current만) — 비용 없음, 기록만.
- (ㄴ) E605 (ㄱ) 163 · 170 · 171 · 172 판의 R1–3 「부족한데 그 파워 행동이 닫힌」 차례 원인별 셈(봇 턴 1) — fill_short가 작동할 자리가
  있는지 먼저 확인.
- (ㄷ) pinow · fill_short 기본 편입은 사용자 결정(근거는 한 판 관찰뿐, fill_short 작동 0).
Bot recommendation: (ㄱ) 기록 + (ㄴ).

## E608 — (ㄱ) 기록 · (ㄴ) 「부족한데 닫힌」 차례 원인 (사용자 「진행.」, 2026-12-08, 게임 없음)

(ㄱ) 새 실험은 `teacher_current` spec만 쓴다. 옛 긴 이름 공장은 옛 spec · 재생용으로만 남긴다.

(ㄴ) `lab/scratch_closed_why.py`(scratch_fill_short.py 바탕, `fill_short_goal`의 부족 조건 = 다음 수입 포함 광석 · 돈 비율 + BALANCE_SKIP),
판마다 그 판의 엔진 사본으로 재생(`lab/scratch_engine_run.py`). R1–3 내 차례(패스가 후보에 있는 결정) 중 부족한 차례를 셈.
170은 163과 수가 같아 결과도 같음 → 서로 다른 판 4개(163 · 171 두 판 · 172)만 합침.

좌석-라운드(좌석 · 라운드 · 부족한 자원 묶음, 그 라운드의 가장 좋은 상태) 47개:

| 상태 | 163 | 171(2판) | 172 | 합 |
|---|---:|---:|---:|---:|
| 그 행동을 둠 | 4 | 2 | 2 | 8 |
| 열렸는데 안 둠 | 1 | 6 | 0 | 7 |
| 소각해야만 가능(토큰 2개 남김) | 1 | 2 | 1 | 4 |
| 남이 먼저 가져감 | 5 | 10 | 5 | **20** |
| 파워 부족(소각으로도 안 됨) | 0 | 6 | 2 | 8 |

**부족이 처음 보인 차례**의 상태(같은 47개): 파워 부족 26(163 3 · 171 18 · 172 5), 남이 먼저 10, 소각해야만 4, 열림(안 둠) 4, 둠 3.
남이 먼저 가져간 차례(결정 단위)의 가져간 좌석: 163 네블라 15 · 발타크 5 · 제노스 1, 171 제노스 17 · 발타크 6 · 매드 안드로이드 2,
172 제노스 7 · 발타크 5 · 네블라 4.

읽기: 닫힌 32 좌석-라운드 중 20이 「남이 먼저」지만, 부족이 처음 생긴 순간에는 26/47이 파워 부족 — 대개 그 차례엔 파워가 없어서 못 쓰고,
파워가 차기 전에 다른 좌석이 가져가는 순서로 보임(차례별 경과는 안 셈). 그래서 「일찍 가져가기」만으로는 부족하고 파워 순환(3구역 4개를
그 라운드 초반에 갖추기)이 함께 걸림. fill_short가 쓸 수 있는 자리(열렸는데 안 둠)는 7/47, 그중 6이 171(fill_short 없는 교사).
한계: 부족 조건은 비율 근사, 판 4개 · 라인업 2개, 「파워 부족」은 3구역만 보고 프리 액션 전력 → 자원 변환은 안 셈, 172 문서의 「열림 4 · 둠 4」와
셈 방식이 달라(그 문서는 상태 요약 기준) 172 칸이 2 · 0으로 나옴.
