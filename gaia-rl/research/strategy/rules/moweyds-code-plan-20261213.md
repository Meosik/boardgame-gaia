# 모웨이드 규칙 19줄 → 코드 분류 (2026-12-13, 게임 없음 · 코드 수정 없음)

원본: `rules/moweyip.md`(결정 질문 0; 맥락 `rules/lf-common.md` · `rules/ships-common.md`). 대조한 코드: `gaia-rl/tools/teacher_patches.py`, `gaia-rl/tools/booster_prefs.py`(모양 비교: `nevlas_rules.py` · `bescods_rules.py`), 번호 확인 `gaia-engine/src/rules/engine.rs`. 방식은 네블라 · 테란 분류와 같다.
분류: **A** 막기·순서 규칙으로 새로 넣을 것(스위치 `moweyds_rules`) · **B** 이미 비슷한 코드가 있음 · **C** 교사 탐색·맵 판단·지표에 맡김 · **D** 기존 코드와 어긋남.
R7-1(R7-1a · b · c)과 R9-3(R9-3a · b)만 부분이 다른 분류라 나눔(19줄 → 22칸).

| 분류 | 수 | 줄 |
|---|---|---|
| A | 4 | R5-1, R5-2, R7-1a, R9-1 |
| B | 4 | R3-1, R4-1, R7-1b, R9-3b |
| C | 11 | R3-2, R3-3, R7-1c, R7-2, R7-3, R8-1, R9-2, R9-5, R10-1, R11-1, R11-2 |
| D | 3 | R6-1, R9-3a, R9-4 |

## D — 기존 코드와 어긋남
1. R6-1(연구소 스타트면 거리를 올려 확장, 3–4R 의회, 가이아 3점 기본 타일, 5연방): `FACTION_TRACKS['Moweyds'] = ('science', 'ai')`(7308줄)가 오프닝과 상관없이 고정이고, `GUIDE_FACTION_PARTS['Moweyds'] = {'track_set'}`(235줄)의 `track_set_scores`(3074줄)가 1–5R 연구 후보 중 과학 · 인공지능 밖의 항법 연구를 과학 · 인공지능 쪽과 **맞바꿈** — 연구소 스타트의 「거리 올리기」와 반대(`prune_tracks`의 「항법 2 미만 허용」(7355줄)은 기본 타일 가지치기만 풂). → 1R에 의회가 없고 연구소를 지은 판(연구소 오프닝, 봇 해석)은 트랙을 ('navigation', 'science', 'ai')로, 의회 스타트는 지금처럼 ('science', 'ai')(R4-1, B). 장치는 `TRACK_BY_OPENING`(3305줄, 아이타) 모양. 3–4R 의회 시기는 `BUILDING_DUE`(3768줄)에 모웨이드 없음 그대로 탐색에; 가이아 3점(8)은 `PRUNE_TILE_TABLE` good에 이미 있음(B 성격).
2. R9-3a · R9-4(8토큰 시작 + 1R 의회 1토큰 수입 덕에 1R 인공물이 좋은 경우가 많음, 트와일라잇 인공물 각을 봄): `artifact_tokens_scores`(6363줄)의 `ARTIFACT_TOKEN_FLOOR = 4`(6360줄, MJ01-09, ships_menu1_all 팔)가 인공물 뒤 4토큰 미만이면 막음 — 8토큰 시작에서 6을 버리면 2가 남아 1R 인공물이 **항상** 막힘. 사용자 규칙 「그릇에 항상 2토큰 이상」(12-04, `KEEP_TOKENS = 2` 8238줄)과 ships-common R9-1 「다음 라운드에 3토큰 이상 남길 수 있을 때만」은 이 경우를 허용. → 모웨이드만 바닥을 2로 낮추되, 인공물 뒤 그릇 토큰 + 다음 수입 토큰(의회 1 등) ≥ 3일 때만(봇 해석). 어느 인공물을 고를지(연방 행동 · 3지식1QIC · 5돈2광석 · 3돈3광석 · 1광석1지식 수입)는 탐색.

