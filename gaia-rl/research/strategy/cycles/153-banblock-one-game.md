# Cycle 153 — 금지 규칙 막기(E432) 한 판 관찰 — building_limits · academy_kind가 금지 후보를 BLOCKED, 파이락 아카데미 금지 R1–3, 6R

A = B = `tools/teacher-a-search4-h1-guide-r1-charge3-lf-more-vm-lf-ts-ships-menu1-all-tier-prune-fedplan-balance-formedmine-fednav-cutbad-fedspread-gather3-fedprog2-fedfirst-fedtokens-cap60-p2.json`
(152와 같은 공장 `…_fedfirst_fedtokens`, 4좌석 같은 교사). 152와 다른 것은 코드뿐(a743928, E432): 금지형 규칙 `building_limits` · `academy_kind`가
점수 순서만 바꾸지 않고 금지 후보를 전부 BLOCKED로(탐색 root-N · 계획 첫 수도 못 고름, 살아 있는 후보가 그것뿐이면 그대로), 파이락 아카데미 금지 6R → R1–3
(자료 합의 `conflicts/weak-factions.md:20`). 출처: E430 · E431(152에서 탐색이 금지를 우회). 큐: 사용자 12-02 「돌려.」(이론 단계 한 판 예외).
Pre-registered verdict: 없음(관찰). 볼 것: ① 완주 ② 파이락 R1–3 아카데미 0, 의회 라운드 · 능력(연구소→교역소) 사용 수, 교역소 R1–R4 ③ 다른 금지(발타크 의회 ≤R5 · 이타르 QIC 아카데미)
④ 152 대비 연방 · 최종 건물 전력 · VP · 1–3R 충전(참고).
e362-20388@factions=Firaks,Itars,BalTaks,Xenos, 1판, 비교 4, cap60-p2, 6R, agentmaco, 커밋 e3d8abf, 02:53 → 03:50(57분). Result: lab/results/153-banblock-one-game.md.

**Health: 깨끗.** 완주 1/1, 결정 318(152 312), 오류 · 타임아웃 · 폴백 0, `No eligible continuation` 없음, 결정 최대 60.0초 · 중앙 6.0초(152 6.8).
막힌 후보가 있던 결정 218/318, 막힌 후보 합 5392(결정 로그 `prune_blocked`; 까닭별 분해는 로그에 없음).

## Charges in rounds 1–3 (the verdict)

관찰 판이라 A/B 쌍 없음 — 판정 표 없음. 1–3R 충전(참고, `lab/scratch_151d_charges.py` lab 빌드): Firaks 153.5 · Itars 158.4 · BalTaks 151.2 · Xenos 81.6
(152: 160.1 · 199.4 · 149.4 · 105.7). 최종 VP(참고): **Firaks 120** · Itars 83 · BalTaks 86 · Xenos 87 = 376(152: 93 · 122 · 96 · 79 = 390).
한 판이라 차이는 잡음 범위(같은 코드 드리프트 ±30/종족), 효과로 읽지 않음.

## Activation (`lab/scratch_146_buildings.py` 라운드별 건물, `lab/scratch_151d_fedleft.py` 결성, 결정 로그 `chosen` 집계)

| 좌석 | 아카데미 | 의회 | 교역소 R1–R4 끝 | 연방(라운드) 153 | 152 | 최종 건물 전력 153 / 152 |
|---|---|---|---|---|---|---:|
| Firaks | **0**(152: R3 과학 · R6 QIC) | **R3**(152 없음) | 0 · 1 · 1 · 0(152 R2–R5 0) | 2(R3 · R6) | 1(R4) | 18 / 13 |
| Itars | R2 **과학** | 없음 | 0 · 0 · 0 · 0 | 1(R3) | 2(R3 · R6) | 16 / 18 |
| BalTaks | R1 QIC · R4 과학 | **없음**(R6도) | 0 · 1 · 0 · 0 | 1(R2) | 1(R3) | 14 / 14 |
| Xenos | 없음 | R5 | 1 · 2 · 2 · 1 | 2(R3 · R5) | 2(R4 · R5) | 20 / 21 |

- 파이락 능력(연구소→교역소 `FiraksDowngradeResearchLab`) **4번**(R3 · R4 · R5 · R6, 모두 같은 자리 -10,1을 다시 연구소로 올리는 순환; 152 0번).
- 금지한 건물은 고른 수에 하나도 없음: 파이락 아카데미 0(R4+ 허용 구간에도 안 지음), 발타크 의회 0, 이타르 아카데미는 과학.
- 연방 합 6(152 6), 좌석 ≥3 0/4. 첫 연방 Firaks R4→R3 · BalTaks R3→R2 · Xenos R4→R3 앞당김, Itars 같음.
- 발타크 광산 수는 시작 2개에서 R5 끝까지 그대로지만, **신축 0이 아님**(E434 정정): R1 row55 -8,1(가이아, 부스터 즉시 포밍) · R2 row72 -5,-2 두 개를 짓고 바로 교역소 · 연구소 · 아카데미로 올림. R3–R5 신축 0.

