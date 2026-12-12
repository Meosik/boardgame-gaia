# 행동 종류별 판정 기준 표 (2026-12-12, E625)

사용자 질문 「모든 행동이 점수로 평가받으면 안 되는데, 다른 기준이 있나?」에 대한 현황 조사다. 코드 읽기만 했고 게임은 돌리지 않았다.
대상은 현재 교사 `current_base`(`tools/teacher_patches.py:9885`, 팩토리 `..._nevlastracks_qicore`)와 스위치 4개(`SWITCHES`, `:9861`)다.
기준 사양은 `tools/teacher-current-cmp8-cap60-p2.json`, 기준 트리는 `baseline-teacher-20260917`(아래 BT)이다. TP는 `tools/teacher_patches.py`.

## 1. 결정 단계 셋

| 단계 | 하는 일 | 어디서 |
|---|---|---|
| ① 후보 차단 | 값과 무관하게 후보를 BLOCKED로 막는다. 맨 아래(−1000)로 보내는 것은 차단이 아니라 ② 순위를 내리는 것이고, 그 후보는 롤아웃 후보에 남는다 | 패치마다 `_wrap_rank`(TP:2245), 가지치기 `prune_indices`(TP:7652–7735) |
| ② 기본 점수 순위 | 후보마다 한 번 둬 본 상태 가치 차이로 순위를 매긴다. 비교가 없으면 이 순위만으로 정해지고, 비교가 있으면 무엇을 비교에 올릴지를 정한다 | `NativeFactionTeacher.rank`(BT/four_factions/teacher.py:95–129) |
| ③ 롤아웃 비교 | 올라간 후보·계획을 끝까지 둬 보고 예측 가치로 고른다 | BT/four_factions/preparation.py:501 이하, 비교 순서 :660–678 |

- 점수는 맨 VP가 아니다. `guide_potential`(TP:972–1046)이 계산하는 상태 가치다. 보유 VP, 순위, 연구, 자원, 파워, 수입, 부스터, 행성, 함선, 연방 등의 항목을 가이드 가격으로 VP 단위로 환산한다(1 VP = 1.5 충전, TP:2057).
  - **정정**: 직전 답에서 `state_evaluation`이라고 했는데, 현재 교사는 그것을 쓰지 않는다.
- ①·②의 패치는 모두 `Policies.rank`를 감싼다. 이 순위는 롤아웃 안에서 모든 좌석이 수를 고르는 정책이기도 하다. 그래서 차단이나 순위 변경은 무엇이 비교에 오르는지와 함께, 비교되는 각 줄이 어떻게 진행되는지도 바꾼다.
- 롤아웃 범위는 라운드에 따라 다르다.
  - R1–3: `charge_r3`가 4R 행동 단계 시작까지 둬 보고, 끝 상태를 `charge_value`로 잰다(TP:2074–2103, 한도 720결정).
  - R4 이후: `horizon_incomes 1`, 곧 이번 라운드 수입까지(tools/budget_teacher.py:177–196).
  - **정정**: 직전 답의 "이번 라운드까지"는 R4 이후에만 맞는다. 이 내용은 코드 읽기에서 나온 것이고, 실제 실행 로그로는 확인하지 않았다.
- 비교 예산은 최대 8개이고, 60초가 지나면 끝나지 않은 비교를 중단한다(budget_teacher.py:107–137).
  - 기본 순위 계산은 시간 상한과 상관없이 끝까지 하므로, 결정 전체 시간은 60초를 넘을 수 있다. 175 실측 초과율 A 11.0%, B 13.6%가 이와 맞는다. 기본으로는 현재 1위가 먼저 비교에 오르고, 이어서 다음 셋이 돌아가며 오른다.
  - 메뉴 계획
  - 루트: 막히지 않은 후보를 기본 점수 순으로, 행동 종류를 섞어서
  - 점수 쌍
- 비교를 마친 것 가운데 가장 높은 값을 고른다(`value_max`, TP:2163). 값이 정확히 같으면 메뉴 계획을 고른다(TP:5678).

## 2. 행동 종류별

