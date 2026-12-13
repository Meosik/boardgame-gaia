# 다카니안 규칙 20줄 → 코드 분류 (2026-12-13, 게임 없음 · 코드 수정 없음)

원본: `rules/darkanians.md`(결정 질문 0, 맥락으로 `lf-common.md` · `ships-common.md`). 대조한 코드: `gaia-rl/tools/teacher_patches.py`, `gaia-rl/tools/booster_prefs.py`, 엔진 `gaia-engine/src/faction/impls/darkanians.rs` · `rules/engine.rs`(모양 비교: `nevlas_rules.py` · `hadschhallas_rules.py` · `bescods_rules.py`). 방식은 네블라 · 테란 분류와 같다.
분류: **A** 막기·순서 규칙으로 새로 넣을 것(스위치 `darkanians_rules`) · **B** 이미 비슷한 코드가 있음 · **C** 교사 탐색·맵 판단·지표에 맡김 · **D** 기존 코드와 어긋남.
R4-3 · R5-1만 부분이 다른 분류라 R4-3a · R4-3b, R5-1a · R5-1b로 나눔(20줄 → 22칸).

| 분류 | 수 | 줄 |
|---|---|---|
| A | 6 | R2-1, R4-3b, R5-1b, R5-2, R9-1, R10-2 |
| B | 4 | R3-1, R5-1a, R8-1, R9-2 |
| C | 9 | R3-2, R6-1, R6-2, R7-1, R7-2, R8-2, R10-1, R11-1, R11-2 |
| D | 3 | R4-1, R4-2, R4-3a |

## D — 기존 코드와 어긋남
1. R4-1 · R4-3a(경제 2 · 4단계, 아카데미 빌드는 경제 최소 2 · 각이 나오면 4): mj01 팔의 `MJ_ECONOMY_CAP = 2`(3159줄)가 **모든 종족의 경제를 6R 전 2로 묶음**(MJ01-10 「확장판 경제 3–4 약화」). 다른 팔은 `TRACK_STEPS['Darkanians'] = ((1, 'economy', 2),)`(3149줄) · `ECONOMY_COUNTED['Darkanians'] = 4`(925줄)라 어긋나지 않음 → `darkanians_rules`가 켜진 팔에서는 다카니안만 경제 상한을 4로(4단계는 "각이 나올 때" — 봇 해석: 경제 4가 바로 수입 · 타일 · 라운드 점수를 줄 때, 아니면 2에서 멈춤은 탐색).
2. R4-2(테라포밍 보조 능력이 없으니 테라포밍 트랙을 올리거나 1테라포밍 부스터 · 파워 행동 · 크레딧 행동에 의존): mj01 팔의 `MJ_TRACK_CAPS['Darkanians'] = {'terraforming': 0}`(3161줄, MJ01-11 「테라포밍 건너뛰고 항법 3」)이 테라포밍 트랙을 **아예 막음** → 상한 0을 풀기(트랙을 주 트랙에 넣지는 않음: `MJ_FACTION_TRACKS['Darkanians'] = ('navigation', 'economy', 'ai')`(3166줄) · `FACTION_TRACKS['Darkanians'] = ('economy', 'navigation')`(7311줄)는 그대로 — 규칙이 "올리거나 … 의존"이라 트랙은 선택지일 뿐 필수가 아님). 다카니안은 모든 행성이 1단계(`_terraform_steps` 7283줄, 엔진 `terraforming_distance_override` Some(1))라 테라포밍 2단계부터 광산 한 개당 광석 절약이 큼.

## A — 새 코드 후보 (스위치 `darkanians_rules`)
1. 시작 부스터(R2-1): 1테라포밍 부스터(엔진 12, `TERRAFORM_BOOSTER` 1205줄)를 티에프마스가 시작 건물에서 `SHIP_SETUP_RANGE`(3) 안이고 모웨이드 자리가 없을 때 맨 앞, 즉시 포밍 부스터(5)를 그다음 — `first_boosters` 훅(`booster_prefs.py`에 다카니안 줄 없음; `BOOSTER_CHARGES`의 `TERRAFORM_NEEDED`(6684줄)는 상황 가산만). 같은 조건 판단이므로 `darkanian_terraforming`(1209줄)이 즉시 포밍 부스터(5)도 공급으로 세도록(봇 해석). `DARKANIAN_TERRA_RICH = 1`(1206줄)은 그대로 — 규칙은 점수 기대만 말하고 오프닝 문턱 수치는 없음. "모웨이드가 있으면 티에프마스 경쟁"은 봇 해석(모웨이드 자리 = 경쟁).
2. 아카데미 빌드 트랙 상한(R4-3b): 아카데미가 있고 의회가 없을 때 경제 · 항법 말고 트랙은 3까지(`TRACK_CAPS`(3124줄)에 다카니안 갈래, 3 → 4가 바로 고급 타일 · 라운드 점수를 주면 풀기 — 봇 해석 「바로 이득」).
3. 아카데미 종류(R5-1b): 리벨리온을 탐사했으면(`REBELLION = 1` in `explored_ships`, 3692줄) QIC 아카데미(`AcademyType::Qic`), 아니면 지식 아카데미(`Science`)만 — `academy_kind_scores`(3741줄)에 `darkanians_rules` 갈래, `academy_only(player)` 훅(`nevlas_rules` 모양).
4. 고급 타일이 걸린 트랙 먼저(R5-2): 경제나 항법 위 고급 타일(`advanced_tech_tiles`의 그 트랙 칸)이 패스 타일 — 연구소당 3점(7) · 연방당 3점(11) · 소행성당 2점(14) · 행성 유형당 1점(19) — 이거나 수입 고급 타일(번호 미확인)이면 그 트랙의 연구를 다른 트랙보다 앞(`SCIENCE_WHEN`(3301줄)과 같은 조건부 순서 모양). 심우주 섹터당 패스 2점(15)은 cut_bad라 뺌(한계 첫 줄).
5. 티에프마스 행동 먼저(R9-1): 티에프마스를 탐사했고(`TFMARS_SHIP = 2`, 2495줄) 그 1테라포밍 · 즉시 포밍 행동을 누를 수 있으면 다른 행동보다 앞(순서만). 모웨이드가 같은 배를 탐사했으면 걸지 않음(경쟁 — 봇 해석). 그릇 2토큰 규칙(`KEEP_TOKENS` 8238줄)은 그대로 위에 둠. 티에프마스 행동의 엔진 행동 이름은 번호 미확인.
6. 행성 유형 기물(R10-2): 1테라포밍 행동(부스터 12 행동 · 티에프마스 행동)을 2라운드 이상 눌렀거나 행성 유형 4개 이상(봇 해석 「계속 눌렀다면」)이면 행성 유형당 1점 패스 고급 타일(19)을 `LEAD_ADVANCED` 앞에, 2R 이후 패스 부스터 선택에서 행성 유형당 VP 부스터(10, `PLANET_TYPES_BOOSTER` 6672줄)를 앞. 훅은 `nevlas_rules` `LEAD_ADVANCED` · `bescods_rules._order_variants` 모양.