## Reading (HANDOFF 1 order)

- 파이락: ② 활성 — 결과(고른 수)로는 금지가 지켜졌고, 152에서 막혀 있던 의회 경로(교역소 → 의회 R3 → 능력 4번)가 열림. 다만 결정 로그에 막힌 까닭이 없어
  「아카데미 후보가 떴고 _block_out이 막았다」는 결정 단위로는 미확인(E432 봇 턴 `lab/scratch_firaks_block_check.py`로 152 row112 68개 막힘은 확인됨).
  VP 93 → 120은 ① 잡음 범위(한 판) — 효과 주장 안 함.
- 발타크: 의회 금지(≤R5)는 지켜졌으나 R6에도 안 지음. R3–R5 광산 신축 0의 원인(E434, `lab/scratch_153_baltaks_mines.py` lab 빌드 재생, 게임 없음):
  메뉴 계획 `colony@2,-4`가 R1부터 R5까지 거의 매 결정 메뉴에 남는데, **2,-4 광산은 R1–R5 43결정 어디에서도 합법 후보가 아님**.
  R5는 광석 5 · 돈 30 · QIC 3–4, 합법 광산 후보 20–21개(가지치기 5–6) 있었으나 비교 4개 점수가 모두 90.75 동점 → `menu-tie colony@2,-4`가
  뽑혀 자유 행동 · QIC 액션 · 반란 행동을 함. R3–R4는 광산 후보 0–5개, 광석 1이 대부분. **원인 후보일 뿐(토론 1/1 수용)**: R5 발타크 10결정 중 menu-tie 7,
  나머지 row189 current-choice · row196 track-plan · **row213 패스는 root-28(탐색이 고름, 동점 아님)**. 동점 처리가 바꾸기 전 행동(`menu_tie.replaced_index`,
  `tools/teacher_patches.py:4955`)은 결정 로그에 저장되지 않아(행 키에 없음) 원래 수가 광산이었는지 확인 불가 → 동점 제외로 풀리는지 미확인. 금지 규칙과는 무관.
  151d · 152에서도 발타크 밖 건물이 병목(E415 · E416).
- 이타르 · 제노스: 금지 영향 없음(이타르 QIC 아카데미 후보가 떴는지는 미확인). Xenos 1–3R 충전 81.6은 네 좌석 중 최저(152 105.7) — 한 판.
- 연방 목표(좌석 ≥3, E406)는 여전히 0/4; 병목은 152와 같이 밖 건물(최종 전력 14–20 < 21).
- 건강 · 시간 깨끗, 중앙 결정 시간 6.8 → 6.0초.

코드 · 배포 변경 없음. 큐 비어 있음, 이론 단계 유지.

## 검수

결과 페이지에 `## 검수` 절 없음(두 번째 모델 검수가 붙지 않음).

## Proposal (user decision, nothing queued)

- (ㄱ) 발타크 무광산 진단(봇 턴, 게임 없음): R1–R5 발타크 결정마다 광산 후보가 있었는지 · 비교에 들었는지 · 진 까닭(자원 · 가지치기 · 순서 규칙). 봇 턴은 결정 로그 + 1회 재생(이번 턴 6R 재생 각 2분 미만)까지만; 후보 재점수(explain류)처럼 5분 넘을 실행은 `kind: command` 큐(HANDOFF 6장, 토론 1/1).
- (ㄴ) 금지 까닭을 결정 로그에 기록(`prune_blocked`를 까닭별로, Sonnet 작은 수정) — 다음 판부터 결정 단위 발동 확인.
- (ㄷ) 153 리플레이 게시(파이락 의회 경로 · 발타크), lab 짧은 작업 — 이론 단계라 사용자 확인.
Bot recommendation: (ㄱ) → (ㄴ).

(ㄱ) 완료(E434, 위 Reading). 후속 안: (ㅁ) 결정 로그에 `menu_tie`(바뀌기 전 index · 이름)를 남기기(Sonnet 작은 수정, 테스트) → 다음 판부터 교체 전 수가 광산인지 셈;
이 판의 교체 전 수는 R5 탐색 재실행이 필요(5분 넘음 → command 큐, 이론 단계라 사용자 확인). (ㄹ) 동점 제외(N차례)는 (ㅁ) 확인 뒤로 미룸(토론 1/1).