## A — 새 코드 후보 (스위치 `moweyds_rules`)
1. 고급 타일 순서(R5-1 · R5-2): 앞 연구소 패스당 3점(7) · 연방 패스당 3점(11) · 행성 유형 패스당 1점(19)(engine.rs `advanced_tech_tile_pass_bonus` 3479줄로 확인). 1–2R(「2R 안에 먹을 수 있다면」의 봇 해석)에는 행동형 1QIC+5돈(22)을 맨 앞, 3광석(21) · 3지식(20)을 7 · 11 다음에 둠(engine.rs 3268줄로 확인); 3R부터 행동형은 특별 순서 없음. 훅은 `nevlas_rules` `LEAD_ADVANCED`(31줄) 모양(`bescods_rules._order_variants`). cut_bad 번호와 겹치지 않음. 「수입 기본 타일은 당연히 좋다」는 B(`PRUNE_TILE_TABLE` good (2, 3, 5), 7384줄).
2. 기술연방 토큰 1순위(R7-1a): 연방을 만들 때 고를 수 있는 토큰에 기술 타일 선택 토큰(엔진 12, `TECH_FEDERATION_TOKEN` 1176줄)이 있으면 그 토큰의 `FormFederation`을 같은 연방(헥스 · 위성 같음) 후보 중 맨 앞으로. 훅은 하드쉬 할라 `fed_token_scores`(4850줄, 같은 연방 묶음 안에서 맞바꿈) 모양. 지금 12번은 `tech_federation_reachable`(1186줄)에서 오프닝 판단에만 쓰임.
3. 함선 3QIC 행동(R9-1): 1–3R에는 리벨리온 기술 타일 행동(`RebellionGainTechTile`)을 다른 함선 3QIC 행동(`TFMarsTechBonus` · `EclipsePlanetTypeBonus` · `TwilightReplayFederationToken`) 앞으로, 4R부터는 리벨리온을 그 셋 뒤로(「4R 이후」를 4R 포함으로 읽음, 봇 해석). 함선끼리의 앞뒤만 바꾸고 QIC를 쓸지 자체는 탐색. TF Mars · 이클립스 · 트와일라잇 사이 순서(「좋은 연방 전제」 등)는 탐색에.

## B — 이미 있는 코드
- R3-1 · R7-1b: `TECH_FEDERATION_OPENINGS['Moweyds']`(1182줄)가 기술연방이 닿을 때(`tech_federation_reachable`) 의회 오프닝 `'1PI+1TS'` · `'1PI+1TS+1M'` · `'1PI+1RL'` · `'1PI+2M'`을 앞, 아니면 `LOST_FLEET_OPENINGS['Moweyds']`(1392줄) 연구소 오프닝 앞(`ALL_FACTION_PARTS` `opening_res` 307줄). R3-1의 1R 수순(TF Mars 가이아 → 의회 → 링 → 연방)은 탐색.
- R4-1: `FACTION_TRACKS['Moweyds'] = ('science', 'ai')`(7308줄) + `track_set`(235줄) — 의회 스타트의 지식(과학) · 인공지능.
- R9-3b: `booster_tier_value`(6850줄)의 광석+2토큰 부스터(2, `POWER_TOKEN_BOOSTER` 6677줄)에 트와일라잇이 사거리 안이면 `TOKENS_TWILIGHT` 가산(6884줄). 3파워 2토큰 파워 행동 · 4지식 가이아 트랙은 탐색.

## C — 코드 안 함
선의회 1R 일반론(R3-2 — 조건 없는 「의회로 강한 1R」은 R7-1 조건(기술연방)이 B로 이미 걸림; 시작 자원 수치는 엔진 값), TF Mars 1R 운용(R3-3 — 1R 수순 · 행성 선택, 탐색; 즉시 포밍은 토큰을 가이아 구역에 보내지 않아 사용자 규칙과 충돌 없음), 연방 목표 · 라운드별 계획(R7-2 — 연방 수는 탐색, `FED_PROGRESS_GOAL` 3은 PPO 관문), 의회 링 놓기(R7-3 — 엔진 규칙, 어디 놓을지는 탐색), 선의회 자원 마련(R8-1 — 탐색; 14원+2파워는 파워→크레딧이라 사용자 규칙과 맞음), 1R 리벨리온 2지식 행동과 트랙 연결(R9-2 — 1R 수순, 탐색), 종족 선택 조건(R9-5 — 교사는 종족을 고르지 않음), 미션 · 최종 점수(R10-1), 운영 일반론(R11-1), 빠른 패스(R11-2 — 패스 시점은 탐색).
- R7-1c(기술연방 다음 4점4지식(10) → 4점1QIC2광석(11) → 8점8원(8) 고정 순서): 사용자 결정 「연방 토큰은 고정 선호 없이 앞의 계획으로 고름」(12-01)과 어긋나 C(사용자 규칙 우선). 토큰 번호는 engine.rs `federation_token_kind`(4531줄)로 확인.

## 한계
- cut_bad 충돌 없음: 이 분류표가 앞세운 고급 타일(7 · 11 · 19 · 22 · 21 · 20)은 `BAD_ADVANCED = {1, 5, 6, 9, 12, 15, 16}`(teacher_patches.py 7822줄)에 없음.
- 코드 대조는 teacher_patches.py · booster_prefs.py · nevlas_rules.py, grep 기준; `track_set` · `opening_res` · `artifact_tokens`가 어느 팩토리 팔에서 켜지는지는 주석(GUIDE / ships_menu1_all)만 봄. `booster_prefs.py`에 모웨이드 줄 없음.
- D-1 「연구소 스타트」 판정, D-2 「다음 수입 토큰 ≥ 3」, A-1 「2R 안」, A-3 「4R 이후」는 봇 해석.
- 함선 3QIC 행동 이름은 engine.rs `GameAction`(388–409줄)에서 읽음; 각 행동의 QIC 비용은 확인 안 함.
- 출처는 대부분 SHMW · MW(sheden 모웨이드 글) 한 갈래, 신뢰도 중. R3-1 · R7-2의 파워값 산식은 원문이 모호(규칙 문서 한계 그대로).
