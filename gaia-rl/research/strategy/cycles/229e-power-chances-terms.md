# Cycle 229e — 비교돼 진 아홉 결정의 계획 가치 항 · 예산/지평 민감도 — command, 재생만

A/B 아님. scratch_229 explain(5237262: 비교 계획마다 가치 항 vp · research · materials · buildings · ships · rest(수입 · 순위 · 확장 · 가이아 · 타일) ·
건물 종류 · 자원 · 자기 수열; env GAIA229_COMPARISONS · GAIA229_HORIZON)을 229d에서 순증 계획이 비교돼 진 아홉 결정에 돌림:
다카니안 210 s1 R3 s141 · R4 s155 · R5 s204, 네블라 206 s2 R2 s55 · R3 s78 · R5 s179, 타클론 209 s3 R3 s94, 팅커로이드 209 s0 R2 s59,
아이타 207 s2 R6 s184. 조건 셋, 하나씩만 바꿈: base = 실제 판 설정 (비교 4, 지평 1), cmp8 = (8, 1), hor2 = (4, 2).
Queued 2027-01-03 by E939 (E938 (ㄱ)+(ㄴ) ⏩, 사용자 「해」, 토론 1/1 · 2/2).
Pre-registered verdict (탐색용): (가) base 아홉 결정마다 고른 계획 − 순증 계획 항별 차의 최대 항, 한 항 5/9 이상 → 그 항 안을 나눔.
(나) 조건별 rechosen이 base와 다른 수 · 그중 순증으로 바뀐 수; cmp8은 실제 완료 비교가 4보다 늘어난 결정만 판정. 순증으로 바뀜 3 이상 →
「예산 민감」/ hor2 3/9 이상 → 「지평 1이 건물 수입을 못 봄」; 둘 다 2 이하 · 미판정 0일 때만 「평가 자체가 순증 건물을 낮게 봄」, 아니면 보류.
agentmaco, commit fd4161c3, 2027-01-03 00:02 → 00:21 (19분). Result: lab/results/229e-power-chances-terms.md,
전체 출력 `runs/lab-229e-power-chances-terms.txt`(1774줄), 집계 `lab/scratch_229e_terms.py`(이 턴).

**Health: 종료 0, 15실행 · 27블록 완주, settings 줄 = 조건(3/3). base 재현: s204 90.0 vs 87.0 · s94 171.0 vs 152.8 · s59 215.3 vs 182.3 = 229d · E939와 같음.**
terms error 1건(네블라 s179의 qic-ore 계획, complete False · value None, 세 조건 모두 `KeyError('end_player')`) — 완료 안 된 계획이라
선택에 안 들어가고 순증 계획(target-mine@5,0)은 항이 나옴; 사전 조건 「terms error 0」은 이 한 계획에서 어김.
**hor2는 발동 안 됨**: 아홉 결정 모두 계획 end_round가 base와 같음(R2 s59 3 · R3 s141 4 …; 지평 2면 R+2여야 함). R5 s204만 값이 바뀜(100.3 vs 90.0, end_round 6 같음).

## 가치 항 (가) — base, 고른 계획 − 순증 계획 (첫 수 gain 1 계획)

| 결정 | 순증 계획 | 고른 계획 | 값 차 | 최대 항 | 다른 항 |
|---|---|---|---:|---|---|
| 다카니안 R3 s141 | target-mine@0,-4 | root-18 Pass | +3.8 | **materials +8.4** | vp −4 · buildings −4 · rest +3.3 |
| 다카니안 R4 s155 | fed-seed@-1,-2 | root-93 | +11.5 | **rest +8.0** | vp +6 · buildings −2 |
| 다카니안 R5 s204 | three-federations | current-choice | +3.0 | **rest +3.0** | 나머지 0 |
| 네블라 R2 s55 | root-23 Upgrade | menu-tie colony | +1.2 | **materials +8.0** | research −4 · rest −3.8 · vp +1 |
| 네블라 R3 s78 | current-choice Upgrade | menu-tie knowledge | +7.1 | **rest +5.6** | materials +1.6 |
| 네블라 R5 s179 | target-mine@5,0 | menu-tie colony | +2.8 | **materials +12.1** | vp −5 · rest −4.3 · buildings −2 · ships +2 |
| 타클론 R3 s94 | PlanetaryInstitute@-4,-1 | current-choice | +18.2 | **rest +28.3** | materials −14.2 · research +4 |
| 팅커로이드 R2 s59 | target-mine@-5,-3 | Science@-7,1 | +33.0 | **rest +22.4** | materials +5.6 · research +4 · ships +4 · buildings −4 |
| 아이타 R6 s184 | fed-seed@7,-1 | root-57 | +3.0 | **rest +3.0** | 나머지 0 |

