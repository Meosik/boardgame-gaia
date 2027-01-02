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
- hor2: settings 줄은 `horizon 2`지만 계획 end_round 불변 → 롤아웃까지 안 닿음. 추정 원인: 병렬 탐색 워커는 `parallel_search._state['horizon']`
  (기본 1, `tools/parallel_search.py:26`)을 쓰고, 이를 갱신하는 set_horizon 감싸기(`:383–390`)가 scratch_229의 `set_horizon` 호출(`scratch_229_power_chances.py:74`)
  뒤 교사 생성(`:78`) 때 설치되면 워커 지평은 1로 남음(미확인; 주 프로세스 reached_horizon만 바뀌어 s204 값만 움직인 것과 맞음).

## Reading (HANDOFF 1 order)

- (가) rest 6/9: ① 잡음 — 결정적 검색이라 반복 잡음 없음(229d), 다만 6개 중 3개는 차 3.0–5.6로 작아 「rest가 결정」은 s94 · s59 · s155에만 강하다.
  ④ 상호작용 — s94 PI 계획은 materials −14.2(PI가 더 남김)인데 rest −28.3: PI 수입이 rest에 들어가야 하는데 오히려 낮음 → rest 안의 순위 · 확장 항이
  상쇄하는지가 다음 질문. materials 3/9는 「순증 수 비용 > buildings 항」(광산 +4)으로, 건물 단가 판정은 rest 분해 뒤로(사전 등록대로).
- (나) cmp8 순증 전환 0/8 → 「예산 민감」 아님(읽힌 8결정). hor2는 ② 발동 실패라 판정 안 함 — 「지평 1이 건물 수입을 못 봄」은 아직 열려 있음.
  사전 분기상 미판정(cmp8 s59 1 + hor2 9)이 있으므로 **「평가 자체가 순증 건물을 낮게 봄」 결론 보류**.
- 검수 절 없음(결과 페이지에 `## 검수` 없음).

코드 · 배포 변경 없음(집계 스크립트만). lab 큐 비어 있음.

## Proposal (user decision, nothing queued)

- (ㄱ) scratch_229 고침(봇 턴, Sonnet): ① 지평 덮어쓰기를 워커까지 — 교사 생성 뒤 `set_horizon` 다시 호출(또는 `parallel_search._state['horizon']` 직접 설정),
  블록마다 계획 end_round를 settings와 대조해 찍음 ② rest를 수입 · 순위 · 확장 · 가이아 · 타일로 나눠 출력 ③ 미완료 계획 `end_player` KeyError는 건너뛰고 `terms skipped` 표시.
  → 229f: 같은 아홉 결정 base + hor2 (≈15분, 제한 1시간). 판정(사전 등록 예정): rest 큰 셋(s94 · s59 · s155)에서 한 하위 항이 차의 절반 이상이면 그 항 → 다음 = 그 항 단가 점검;
  hor2 순증으로 바뀜 3/9 이상이면 「지평 1 탓」 후보.
- (ㄴ) cmp8 s59(비교가 안 늘어남) 원인 — budget_for가 예산을 4로 묶는지, 봇 턴 코드 읽기(≈1턴).
- (ㄷ) 남은 막힘 116결정 사유(E938 (ㄷ)).
Bot recommendation: (ㄱ) → 229f, (ㄴ)은 (ㄱ) 턴에서 같이 읽음, 그다음 (ㄷ).
