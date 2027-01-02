# 228-fedup-followup-quartet-c-one-game — 완료

228(E926 ⏩, 코덱스 이상 없음 + 메모 1 반영): E926 고침(QIC→광석 후속 증명 · 변환 목적 점수가 fed_up이 막는 업그레이드를 목표로 못 삼음, 78e18fa) 실제 판 확인 — 관찰, A/B 아님. 208과 같은 스펙(teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4) · 같은 시드 quartet-c-60 × 1판, 6R 완주, 비교 4, 같은 엔진 환경 변수. 집계 둘: federation_token_counts --list(종족별 실제 FormFederation), tools/fedup_violations.py(연방 안 업그레이드를 non_lab = 교역소→연구소 아닌 것 · over_cap = 좌석별 연방 안 교역소→연구소 3번째 이상 · outside = 연방 밖 업그레이드 후보가 있는데 연방 안 교역소→연구소, 코덱스 메모 1)를 228과 208 두 판에 같은 환경으로. 판정(사전 등록): 건강 = 완주 1/1, 오류 · 폴백 0, federation_token_counts에 'skipped … no longer replay' 없음 · 4종족 'in 1 seat-games', fedup_violations에 'replay diverged' 없음(인덱스 밖 · 기록된 chosen.action과 다른 수 · 판 0개 모두 그 줄을 냄, 토론 1/1 메모 2; 하나라도 어기면 집계 무효). 228 TOTAL violations 0 → 「E926 고침 뒤 fed_up 누수 없음」; non_lab · over_cap · outside 중 어느 것이든 > 0 → 세 가지 모두 `_fed_up_out`이 막는 수이므로(teacher_patches.py `_fed_up_out`) 기존 누수로 단정하지 않고 그 결정을 explain해 QIC 후속 경로(E926 범위)인지 다른 경로인지 가림(토론 1/1 지적 1). 208 판 수치는 고치기 전 참고(결정 94 하드쉬 할라 아카데미 non_lab 1 예상). 연방 결성 수 208 대비(하드쉬 할라 2 · 제노스 2 · 엠바스 1 · 테란 1)는 참고, 판정 아님(한 판). 예상 ≈10분(208 6.3분 + 재생 2회), 제한 1시간.

종료 코드 0

