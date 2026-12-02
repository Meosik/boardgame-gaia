# Cycle 154 — 발타크 가이아 4 먼저 + 광산 비교 자리 한 판 관찰 — 153 뒤 바뀐 규칙 전부, 6R

A = B = `tools/teacher-a-search4-h1-guide-r1-charge3-lf-more-vm-lf-ts-ships-menu1-all-tier-prune-fedplan-balance-formedmine-fednav-cutbad-fedspread-gather3-fedprog2-fedfirst-fedtokens-fedup2-targetmine-cap60-p2.json`
(4좌석 같은 교사). 153과 다른 것이 모두 함께 들어감: gaia4_first(E448 · E455 · E457 · E458), track_first(E449), fed_up_cap 2(E419), target_mine(발타크, E454),
menu_tie · blocked_reasons 기록(E435). former_qic(E462)은 **없음**. 큐: 사용자 12-02 「돌려」(이론 단계 한 판 예외, E459).
Pre-registered verdict: 없음(관찰). 153과의 차이를 한 규칙의 효과로 돌리지 않는다.
e362-20388@factions=Firaks,Itars,BalTaks,Xenos, 1판, 비교 4, cap60-p2, 6R, agentmaco, 커밋 65848a1, 21:33 → 22:30(57분). Result: lab/results/154-gaia4-targetmine-one-game.md.

**Health: 깨끗.** 완주 1/1, 종료 코드 0, 결정 268(153 318), 오류 · 타임아웃 · 폴백 0, 결정 최대 60.3초 · 중앙 6.4초.

## Charges in rounds 1–3 (the verdict)

관찰 판이라 판정 표 없음. 1–3R 충전(참고, `lab/scratch_151d_charges.py`): Firaks 107.5 · Itars 143.6 · BalTaks 155.4 · Xenos 142.5
(153: 153.5 · 158.4 · 151.2 · 81.6). 최종 VP(참고): Firaks 75 · Itars 73 · BalTaks 90 · Xenos 114 = 352(153: 120 · 83 · 86 · 87 = 376). 한 판이라 효과로 읽지 않음.

## Activation (`lab/scratch_154_review.py` · `scratch_154_after.py` · `scratch_154_idle.py`, `scratch_146_buildings.py`, `scratch_151d_fedleft.py`)

**발타크 가이아 4: R1에 도달(153 R5).**
- 경로: 연구소 타일로 가이아 2(row32) → 지식 4 연구로 3(row38) → QIC 아카데미 타일로 4(row46).
- 아카데미 광석 6: 보유 2 + 전력 3→광석 1 두 번(사이에 소각 2) + QIC 2→광석 2.
- gaia4_first 막기는 row16 · 17 · 25 · 38에서 각 4후보. **광석 파워 행동은 안 씀**: 합법이던 row32에는 연구소 광석(3)이 이미 있어 앞세울 조건이 아니었고, row37에 이타르가 가져감.
- 이클립스 연구 행동은 R1–R2에 없음(입장 R3, 그때 한 번 지형 개조에 씀). 지식 파워 행동 0.

**발타크 광산 신축**: R1–R6 1 · 4 · 2 · 1 · 0 · 0(153 R3–R5 0). target-mine은 비교 3번 · 승리 3번(R2 row84 · 94, R3 row110; row84는 root-10과 값이 같음).

| 좌석 | 연방(라운드) 154 | 153 | 최종 건물 전력 154 / 153 | R1 목표 트랙 |
|---|---|---|---:|---|
| Firaks | 1(R5) | 2 | 14 / 18 | 경제 2 도달 |
| Itars | 1(R2) | 1 | 16 / 16 | 가이아 1 도달(의회 오프닝) |
| BalTaks | 2(R2 · R4) | 1 | 14 / 14 | 가이아 4 도달 |
| Xenos | 2(R3 · R5) | 2 | **22** / 20 | 표에 목표 없음(항해 3) |

연방 합 6(153 6), 좌석 ≥3 0/4. 전력 = 광산 1 · 교역소 2 · 연구소 2 · 의회 3 · 아카데미 3.

**발타크 R5–R6은 자원을 남기고 멈춤**: R5 패스 때 광석 11 · 돈 28, 끝날 때 광석 15 · 돈 30. R4 뒤 새 건물 0.
- 새 광산 후보 0(R5–R6 8결정 모두): 항해 0, QIC는 0이거나 바로 씀. 발타크는 의회 전에 항해를 못 올림(R5 연구 후보 5트랙, 항해 없음).
- **포머 3개를 모두 소행성 광산에 씀**(R2 -7,0 · R3 2,1 · R4 4,2, `TwilightRangeBuild`; 돌아오지 않음). R5부터 포머→QIC가 0. R3의 2,1은 target_mine이 고른 자리.
- 업그레이드는 광산 8개 → 교역소가 합법이었지만 8개 모두 연방 안. fed_up_cap(연방 안은 교역소→연구소만)이 8개 모두 막음(`_fed_up_out`, 코드 읽기; 로그에는 「prune」으로 묶여 있음).
  교역소가 없어 의회도 못 감: 메뉴 `PlanetaryInstitute@2,-2`가 R6에 비교에 들었지만 첫 수가 다른 행동으로 대체됨.

## Reading (HANDOFF 1 order)

- 가이아 4: ② 활성 확인 — 목표(R1)를 이 판에서 달성. 한 판이고 충전 흐름이 153과 달라 gaia4_first만의 효과인지는 모름. 광석 앞세우기 · 이클립스 부분은 발동하지 않아 미확인.
- 광산: target_mine은 넣은 3번 모두 골라짐. 초반 확장은 나왔으나 R5–R6에 멈춤.
- 후반 정지: ④ 규칙끼리의 상호작용 — 소행성에 포머를 다 씀 + 의회 금지(≤R5)로 항해 막힘 + fed_up_cap이 연방 안 광산을 교역소로 못 올림. 셋이 겹쳐 쓸 곳이 사라짐.
  어느 하나를 풀면 VP가 오르는지는 재지 않음.
- gaia_asteroid_hold는 R1–R3에 차원 변형 행성이 닿을 때만 막는 규칙이라 세 번의 소행성을 막지 못함(R4는 범위 밖; R2 · R3에 조건이 왜 안 걸렸는지는 미확인).
- 연방 목표(≥3, E406) 0/4. 제노스는 최종 전력 22로 목표(E450)에 닿았지만 2연방.

코드 · 배포 변경 없음. 큐 비어 있음, 이론 단계 유지.

## 검수

결과 페이지에 `## 검수` 절 없음(두 번째 모델 검수가 붙지 않음).

## Proposal (user decision, nothing queued)

- (ㄱ) 포머를 소행성에 쓴 세 결정(row75 · 110 · 149)을 former_qic 켠 평가로 다시 잼(봇 턴, 게임 · 롤아웃 없음): 소행성 광산이 여전히 1위인지, R2 · R3에 gaia_asteroid_hold가 왜 안 걸렸는지.
- (ㄴ) fed_up_cap 예외(사용자 규칙이라 사용자 결정): 발타크가 새 광산을 지을 수 없고 자원이 남으면 연방 안 광산 → 교역소 → 의회를 허용할지.
Bot recommendation: (ㄱ) 먼저, (ㄴ)은 사용자 답.