최대 항: **rest 6/9**(s155 · s204 · s78 · s94 · s59 · s184), materials 3/9(s141 · s55 · s179). → 사전 분기 「한 항 5/9 이상」 충족 = **rest를 나눔**.
단 rest 차가 큰 것은 셋뿐(s94 28.3 · s59 22.4 · s155 8.0); s204 · s184 3.0 · s78 5.6은 작다. materials 셋은 순증 수가 쓴 광석 · 돈 값
(8.0–12.1)이 buildings 항(광산 하나 +4, R5 +2)보다 커서 짐. 표 출처: `scratch_229e_terms.py` + 출력 plan/terms 줄(menu-tie 블록은 직접 읽음).

## 민감도 (나)

| 조건 | 실제 비교가 늘어난 결정 | rechosen이 base와 다름 | 순증으로 바뀜 | 미판정 |
|---|---:|---|---:|---|
| cmp8 | 8/9(s141 · s204 · s55 · s179 · s184 8, s155 6 time_capped, s78 · s94 5) | 3: s155 PowerAction → RebellionCreditsAndQic(idx 94) · s204 ResearchAdvance → RebellionCreditsAndQic(45) · s94 Upgrade 46 → 45 | **0** | s59(완료 비교 4, time_capped False) |
| hor2 | — | 0/9 | 0 | **9/9 발동 안 됨**(end_round 불변) |

cmp8 바뀐 셋 모두 (i) **새 계획이 이김**(root-94 258.6 · root-45 91.7 · Navigation-2 180.2; base 계획 값은 그대로 258.3 · 90.0 · 171.0) —
새로 이긴 수의 첫 수는 모두 gain 0. 예산을 늘리면 순증 쪽이 아니라 다른 비순증 계획이 더 나옴.

## Activation

- 가치 항: 27블록 모두 terms 줄 출력(1계획 예외), 항 합 = 계획 값(s141 12+12+40.2+16+12+160.12 = 252.32 확인).
- cmp8: audit completed_comparisons가 8/9에서 4 초과 → 예산 덮어쓰기 발동.
- hor2: settings 줄은 `horizon 2`지만 계획 end_round 불변 → 롤아웃까지 안 닿음. 원인 미확인. (토론 1/1 정정: 처음 적은 「병렬 워커 지평 기본 1」은 근거 없음 —
  scratch_229에는 `parallel_search.install()` 호출이 없다.) 유력 후보: `tools/teacher_patches.py:2336–2356` charge_r3가 R1–R3 롤아웃 종료를
  `raw_horizon(state, 4) or _own_limit_reached`로 바꿔 지평 설정을 무시하고, `:2383–2397` own3는 R4–R6에서 자기 수 제한으로 먼저 멈춤 →
  이 두 패치가 켜진 판이면 지평 1 · 2가 같은 종료를 낳음(R5 s204만 값이 움직인 것과 맞음). 다섯 manifest의 실제 활성 패치와 계획별 종료 사유 확인이 먼저.
- 지평 판정 분모: R6 s184는 두 지평 모두 게임 끝이 한계라 지평 효과를 못 봄, 자기 수 제한에 먼저 걸린 계획도 마찬가지(토론 1/1) → 9가 아니라 실제로 지평이 연장된 결정만 셈.

## Reading (HANDOFF 1 order)

- (가) rest 6/9: ① 잡음 — 결정적 검색이라 반복 잡음 없음(229d), 다만 6개 중 3개는 차 3.0–5.6로 작아 「rest가 결정」은 s94 · s59 · s155에만 강하다.
  ④ 상호작용 — s94 PI 계획은 materials −14.2(PI가 더 남김)인데 rest −28.3: PI 수입이 rest에 들어가야 하는데 오히려 낮음 → rest 안의 순위 · 확장 항이
  상쇄하는지가 다음 질문. materials 3/9는 「순증 수 비용 > buildings 항」(광산 +4)으로, 건물 단가 판정은 rest 분해 뒤로(사전 등록대로).
- (나) cmp8 순증 전환 0/8 → 「예산 민감」 아님(읽힌 8결정). hor2는 ② 발동 실패라 판정 안 함 — 「지평 1이 건물 수입을 못 봄」은 아직 열려 있음.
  사전 분기상 미판정(cmp8 s59 1 + hor2 9)이 있으므로 **「평가 자체가 순증 건물을 낮게 봄」 결론 보류**.
- 검수 절 없음(결과 페이지에 `## 검수` 없음).

코드 · 배포 변경 없음(집계 스크립트만). lab 큐 비어 있음.

## 후속 확인 (E941, 봇 턴 — ㄱ0 · ㄴ)

- 활성 패치: 다섯 manifest(206–210) 모두 `teacher_patches:teacher_current` + 스위치 `own3`(grep 4/4 · 209 직접 읽음). `current_base`(`teacher_patches.py:11315`)는
  `guide_r1_charge3_…` 사슬이라 **charge_r3도 켜져 있음**, own3은 `install_own3_late`(`:11335`).