```
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 23 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 23 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 43 / 46 |

pair-000/game-0-A02 step 66 R1 seat 0 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF 7VP+2pw3', 'Rebellion:LF 4VP+2ore1QIC']; held ore0 credits0 knowledge0 qic0
pair-000/game-0-A02 step 153 R4 seat 2 Ambas: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore3 credits5 knowledge5 qic1
pair-000/game-0-A02 step 155 R4 seat 0 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF 7VP+2pw3', 'Rebellion:LF 4VP+2ore1QIC', 'Twilight:LF mine 3 steps']; held ore10 credits7 knowledge3 qic1
pair-000/game-0-A02 step 184 R4 seat 3 Terrans: took Eclipse:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 4VP+2ore1QIC', 'TFMars:LF mine any range']; held ore2 credits0 knowledge2 qic0
pair-000/game-0-A02 step 238 R5 seat 0 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 4VP+2ore1QIC']; held ore5 credits0 knowledge5 qic0
pair-000/game-0-A02 step 274 R6 seat 1 Xenos: took Rebellion:LF 4VP+2ore1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Twilight:LF mine 3 steps']; held ore2 credits22 knowledge8 qic0
pair-000/game-0-A02 step 280 R6 seat 1 Xenos: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Twilight:LF mine 3 steps']; held ore4 credits22 knowledge8 qic1
pair-000/game-0-A02 step 283 R6 seat 2 Ambas: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw']; held ore2 credits1 knowledge1 qic0
pair-000/game-0-A02 step 308 R6 seat 3 Terrans: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF mine any range']; held ore1 credits0 knowledge1 qic1
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 1 seat-games: 8VP+1QIC 1 [1], 12VP 1 [1], 7VP+2ore [2], 6VP+2kn [2], 8VP+2pw [2], 7VP+6cr [1]
HadschHallas    3 in 1 seat-games: 7VP+6cr 3, Rebellion:LF 4VP+2ore1QIC [3], 7VP+2ore [3], 8VP+1QIC [3], 6VP+2kn [3], 12VP [3], 8VP+2pw [3], Eclipse:LF 7VP+2pw3 [2], Twilight:LF mine 3 steps [1]
Terrans         2 in 1 seat-games: Eclipse:LF 7VP+2pw3 1, 12VP 1 [1], 7VP+2ore [2], TFMars:LF mine any range [2], 8VP+1QIC [2], 6VP+2kn [2], 8VP+2pw [2], Rebellion:LF 4VP+2ore1QIC [1], 7VP+6cr [1]
Xenos           2 in 1 seat-games: Rebellion:LF 4VP+2ore1QIC 1, 12VP 1 [1], 7VP+2ore [2], Twilight:LF mine 3 steps [2], 8VP+1QIC [2], 6VP+2kn [2], 8VP+2pw [2]

by round
Ambas         R4: 8VP+1QIC 1  R6: 12VP 1
HadschHallas  R1: 7VP+6cr 1  R4: 7VP+6cr 1  R5: 7VP+6cr 1
Terrans       R4: Eclipse:LF 7VP+2pw3 1  R6: 12VP 1
Xenos         R6: 12VP 1, Rebellion:LF 4VP+2ore1QIC 1
== fedup_violations 228
pair-000/game-0-A02 step 74 R2 s0 HadschHallas lab_ok {"type":"TwilightFreeResearchLab","coord":"1,-2","tech_tile_choice":{"kind":"LostFleetAdvanced","cov
pair-000/game-0-A02 step 192 R5 s3 Terrans lab_ok {"type":"Upgrade","coord":"-1,-1","to":"ResearchLab","tech_tile_choice":{"kind":"Standard","tile":8,
pair-000/game-0-A02 step 242 R5 s0 HadschHallas lab_ok {"type":"Upgrade","coord":"-6,0","to":"ResearchLab","tech_tile_choice":{"kind":"Advanced","track":"T
faction        fed_up  non_lab  lab_ok  over_cap  outside
HadschHallas        2        0       2         0        0
Terrans             1        0       1         0        0
TOTAL violations (non_lab + over_cap + outside, a TS->RL counted once): 0
== fedup_violations 208 (before E926)
pair-000/game-0-A02 step 74 R2 s0 HadschHallas lab_ok {"type":"TwilightFreeResearchLab","coord":"1,-2","tech_tile_choice":{"kind":"LostFleetAdvanced","cov
pair-000/game-0-A02 step 94 R2 s0 HadschHallas non_lab {"type":"Upgrade","coord":"1,-2","to":{"Academy":"Science"},"tech_tile_choice":{"kind":"Standard","t
pair-000/game-0-A02 step 264 R6 s1 Xenos lab_ok {"type":"Upgrade","coord":"-4,0","to":"ResearchLab","tech_tile_choice":{"kind":"Standard","tile":6,"
faction        fed_up  non_lab  lab_ok  over_cap  outside
HadschHallas        2        1       1         0        0
Xenos               1        0       1         0        0
TOTAL violations (non_lab + over_cap + outside, a TS->RL counted once): 1
```

지표

```json
{
 "factions": {
  "Ambas": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 55,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 19,
   "A_unsearched_comparisons": 1781,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "HadschHallas": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 104,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 24,
   "A_unsearched_comparisons": 3089,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Terrans": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 0,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 0,
   "A_unsearched_comparisons": 0,
   "B_decisions": 81,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 23,
   "B_unsearched_comparisons": 2612
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 0,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 0,
   "A_unsearched_comparisons": 0,
   "B_decisions": 79,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 23,
   "B_unsearched_comparisons": 2293
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 159,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 43,
   "A_unsearched_comparisons": 4870,
   "B_decisions": 160,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 46,
   "B_unsearched_comparisons": 4905
  }
 },
 "failures": {},
 "games_planned": 1,
 "games_complete": 1,
 "pairs_complete": 0,
 "seeds_repeated": 0,
 "single": true,
 "pairs": []
}
```

<sub>agentmaco · 커밋 5024b114 · 2027-01-02T15:54:55+09:00 → 2027-01-02T16:05:38+09:00</sub>