| 행동 종류 | ① 후보 차단 | ② 기본 점수 순위 조정 | ③ 비교에 끼우는 칸·계획 |
|---|---|---|---|
| 무료 변환 | `free_conversions`가 고정 트리의 금지를 풀었음(TP:1607–1624). 다시 막는 것: `knowledge_to_credit` 6R 전 금지(TP:6270–6299), `idlecredit` R1–5 쓸 곳 없는 파워→돈(TP:7903), `prune_convs` 살 수 있는 행동을 열지 못하는 변환(TP:7350, 7716) | `qicore` QIC→광석은 맨 아래(TP:8091–8179) | `fednext` 연방 보충 칸(TP:8230), `qicore` 칸 |
| 태우기·파워 토큰 | `keeptoken` R1–5 그릇 <2 금지(TP:7951), `form_tokens` 가이아 포밍 뒤 <2 금지(TP:8941), `fedtokens`(TP:7446), `burn_short`(TP:7877), `burn_follow_up` 새로 여는 것 없는 태우기 금지(TP:6448) | `rebellion_ts`(TP:6400) | — |
| 파워 행동 | — | `power_first` 건설 자금이 되면 1위로(TP:8254), `balance` 7돈·2광석 행동(TP:8303), `power_prefs`(TP:340) | 스위치 `fill_short`(TP:6108, 8370) |
| 광산 | `gaia_asteroid_hold` 가이아 트랙 종족의 R1–3 소행성(TP:6313–6353). 도달 가능한 트랜스딤 행성이 없거나 고정 오프닝이면 손대지 않는다(:6331–6334). 포머를 쓸 수 있고 남은 라운드가 2 이상이면 차단한다(:6343). 아니면 차단하지 않고 −1000으로 순위만 내리며, 이 경우 롤아웃 후보에는 남는다(:6350–6353; BT preparation.py:660–662). `prune`, `fednext`의 `fed_site` | `ship_adjacent_mine`(TP:4897), `formedmine`(TP:8409) | `targetmine`(TP:8595), `fedseed`(TP:8771) |
| 업그레이드(무역소·연구소·의회·아카데미) | `tsonward` 셋째 무역소, R1–3에 연구소 광석이 없으면 금지(TP:8727), `fedup2`(TP:7597), `pilab`(TP:8758), `building_limits`(TP:3662), `academy_kind`(TP:3684) | `ts_chain_direct`(TP:2194), `tsfirst`(TP:9153), `labtwo` 둘째 연구소 +25(TP:8189), `building_due`(TP:3726) | `bigfirst`(TP:9271–9331), 스위치 `pi_now`(TP:9280) |
| 연구 | `track_steps`·`track_first` 라운드 목표 트랙(TP:3365, 3399), `gaia4_first`(TP:3464), `knowledge_spend` 지식 ≥4면 패스 금지(TP:2227) | `track_race`(TP:4837), `nevlastracks`(TP:8030–8079), `niche_tracks`(TP:4130) | `token_goals`(TP:4721) |
| 연방 | `fedtokens`, `fednext` | `fed_cluster`(TP:4298), `fedprog2` 진행 가중치 2(TP:550), `fednav`(TP:545) | `fedplan`(TP:5629), `fedfirst` 메뉴 1번 칸(TP:5660), `fedqueue`(TP:9194–9255), 스위치 `fed_queue_wide`(TP:9206, 기록 없음) |
| 가이아 포밍 | `form_tokens`, `former_use` 예산(TP:2771) | `formerqic`(TP:956) | — |
| 함선·확장 | `brainstone_ships`(TP:2744), `dead_tile`(TP:6361) | `artifact_tokens`(TP:6208), `lf_*` 가치 항목 | `creditpaths`(TP:8861) |
| 패스·부스터 | `tsfirst`가 연방·패스 금지 | `tier` 부스터 등급(시작 부스터는 비교 없이 결정, TP:6722–6750), `start_booster5` | `passalt` 패스가 아닌 최선 루트에 칸 하나(TP:8892) |
| 오프닝·시작 배치 | `academy_first`(TP:1644), `opening_budget`(TP:1564), `institute_first`(TP:1665), `start_spread`(TP:1903), `guide_r1` 먼 시작 차단(TP:1925) | `ship_setup`(TP:2290) | `uiqoo_openings` 가이드 순서(TP:1416), `setup_places` 배치마다 비교 |
| 라운드 전체 | `roundqueue` 고른 계획의 수를 라운드 끝까지 잠금(TP:9340–9366) | — | `order` 규칙 순서로 다시 둠(TP:9418–9455), `plan_menu`(TP:5610–5667), `task_dedup`(TP:6056–6181) |

- 이름만 남은 부분도 있다. `fedreach`(TP:9622)와 `gather3`(TP:9548)는 E613 이후 아무것도 하지 않는다. `formtokens`(TP:9627)는 이미 켜져 있는 `form_tokens`(TP:4146)를 다시 켤 뿐이다.
- 사용자 규칙과 코드의 대응:

  | 사용자 규칙 | 코드 |
  |---|---|
  | 그릇 ≥2 | `keeptoken` R1–5, `form_tokens`. 고정 트리에는 없다 |
  | 6R 전 지식→돈 금지 | `knowledge_to_credit` |
  | 변환은 막혔을 때만 | 문자 그대로의 규칙은 없다. 가장 가까운 것은 `prune_convs`(살 수 있는 행동을 열지 못하는 변환을 금지) |

## 3. kind_slots 상태

- 연결돼 있다(TP:6005–6027, 6146, 6175). 스위치 상태는 `trial`(TP:9868)이고 기본으로 꺼져 있다.
- 175에서 24판 A/B를 마쳤지만, 1–3R 60초 초과 결정 비율이 A 11.0%, B 13.6%로 예산 기준을 넘어 판정 보류다(E621).
- kind_slots는 ③ 단계에서 비교 순서만 행동 종류별로 다시 짠다. ①·②는 그대로다.

## 4. 읽은 것 (판정 아님)

- "점수만으로 정해지는" 결정은 없다. 모든 종류가 ①의 차단 규칙과 ②의 순위 조정을 거친다.
- 다만 ②의 바탕은 결국 `guide_potential` 한 숫자이고, 비교에 무엇이 오를지도 이 숫자가 정한다. E438 R5에서는 광산이 −5.8 ~ −15.1, 연구가 12.3을 받았다.
- 장기 투자(연구, 의회)를 이 숫자가 얼마나 낮게 보는지는 R1–3과 R4 이후에서 롤아웃 범위가 다르기 때문에 따로 봐야 한다. 측정한 적은 없다.
- 표는 하위 에이전트가 조사하고 내가 TP:2050–2104와 TP:9853–9901만 직접 확인했다. 나머지 줄 번호는 재확인이 필요하면 표에 적힌 위치를 열어 확인한다.
