# 스페이스 자이언트 규칙 22줄 → 코드 분류 (2026-12-13, 게임 없음 · 코드 수정 없음)

원본: `rules/spacegiants.md`(결정 질문 0 — 맥락으로 `rules/lf-common.md` · `rules/ships-common.md`). 대조한 코드: `gaia-rl/tools/teacher_patches.py`, `gaia-rl/tools/booster_prefs.py`(모양 비교: `nevlas_rules.py` · `bescods_rules.py`), 엔진 번호는 `gaia-engine/src/rules/engine.rs`. 방식은 네블라 · 테란 분류와 같다.
분류: **A** 막기·순서 규칙으로 새로 넣을 것(스위치 `spacegiants_rules`) · **B** 이미 비슷한 코드가 있음 · **C** 교사 탐색·맵 판단·지표에 맡김 · **D** 기존 코드와 어긋남.
R3-1 · R7-3만 부분이 다른 분류라 R3-1a · R3-1b, R7-3a · R7-3b로 나눔(22줄 → 24칸).

| 분류 | 수 | 줄 |
|---|---|---|
| A | 5 | R3-1b, R5-1, R5-2, R9-1, R11-2 |
| B | 5 | R2-1, R3-1a, R6-1, R6-2, R7-1 |
| C | 12 | R3-2, R3-3, R3-4, R7-2, R7-3a, R8-1, R9-2, R9-3, R10-1, R10-2, R11-1, R11-3 |
| D | 2 | R4-1, R7-3b |

## D — 기존 코드와 어긋남
1. R4-1 · R7-3b(무료 2단계를 넘는 확장은 테라포밍 트랙을 올리거나 가이아포밍; 지식 뒤 테라포밍 트랙을 빠르게 올려 2연방 시점에 테라포밍 꼭대기 연방): mj01 팔의 `MJ_TRACK_CAPS['SpaceGiants'] = {'terraforming': 0}`(teacher_patches.py 3160줄)과 `MJ_FACTION_TRACKS['SpaceGiants'] = ('navigation', 'gaia')`(3165줄)가 **테라포밍을 6R 전까지 0으로 묶음**(MJ01-13 「무료 2단계로 충분」). 기본 표 `FACTION_TRACKS['SpaceGiants'] = ('navigation', 'terraforming')`(7309줄)은 규칙과 맞음. → `spacegiants_rules`가 켜지면 mj01의 테라포밍 상한 0을 풀고 트랙 목록을 ('navigation', 'terraforming', 'gaia')로(가이아는 R4-1 「또는 가이아포밍」 · 파워 4/4 시작, 봇 해석으로 셋째). 테라포밍 꼭대기(5단계) 경주는 `_race`(4748줄) 판정에 맡기고 순서만 바꿈.

## A — 새 코드 후보 (스위치 `spacegiants_rules`)
1. 1R 리벨리온 기술 타일(R3-1b): 1R에 리벨리온 3QIC 기술 타일 행동(`RebellionGainTechTile`, 엔진 `REBELLION_GAIN_TECH_TILE_QIC_COST` 3)이 합법이면 다른 수보다 앞(순서만). 「가능하면」은 `rebellion_reachable`(3696줄)과 같은 사실 판정 + 지금 QIC 3개 이상(봇 해석). QIC를 채우는 길(R6-2 원문 「2지식→2원1QIC」)은 새로 걸지 않고 탐색에 맡김 — 자유 변환이면 사용자 규칙 11-26의 「행동을 여는 변환」 예외에 해당.
2. 고급 타일(R5-1 · R5-2): 앞 패스 행성유형당 1점(19) · 연구소당 3점(7) · 연방당 3점(11) · 테라포밍 단계 2점(17), 1–2R(3R까지)에는 1QIC5돈 행동(22) · 3지식 행동(20) · 3광석 행동(21)을 같은 앞 줄에 넣고 4R부터는 그 셋을 뒤로. 소행성당 2점(14)은 이클립스를 탐사했을 때만 cut_bad가 풀리므로(7847줄) 그때만 앞 줄 끝(봇 해석). 훅은 `nevlas_rules` `LEAD_ADVANCED` · `AVOID_ADVANCED`(31–32줄) 모양(`bescods_rules._order_variants`). 지금 `GOOD_ADVANCED`(3313줄)는 19가 없고 과학 순서 판정에만 쓰임.
3. 이클립스 행동(R9-1): 이클립스를 탐사했으면 (ㄱ) 연구 올리기 행동(3파워2지식, `EclipseResearchBoost`, 행동 칸 8 = `ECLIPSE_RESEARCH_ACTION` 3489줄)을 라운드마다 계획 트랙(D-1 목록)에서 합법이면 앞 — 지금 이 행동을 앞세우는 코드는 발타크 가이아 4 비용 계산(3614줄)뿐; (ㄴ) 행성유형 점수 행동(2QIC, `EclipsePlanetTypeBonus`, 행동 칸 7)을 5–6R에 합법이면 앞(「후반」은 5R부터, 봇 해석). 파워 3은 그릇 2토큰 남김(`KEEP_TOKENS`) 안에서만.
4. 고유 2테라 광산(R11-2): 라운드마다 의회 능력 광산(`SpaceGiantsBuildMine`, 라운드당 1회)을 아직 안 썼고 합법 칸이 있으면 패스 막기(쓰고 나서 패스). 광석을 더 내 3단계로 가는 경우와 가이아 행성(2QIC)은 탐색에 맡김.

