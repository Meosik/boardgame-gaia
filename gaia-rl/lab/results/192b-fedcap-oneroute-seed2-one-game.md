# 192b-fedcap-oneroute-seed2-one-game — 완료

사용자 12-15 「ㄱ」(E743 (ㄱ)): 190c와 같은 스펙 · 같은 시드 quartet-c-75715, 단 엔진 GAIA_FEDERATION_SATELLITE_CAP=4,5 + GAIA_FEDERATION_ONE_ROUTE=1을 판 전체에서 켬(192: step 207 370 → 22.5초, 203 525 → 30초). 코드 HEAD(E741 solo_rollout · E742 fast_rollout은 스펙에 없어 꺼짐). 1판 6R, 관찰 · 판정 없음. 읽을 것(사전 등록): ① 건강 — 완주, 오류 · 타임아웃 0, 폴백(190c 6) · 최대 결정 초(190c 313), 60초 상한 결정 수(190c 49/317, lab/scratch_192_cap60.py 방식), 결정 수 ② 주 — 연방 후보 수 최대(190c 13,087), 엠바스 연방 수 · 첫 연방 라운드(190c R6 1), 좌석별 연방 수 · 첫 연방 R3 이하 수 ③ 부작용 — 소각 수(192에서 켬일 때 burn_floor 사유 0), 하드쉬 할라 의회 라운드(190c R4), 연방 합 ④ 1–3R 충전(charge_rounds.py --games) 참고, 190c와 갈리는 첫 결정. 한 판이라 일반화하지 않음. 예상 ≈60–75분, 제한 2시간.

종료 코드 0

```
   Compiling pyo3-build-config v0.23.5
   Compiling pyo3-ffi v0.23.5
   Compiling pyo3-macros-backend v0.23.5
   Compiling pyo3 v0.23.5
   Compiling pyo3-macros v0.23.5
   Compiling gaia-rl v0.1.0 (/home/sohegi/projects/gaia-lab/gaia-rl)
    Finished `release` profile [optimized] target(s) in 10.42s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-192b-fedcap-oneroute-seed2-one-game-engine/gaia_rl/__init__.py 565f77ff64290ca5573191b9e635da3f9837ca6e1ef50f8fed411feea37eca64
{"game": "runs/lab-192b-fedcap-oneroute-seed2-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 123, "1": 67, "2": 53, "3": 72}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 18 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 20 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 20 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 21 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 39 / 40 |

pair-000/game-0-A02 step 129 R3 seat 3 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore6 credits0 knowledge5 qic0
pair-000/game-0-A02 step 153 R3 seat 0 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 4VP+4kn']; held ore1 credits2 knowledge6 qic1
pair-000/game-0-A02 step 155 R3 seat 2 Ambas: took Rebellion:LF 4VP+4kn; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore0 credits4 knowledge0 qic0
pair-000/game-0-A02 step 185 R4 seat 1 Terrans: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Eclipse:LF mine 3 steps', 'Twilight:LF mine any range']; held ore2 credits2 knowledge3 qic0
pair-000/game-0-A02 step 202 R5 seat 3 HadschHallas: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF mine 3 steps', 'TFMars:LF 12VP', 'Twilight:LF mine any range']; held ore10 credits12 knowledge5 qic0
pair-000/game-0-A02 step 231 R5 seat 0 Xenos: took TFMars:LF 12VP; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore2 credits15 knowledge10 qic0
pair-000/game-0-A02 step 290 R6 seat 2 Ambas: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore1 credits1 knowledge1 qic0
pair-000/game-0-A02 step 318 R6 seat 0 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw']; held ore0 credits9 knowledge4 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 1 seat-games: Rebellion:LF 4VP+4kn 1, 12VP 1 [1], 6VP+2kn [2], 7VP+6cr [2], 8VP+2pw [2], 7VP+2ore [2], 8VP+1QIC [2], TFMars:LF 12VP [1]
HadschHallas    2 in 1 seat-games: 7VP+6cr 1 [1], 12VP 1 [1], 6VP+2kn [2], TFMars:LF 12VP [2], 8VP+2pw [2], 7VP+2ore [2], 8VP+1QIC [2], Twilight:LF mine any range [1], Eclipse:LF mine 3 steps [1]
Terrans         1 in 1 seat-games: 8VP+1QIC 1, Twilight:LF mine any range [1], Eclipse:LF mine 3 steps [1], 6VP+2kn [1], 12VP [1], 7VP+6cr [1], 8VP+2pw [1], 7VP+2ore [1]
Xenos           3 in 1 seat-games: 7VP+6cr 2 [1], TFMars:LF 12VP 1, 6VP+2kn [3], 12VP [3], 8VP+2pw [3], 7VP+2ore [3], 8VP+1QIC [3], Rebellion:LF 4VP+4kn [1]

by round
Ambas         R3: Rebellion:LF 4VP+4kn 1  R6: 12VP 1
HadschHallas  R3: 7VP+6cr 1  R5: 12VP 1
Terrans       R4: 8VP+1QIC 1
Xenos         R3: 7VP+6cr 1  R5: TFMars:LF 12VP 1  R6: 7VP+6cr 1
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
   "A_decisions": 79,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 18,
   "A_unsearched_comparisons": 1751,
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
   "B_decisions": 81,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 20,
   "B_unsearched_comparisons": 2092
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
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 20,
   "B_unsearched_comparisons": 3156
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 85,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 21,
   "A_unsearched_comparisons": 2210,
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
   "A_decisions": 164,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 39,
   "A_unsearched_comparisons": 3961,
   "B_decisions": 159,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 40,
   "B_unsearched_comparisons": 5248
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

<sub>agentmaco · 커밋 3a0b9cee · 2026-12-15T23:03:55+09:00 → 2026-12-15T23:10:44+09:00</sub>
