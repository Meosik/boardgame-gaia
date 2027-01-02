# Cycle 229g — base vs long (자기 12수 · 지평 2) — 고친 잎 코드로 아홉 결정 재분해와 롤아웃 길이, 재생만

A = base(실제 판 설정: 비교 4, 지평 1, 자기 3수), 93b9ad7 이후 코드(booster 최댓값 · charge 잎 standings · booster_pass · vp 빼기).
B = long(자기 12수 + 지평 2) 여섯 결정 s155 · s55 · s78 · s179 · s94 · s59(s204 R6 수입 뒤 없음 · s141 base round4 상한 · s184 게임 끝 제외).
도구 scratch_229 explain(leaf_split · stop · incomes_crossed · sum_check). 큐 E943 (ㄱ)(토론 2/2 · 사용자 「해」).
Pre-registered verdict (탐색용): (가') base 고른 계획 − 순증 계획(첫 수 gain 1) leaf_split |최대| 항(booster · inline 따로), 한 항 5/9 이상이면
그 항 단가 점검, 아니면 R1–R3 charge / R4–R6 guide로 나눔, 229f와 최대 항이 바뀐 결정 적음. (나) 같은 goal 양쪽 완주끼리, 분모 = 순증 계획이
base보다 수입 경계를 더 넘은 결정(최대 6), 3 미만 판정 안 함, 분모 중 순증 수로 바뀐 결정 과반이면 「자기 3수 · 지평 1 롤아웃이 순증 건물 수입을 못 봄」 후보,
아니면 「과반 전환 근거 없음」(「롤아웃 길이 탓 아님」으로 단정하지 않음), n/분모 병기.
결정: 다카니안 210 s141 · s155 · s204, 네블라 206 s55 · s78 · s179, 타클론 209 s94, 팅커로이드 209 s59, 아이타 207 s184.
agentmaco, commit ee8865e8, 2027-01-03 01:53 → 02:09(16분). Result: lab/results/229g-power-chances-long.md,
전체 출력 runs/lab-229g-power-chances-long.txt, 집계 `gaia-rl/lab/scratch_229g_review.py`(229f 스크립트에서 adj · booster 합치기 뺌, long 조건).

**Health: 깨끗.** 종료 0, 블록 base 9 · long 6, settings 줄 = 조건(own_limit 3/12, horizon 1/2), 완주 계획 모두 stop 줄,
|sum_check| ≥ 1e-6 인 계획 0. 종료 사유: base own_limit 23 · horizon 8 · round4 4; **long round4 14 · horizon 1 · own_limit 1** → 12수는 거의 모든 계획에서 라운드 끝까지 감.

## (가') 고른 계획 − 순증 계획, 최대 차 항 (판정)

| 결정 | 잎 | 고른 수 | 순증 수 | 값 차 | 최대 차 항 | 229f 대비 |
|---|---|---|---|---:|---|---|
| R3 s141 다카니안 | charge | Pass | Build 광산 | +3.8 | materials +12.7 | 같음 |
| R4 s155 다카니안 | guide | PowerAction | PowerAction(fed-seed) | +11.5 | research +8.9 | 같음 |
| R5 s204 다카니안 | guide | ResearchAdvance | Upgrade | +3.0 | inline +4.0 | booster_inline → inline(booster 차 0) |
| R2 s55 네블라 | charge | ResearchAdvance | Upgrade | +1.2 | research −11.4 | 같음(둘째 materials +10.3) |
| R3 s78 네블라 | charge | EclipseResearchBoost | Upgrade | +7.2 | research_options +4.3 | 같음 |
| R5 s179 네블라 | guide | FreeAction | Build 광산 | +2.8 | materials +8.8 | 같음 |
| R3 s94 타클론 | charge | Upgrade | Upgrade(PI) | +18.1 | research +22.9 | 같음 |
| R2 s59 팅커로이드 | charge | ResearchAdvance | 부스터 광산 | +33.0 | ships +14.9 | 같음 |
| R6 s184 아이타 | guide | PowerAction | 반란 교역소 | +3.0 | inline +4.0 | booster_inline → inline(booster 차 0) |

최대 항 집계: research 3/9 · materials 2 · inline 2 · research_options 1 · ships 1 → **5/9 넘는 항 없음**.
종류별: charge(5) research 2 · materials · research_options · ships 각 1; guide(4) inline 2 · research 1 · materials 1 → 어느 쪽도 한 항 과반 없음.
고친 코드에서도 아홉 결정의 계획 값 · 항 차가 229f와 같음(booster 최댓값 고침은 이 아홉에서 고른 · 순증 계획 양쪽이 같은 값이라 차에 영향 없음).

## (나) 롤아웃 길이 (판정)

| 결정 | base → long 고른 수 | 같은 goal 완주 계획 수입 경계 base → long | 분모 | 순증으로 바뀜 |
|---|---|---|---|---|
| R4 s155 | PowerAction/93 → PowerAction/68 | current-choice 1→2(공통 goal은 이것뿐, 순증 계획 없음) | 아니오 | — |
| R2 s55 | ResearchAdvance/21 그대로 | colony · current-choice · root-23 모두 1→2 | 예 | 아니오 |
| R3 s78 | EclipseResearchBoost/1 → **Upgrade/50** | 셋 모두 0→1 | 예 | **예** |
| R5 s179 | FreeAction/19 그대로 | current-choice 0→1(공통 goal은 이것뿐, 순증 계획 없음) | 아니오 | — |
| R3 s94 | Upgrade/46 그대로 | PI · current-choice · root-61 · track-plan 모두 0→1 | 예 | 아니오 |
| R2 s59 | ResearchAdvance/26 그대로 | current-choice · root-24 · target-mine 모두 1→2 | 예 | 아니오 |

**분모 4 (≥ 3), 순증으로 바뀜 1/4 → 과반 아님 → 사전 분기 「과반 전환 근거 없음」(1/4; 판정 불가 2 = s155 · s179).**

## Reading (HANDOFF 1 order)

- (가') ① 표본 9, 탐색 판정. ② 발동: leaf_split이 고친 잎 식을 나눴고 sum_check 0. ③ 결론은 229f와 같음 — **차를 만드는 항이 결정마다 달라 한 항 단가 고치기 A/B 근거 없음**.
  guide 쪽 inline 2/4(s204 · s184)는 둘 다 +4 대 fed_progress −1로 값 차 3인 작은 차이라 guide 과반 아님. 남은 묶음: 광산 대신 패스 · 무료 행동 s141 · s179는 materials +12.7 · +8.8 > 광산 계획의 vp+buildings 차(−7.75 · −8.33, s179는 ships +4.4도 고른 쪽); s55는 순증 수가 Upgrade라 광산 묶음 아님(최대 research −11.4, 둘째 materials +10.3).
- (나) ① 분모 4 중 1은 작은 수지만 사전 규칙 안. ② 발동: long 계획 14/16이 round4까지 가고 수입 경계가 분모 넷 모두 하나씩 더 넘음(0→1, 1→2) — 길이 손잡이는 이번엔 실제로 작동.
  ③ 결론: **수입을 한 번 더 봐도 넷 중 셋은 같은 비순증 수를 고름** → 이 네 결정에서는 길이를 늘려도 과반 전환 근거 없음(n=4, 「길이 탓 아님」으로 단정하지 않음).
  s78(R3 네블라)만 Upgrade로 바뀜 — R3 결정이 base에서 수입 0(4라운드 상한 전 자기 3수 정지)이던 경우라, 수입 0 결정에서만 길이가 영향 준 한 사례.
  s155 · s179는 long에서 순증 계획이 공통 goal로 남지 않아 분모 밖(비교 계획 구성이 바뀜) — 판정 불가 둘.
- ⑤ 측정 창: 이 표본은 R2–R6 결정이고 수입 경계 하나 더까지만 봄; 그 이상은 시험 안 함.
- 검수 절 없음(결과 페이지에 `## 검수` 없음).

코드 · 배포 변경 없음(집계 스크립트 scratch_229g_review.py만 추가). lab 큐 비어 있음.

## 후속: materials 단가 대조 (E945, 봇 턴, 코덱스 이상 없음 → 진행)

도구 `gaia-rl/lab/scratch_229h_materials.py`(같은 출력에서 base 고른 계획 · 순증 계획의 잎 자원 · 건물 · leaf_split). 단가 = `tools/guide_value.py:18`
CHARGE 돈 1.2 · 광석 4 · 지식 4 · QIC 7 충전(LF01 / LF02 §1); VP 환산은 `:21`의 1.5가 아니라 **E865 라운드별 충전/VP**(`tools/owner_bans.py:1304`
{2: 1.2, 3: 1.4, 4: 1.6, 5: 1.8, 6: 2.0}, 잎 라운드 기준 — 토론 2/2 정정, 처음 1.5 고정으로 잘못 환산). 잎 materials = balanced_materials + power_value.

| 결정 | 잎 | 순증 계획이 더 쓴 자원 | LF01 환산(잎 라운드 율) | 잎 materials 차 | 순증 쪽이 얻은 항 |
|---|---|---|---:|---:|---|
| R3 s141 다카니안 | charge | 광석 1 · 돈 2 · **QIC 2**(광산 3번째) | 20.4 충전 ÷ 1.6(R4) = 12.75 VP | +12.74 | vp +4 · buildings +3.75 · fed_progress +1.25 = 9.0; income 같음 |
| R5 s179 네블라 | guide | 광석 3 · 돈 4 · QIC 1 (지식은 고른 쪽이 3 덜 가짐) | 11.8 충전 ÷ 1.8(R5) = 6.56 VP | +8.78 | vp +5 · buildings +3.33 · income +1 · fed_progress +1.11 = 10.4; 고른 쪽 ships +4.44 |
| R2 s55 네블라 | charge | 광석 2 · 돈 2(연구소 업그레이드) | 10.4 충전 ÷ 1.4(R3) = 7.43 VP | +10.28 | research +11.43 · vp −1 · income −1.35 |

- **세 결정 모두 단가는 LF01 표 그대로** → 사전 분기 **「단가 문제 아님」**(자원을 남긴 판단이 옳다는 결론은 아님).
- s141: 순증 광산은 다카니안의 **세 번째 광산 = 광석 수입 0**(`gaia-engine/src/rules/engine.rs:47` UNIVERSAL_MINE_TABLE [1, 1, 0, …], 룰북 개인판과 같음)이라 income 항이 같은 것은 맞음. 차는 QIC 2개(14 충전) 지출이 거의 전부.
- s179: materials 혼자가 아니라 materials +8.78 + ships +4.44(우주선 탐사) = 13.2 > 광산 쪽 10.4. 묶음은 「materials 단독」이 아님.
- s55: 광산 아님(업그레이드). materials +10.28과 research −11.43이 거의 상쇄, 값 차 +1.2는 vp · income.
- **토론 1/1 정정(잎 materials 분해, scratch_229 fe41798: materials · power · former_qic 따로 + cap_loss = 돈/광석 균형 상한이 깎은 값, 봇 턴 재실행 base 세 결정, 값 · sum_check 0 재현)**:

  | 결정 | materials(상한 뒤) 고른/순증 | power | former_qic | cap_loss 고른/순증 | 맞춤(토론 2/2) |
  |---|---|---|---|---|---|
  | s55 | 30.36 / 20.08 (+10.28) | 15.00 / 15.00 | 0 | **0.21 / 3.06** | 7.43 + 상한 2.85 = 10.28 |
  | s141 | 41.50 / 28.75 (+12.75) | 15.62 / 15.62 | 0 | 0 / 0 | 12.75 |
  | s179 | 31.78 / 25.22 (+6.56) | **13.33 / 11.11 (+2.22)** | 0 | 0 / 0 | 6.56 + 전력 2.22 = 8.78 |

  잔차 0: 출력 `res` 줄은 잎 자원과 같고, 앞서 적은 잔차(+0.50 · −0.85 · −1.31)는 1.5 고정 환산 탓이었음(토론 2/2 정정, 처음 「res 줄 ≠ 잎 자원」은 틀림).
  s55의 잎 10.28 중 **2.85는 균형 상한**(`guide_value.py:91–104`, B1-1 uiqoo B01 원칙 1: 광석 × credit_ratio 넘는 돈은 0, E788) — 순증(연구소) 계획은 광석 2에 돈 7이라 돈 일부가 0으로 셈. **이 2.85가 값 차 1.19보다 커서, 상한이 없으면 s55는 순증 업그레이드가 이김** → s55는 LF01 단가가 아니라 균형 상한 규칙이 가름.
  s141은 전력 · 상한 차 0, materials 차는 LF01 단가 × E865 율 그대로. s179는 materials +6.56에 전력 +2.22(`:112–119`, 고른 쪽이 그릇에 전력 더 남김)가 더해진 것.
- 해석: LF01 단가 자체는 세 결정 모두 그대로 쓰임. 다만 s55의 판단은 균형 상한(자료 근거 있는 규칙)에 걸림 — 상한 규칙의 적용(credit_ratio가 다음 건물 비용 합으로 정해짐)이 맞는지는 이 표본으로 판정 못 함. 잎 값은 자료 단가로 일관되게 계산되고, 순증 수가 지는 계획 값 차는 3.8 이하(s55 1.2 · s179 2.8 · s141 3.8). 한 단가를 바꿀 근거는 없음 → 이 갈래(비교돼 진 아홉 결정)는 닫고 남은 막힘 116결정으로 넘어감.

## Proposal (user decision, nothing queued)

- (ㄱ) materials 봇 턴 분석(E943 (ㄴ)): s141 · s179는 광산 계획, s55는 Upgrade 계획과 — 각 결정의 실제 순증 계획 leaf_split(vp · buildings · research · ships) 차를 materials 하위 값(자원별 단가 × 양)과 같은 단위로 나란히, 단가 출처(사용자 값 E865 · E869 · 자료 claim) 대조. 단가가 어긋나면 그 단가 A/B 후보; 맞으면 「단가 문제 아님」으로만 적음(자원을 남긴 판단이 옳다는 결론은 아님). 비용 봇 턴 1(새 lab 없음).
- (ㄴ) E940 (ㄷ) 남은 막힘 116결정 사유(lab command ≈30분).
- (ㄷ) s78 한 결정: long에서 Upgrade로 바뀐 항 차(봇 턴 explain, 가치 낮음).
Bot recommendation: (ㄱ) → (ㄴ).