## B — 이미 있는 코드
- R2-1: `booster_tier`의 2돈+QIC 부스터(9)는 리벨리온이 셋업 사거리 안이면 `QIC_REBELLION` 2.0 가산(6681 · 6873줄), 사거리+3 부스터(8)는 함선 탐사를 +3 대상으로 셈(6644–6646줄 주석). 선턴 여부는 읽지 않음.
- R3-1a · R7-1: `LOST_FLEET_OPENINGS['SpaceGiants'] = ('1PI+1TS+2M', '1PI+1RL+1M', '1PI+4M', '1PI+1RL+2M')`(1393줄) — 의회 오프닝만, 의회+교역소+광산 2개가 맨 앞.
- R6-1: 고급 타일 경주 판정 `_rival_ready`(4721줄)가 스페이스 자이언트 의회 타일(4743줄, `pi_ability_used`)을 기술 타일 경로로 셈(상대 쪽 판정), 자기 쪽은 의회 오프닝만 두는 `LOST_FLEET_OPENINGS`(1393줄)와 엔진 `SpaceGiantsGainTechTile` 후보로 탐색이 평가.
- R6-2: `PRUNE_TILE_TABLE['SpaceGiants'] = {'good': (11, 2, 5, 3), 'avoid': (8,)}`(7382줄) — 2테라 무료 광산 타일(11) · 수입 타일(광석+파워 2, 지식+돈 5, 4돈 3); 1광석3지식(13)은 `PRUNE_TILE_COMMON`(7387줄). 타일 트랙 「항법이나 가이아 한 칸」은 D-1 트랙 목록으로.

## C — 코드 안 함
맵 · 1R 수순(R3-2 리벨리온 옆 행성 진입, R3-3 4땅 「가능하다면」), 일반론(R3-4, R8-1, R11-1, R11-3 — 의회 수입 수치는 룰북 글에 없음), 연방 시기(R7-2 — 고급 연방 토큰 가치 판단은 탐색), 연방 세부(R7-3a — 행성 6개 · 새 행성유형 · 최대 3연방 · 1연방 시점 고급 타일; `FED_PROGRESS_GOAL` 3은 PPO 관문이라 상한 아님), 함선 선택(R9-3 TF마스 즉포 · 2QIC 행동), 견제 · 미션(R10-1, R10-2).
- R3-4 · R9-2(8토큰 시작 → 초반 인공물 · 트와일라잇 인공물 빌드): 인공물은 토큰 6개를 버림 — 사용자 규칙 「그릇에 항상 2토큰 이상」(12-04)과 `artifact_tokens`(`ARTIFACT_TOKEN_FLOOR` 4, 6360줄)가 이미 거름. 그 위의 선택은 탐색(사용자 규칙 우선).

## 한계
- **cut_bad 충돌(사용자 결정 대기, Q-cutbad-1)**: `BAD_ADVANCED = {1, 5, 6, 9, 12, 15, 16}`(teacher_patches.py 7822줄, 사용자 11-30 「그대로 빼자」)가 모든 종족에서 이 고급 타일들을 막는다. 이 분류표가 앞세운 고급 타일 중 이 번호(모서리 · 딥스페이스 섹터당 2점 15 — R5-1 한계 「훌륭하나 견제당하기 쉬움」)는 사용자가 어느 결정이 우선인지 정하기 전까지 cut_bad를 유지하고 순서 규칙에서 빠진다(구현 때 종족별 해제 없음).
- 코드 대조는 teacher_patches.py · booster_prefs.py, grep 기준; mj01 · `track_set`(236줄)이 어느 팩토리에서 켜지는지는 확인 안 함 — D-1은 mj01 팔에서만 어긋남.
- A-1 「QIC 3개」, A-2 14번 조건 · 「3R까지」, A-3 「후반 = 5R부터」, D-1 가이아 셋째 자리는 봇 해석.
- 고급 타일 번호는 engine.rs `advanced_tech_tile_pass_bonus`(3479줄: 7 · 11 · 14 · 15 · 19) · `advanced_tech_tile_event_vp_per_unit`(3410줄: 17) · `advanced_tech_tile_special_action_effect`(3268줄: 20 · 21 · 22)로 확인; 함선 행동 칸 7 · 8은 engine.rs 7110–7115줄. 기본 타일 번호는 `PRUNE_TILE_TABLE` 주석(7362줄). R7-1의 「1광석1파워 타일」은 광석+파워 수입(2)으로 읽음.
- 신뢰도는 R11-2(상) · R8-1(하) 말고 모두 중, 출처 대부분 SHSG(sheden 스페이스 자이언트 글) 한 곳.