## B — 이미 있는 코드
- R3-1: `DARKANIAN_OPENINGS[True]` 의회 오프닝 맨 앞(1203줄, `opening_res`, `_guide_opening_labels` 1369줄); 의회 능력(새 섹터 첫 식민 2돈 1지식, 인터스페이스 제외)은 엔진 `darkanians.rs` `on_build`. 테라포밍 공급이 없을 때 아카데미 먼저(`False` 갈래)는 SH-DK 출처라 출처 순위(LF > SH > B ≈ PG)로 PG25의 무조건 의회보다 앞 — 그대로.
- R5-1a: `PRUNE_TILE_TABLE['Darkanians'] = {'good': (2, 11)}`(7383줄) — 1광석1파워 수입(2) · 2테라포밍 광산 건설(11).
- R8-1: 같은 good (2) + 경제 2(`TRACK_STEPS`); QIC → 광석은 자원이 막힐 때만이라 `CONV_KEEP`(7553줄)의 「막힐 때 변환 허용」과 같음(사용자 12-04 「QIC → 광석은 흔한 수」).
- R9-2: `ship_setup` 시작 위치 배 우선(`SHIP_FOR_INCOME` 광석 → 티에프마스, 2326줄)과 `darkanian_terraforming`의 티에프마스 사거리 확인(1215줄).

## C — 코드 안 함
1R 리벨리온 진입 수순(R3-2), 광산 과감히(R6-1 — 탐색, `lf-common` R6-1과 같은 결), 아카데미 빌드의 의회 생략(R6-2 — 고정 라운드 없음, `BUILDING_DUE`에 다카니안 없음 그대로), 연방(R7-1, R7-2 — 1R 연방 각 · 「3연방까지만」 · 고급 타일 「가장 좋은 것」은 탐색; `FED_PROGRESS_GOAL = 3`(573줄)은 PPO 관문이라 상한 아님), QIC로 거리 늘리기(R8-2 — 탐색), 섹터 확장 · 섹터 목표(R10-1 — 맵 판단, 하 신뢰도), 운영 일반론(R11-1), 최후 수단 3광석 테라포밍(R11-2 — 건설 비용이라 탐색).
- R3-2의 「2지식 → 2돈 1QIC」는 리벨리온 배 행동(teacher_patches 1537줄 주석, 탐색이 판단)이고, 사용자 12-13 「막지 말고」 — 12-03 「6R 전 지식 → 크레딧 금지」에 들지 않음(Q-darkanians-rebellion 결정). 수순 자체는 탐색이라 C, 지금 코드도 막지 않음.

## 한계
- **cut_bad 충돌(Q-cutbad-1 결정 12-13: 이 종족은 풀지 않음)**: `BAD_ADVANCED = {1, 5, 6, 9, 12, 15, 16}`(teacher_patches.py 7822줄, 사용자 11-30 「그대로 빼자」)가 모든 종족에서 이 고급 타일들을 막는다. 이 분류표가 앞세운 고급 타일 중 이 번호(심우주 섹터당 패스 2점 15 — R5-2 「패스 고급 기술」)는 cut_bad를 유지하고 순서 규칙에서 빠진다(구현 때 종족별 해제 없음).
- 코드 대조는 teacher_patches.py · booster_prefs.py, grep 기준; mj01(`MJ_*`, `ships_menu1_all` 팔만) · `opening_res` · `GUIDE_FACTION_PARTS`(238줄 `track_set` · `track_steps`)가 어느 팩토리에서 켜지는지는 확인 안 함 — D-1 · D-2는 mj01 팔에서만 어긋남.
- A-1 「모웨이드 = 경쟁」 · 즉시 포밍 부스터를 공급으로 셈, A-2 「바로 이득」, A-5 모웨이드 탐사 판단, A-6 「계속 눌렀다면」은 봇 해석.
- 고급 타일 번호는 엔진 `apply_advanced_tech_tile_immediate_reward`(engine.rs 3195줄) · `advanced_tech_tile_pass_bonus`(3479줄)로 확인; 수입 고급 타일과 티에프마스 행동 이름은 번호 미확인. 부스터 번호는 `booster_prefs.py` 6–7줄 주석.
- 출처가 SHDK 한 곳에 몰려 있고 신뢰도는 대부분 중, R5-2 · R10-1 · R10-2는 하.
