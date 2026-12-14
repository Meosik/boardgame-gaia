# 190b-burnfloor-hhpi-seed2-e728-one-game — 완료

사용자 12-15 「ㄱ ㄴ」(E729 → E730): 190과 같은 스펙 · 같은 시드 quartet-c-75715, 단 E728 코드(eee0160 이후: 연방 건물 업그레이드 전부 금지 — 밖 후보가 있으면 연방 안 교역소 → 연구소도 금지, hh_pi_r4 계획 쪽 연방 밖 교역소 강제). 190은 27b23bb2(옛 코드). 1판 6R, 관찰 · 판정 없음. 읽을 것(사전 등록): ① 건강 — 완주, 오류 · 타임아웃 0, 폴백(190 10) · 최대 결정 초(190 100.6) ② 주 — 하드쉬 할라 의회 라운드(190 R6 step 252), R4에 연방 밖 교역소 또는 의회가 생겼는지, 연방 안 건물 업그레이드 수(190: 하드쉬 할라 R4 1,-1 연구소) ③ 작동 — hh_pi_r4 · burn_floor switch_hits, 소각 수(190 6) ④ 부작용 — 연방 합(190 7), 첫 연방 R3 이하(190 2/4), 엠바스 연방(190 0) ⑤ 1–3R 충전(charge_rounds.py --games) 참고. 190과 R1에서 갈리는 첫 결정 위치도 본다. 한 판이라 일반화하지 않음. 예상 ≈75분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-190b-burnfloor-hhpi-seed2-e728-one-game-engine/gaia_rl/__init__.py 8219ed51c05d8b9485553c1278a771d860c760c27639218f0cae42aba1ae95d4
{"game": "runs/lab-190b-burnfloor-hhpi-seed2-e728-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 112, "1": 60, "2": 53, "3": 103}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 5 / 0 | 0 / 0 | 19 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 29 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 1 | 0 / 0 | 0 / 24 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 28 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 5 / 1 | 0 / 0 | 47 / 53 |

pair-000/game-0-A02 step 137 R3 seat 3 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore1 credits0 knowledge6 qic0
pair-000/game-0-A02 step 150 R3 seat 0 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 4VP+4kn']; held ore0 credits5 knowledge6 qic0
pair-000/game-0-A02 step 195 R4 seat 0 Xenos: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'Rebellion:LF 4VP+4kn', 'TFMars:LF 12VP']; held ore0 credits13 knowledge7 qic0
pair-000/game-0-A02 step 224 R5 seat 1 Terrans: took Rebellion:LF 4VP+4kn; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore0 credits5 knowledge3 qic1
pair-000/game-0-A02 step 239 R5 seat 3 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore0 credits0 knowledge2 qic1
pair-000/game-0-A02 step 289 R6 seat 0 Xenos: took 7VP+2ore; passed over ['12VP', '6VP+2kn', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore1 credits22 knowledge9 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           0 in 1 seat-games: 
HadschHallas    2 in 1 seat-games: 7VP+6cr 2, 8VP+2pw [2], 6VP+2kn [2], 8VP+1QIC [2], TFMars:LF 12VP [2], 12VP [2], 7VP+2ore [2]
Terrans         1 in 1 seat-games: Rebellion:LF 4VP+4kn 1, 8VP+2pw [1], 6VP+2kn [1], 8VP+1QIC [1], 12VP [1], 7VP+6cr [1], 7VP+2ore [1]
Xenos           3 in 1 seat-games: 7VP+6cr 1 [1], 8VP+2pw 1 [2], 7VP+2ore 1 [2], 6VP+2kn [3], 8VP+1QIC [3], 12VP [3], Rebellion:LF 4VP+4kn [2], TFMars:LF 12VP [2]

by round
Ambas         
HadschHallas  R3: 7VP+6cr 1  R5: 7VP+6cr 1
Terrans       R5: Rebellion:LF 4VP+4kn 1
Xenos         R3: 7VP+6cr 1  R4: 8VP+2pw 1  R6: 7VP+2ore 1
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
   "A_decisions": 63,
   "A_fallback_timeouts": 5,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 19,
   "A_unsearched_comparisons": 1920,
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
   "A_decisions": 0,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 0,
   "A_unsearched_comparisons": 0,
   "B_decisions": 76,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 29,
   "B_unsearched_comparisons": 3080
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
   "B_decisions": 78,
   "B_fallback_timeouts": 1,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 24,
   "B_unsearched_comparisons": 3742
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 92,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 28,
   "A_unsearched_comparisons": 7709,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 155,
   "A_fallback_timeouts": 5,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 47,
   "A_unsearched_comparisons": 9629,
   "B_decisions": 154,
   "B_fallback_timeouts": 1,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 53,
   "B_unsearched_comparisons": 6822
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

<sub>agentmaco · 커밋 3b477541 · 2026-12-15T01:03:57+09:00 → 2026-12-15T02:17:41+09:00</sub>