- 그래서 롤아웃 종료: R1–R3 결정(s141 · s55 · s78 · s94 · s59, 5개)은 `to_round4` = 4라운드 시작 또는 자기 3수(`OWN_MOVE_LIMIT = 3`, `:2247`) — **지평 설정을 안 봄**.
  R4–R6 결정(s155 · s179 · s204 · s184)은 설정 지평 **또는** 자기 3수 중 먼저(`:2389–2390`); s184 R6은 게임 끝. end_round 불변이 R4 · R5에서도 나온 것은 3수 제한이 먼저 걸린 것과 맞음;
  s204만 값이 바뀜(90.0 → 100.3, end_round 표기는 둘 다 6).
  → R1–R3 다섯과 R6 s184는 구조상 지평 효과 없음; **지평 판정 분모 상한 3(s155 · s179 · s204)**, s155 · s179는 값이 같아도 같은 라운드 안에서 더 진행했을 수 있어
  종료 사유 확인 전엔 미확인(토론 1/1 정정: 처음 적은 「≤ 1」은 확정 못 함). → 229f에서 hor2는 이 셋만 종료 사유와 함께 다시 봄.
  실제 탐색 지평은 주로 「자기 3수 (R1–R3은 4라운드 시작 상한)」.
- cmp8 s59: comparison_budget 8, completed 4, budget_stopped False, stop_reason `stable completed alternatives; no artificial wait`(`four_factions/preparation.py:713–715`, adaptive `converged`)
  → 예산이 아니라 수렴 정지가 멈춤. 예산 8에서도 같은 선택이므로 「예산 효과 없음(수렴)」으로 읽음; 사전 등록상 미판정 표기는 유지.
- 바뀐 질문: 「지평 1이 건물 수입을 못 봄」 → **「자기 3수 롤아웃이 순증 건물의 수입을 못 봄」**. 시험 = OWN_MOVE_LIMIT 3 대 6(R1–R3은 4라운드 상한 그대로).
- 229f 비교 규칙(토론 1/1): 양쪽 조건에서 **같은 goal 계획이 둘 다 완주**한 경우끼리만 비교; 길어졌는지는 `decisions`(전체 진행 단계, `preparation.py:681–692`)가 아니라
  계획별 종료 사유 · 끝 라운드 · **넘은 수입 경계 수**로 셈 — 분모 = 6수(또는 hor2)에서 수입 경계를 하나 이상 더 넘은 결정.

**정정(E942): 위 (가) 가치 항 표는 무효.** terms 줄은 `four_factions/value.py` potential()의 식(materials · 건물 2×min(h,2) …)으로 나눴고 rest = 나머지였는데,
실제 잎은 R1–R3에서 `teacher_patches.charge_value`(`:2309–2326` = guide_potential − standings − booster_pass …), R4–R6에서 `guide_potential`(`:1040–1121`)이다.
cc29c01 · 9bc79ef의 계측 분해(leaf_split, sum_check 0)로 s59: Science 계획 research 68.6 · ships 28.9 vs 순증 계획 57.1 · 14.0 — 229e가 「rest +22.4」라 부른 차의 상당 부분은
research · ships 항이었다. 「rest 6/9 → rest 분해」 분기는 철회하고 229f (가')에서 실제 잎으로 다시 센다.

## Proposal (user decision, nothing queued)

- (ㄱ0, 토론 1/1) 먼저 봇 턴 확인: 다섯 manifest의 활성 패치(charge_r3 · own3 · geodens_guide)와 CHARGE_LAST_ROUND, 계획별 종료 사유(지평 · 4라운드 고정 · 자기 수 제한 · 게임 끝).
- (ㄱ) 그 결과에 맞춰 scratch_229 고침(봇 턴, Sonnet): ① explain 계획 줄에 종료 사유 출력 ② rest를 수입 · 순위 · 확장 · 가이아 · 타일로 분해 ③ 미완료 계획 terms 건너뜀
  (지평 덮어쓰기 경로는 ㄱ0에서 원인이 나온 뒤 정함). → 229f: 같은 아홉 base + hor2 (≈15분). 판정(사전 등록 예정): rest 큰 셋(s94 · s59 · s155)에서 한 하위 항이
  차의 절반 이상이면 그 항; 지평은 **hor2에서 end_round가 실제로 늘어난 결정만** 분모로, 그중 순증으로 바뀜이 과반(분모 3 미만이면 판정 안 함)이면 「지평 1 탓」 후보.
- (ㄴ) cmp8 s59(비교가 안 늘어남) 원인 — budget_for가 예산을 4로 묶는지, 봇 턴 코드 읽기(≈1턴).
- (ㄷ) 남은 막힘 116결정 사유(E938 (ㄷ)).
Bot recommendation: (ㄱ0)+(ㄴ) 한 봇 턴 → (ㄱ) → 229f, 그다음 (ㄷ).
