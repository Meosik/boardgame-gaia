# 192d-cap15-p4-seed2-one-game — 완료

사용자 12-15 「추천대로 해」(own3는 192b에 이미 켜짐, 목표 결정 10초대): 192b와 같은 스펙 · 시드 quartet-c-75715 · 엔진 GAIA_FEDERATION_SATELLITE_CAP=4,5 + GAIA_FEDERATION_ONE_ROUTE=1, 단 max_seconds 60 → 15 · parallel 2 → 4(스펙 ...-cmp4-cap15-p4.json) — 차이는 이 두 값. 1판 6R, 관찰 · 판정 없음. 읽을 것(사전 등록, 192b와 비교): ① 건강 — 완주, 오류 · 타임아웃 0, 폴백 수, 최대 결정 초(192b 34.4), 10초 넘는 결정 수(192b 9/323), 15초 상한 도달 수, p95(192b 6.1) · 결정 시간 합(192b 394초), 결정 수 ② 1–3R 충전(charge_rounds.py --games, 두 엔진 플래그 켠 채) 참고, 192b 266 · 94 · 126 · 127, 같은 판 드리프트 ±30, 192b와 갈리는 첫 결정 ③ 부작용 — 좌석별 연방 수 · 첫 연방 R3 이하 수(192b 3/4), 하드쉬 할라 의회 라운드(192b R4). 한 판이라 일반화하지 않음. 예상 ≈7–10분, 제한 1시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-192d-cap15-p4-seed2-one-game-engine/gaia_rl/__init__.py 565f77ff64290ca5573191b9e635da3f9837ca6e1ef50f8fed411feea37eca64
{"game": "runs/lab-192d-cap15-p4-seed2-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 123, "1": 67, "2": 53, "3": 72}, "failure": null}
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
Ambas           2 in 1 seat-games: Rebellion:LF 4VP+4kn 1, 12VP 1 [1], 8VP+2pw [2], 7VP+2ore [2], 8VP+1QIC [2], 6VP+2kn [2], 7VP+6cr [2], TFMars:LF 12VP [1]
HadschHallas    2 in 1 seat-games: 7VP+6cr 1 [1], 12VP 1 [1], 8VP+2pw [2], 7VP+2ore [2], 8VP+1QIC [2], 6VP+2kn [2], TFMars:LF 12VP [2], Eclipse:LF mine 3 steps [1], Twilight:LF mine any range [1]
Terrans         1 in 1 seat-games: 8VP+1QIC 1, 8VP+2pw [1], 12VP [1], Eclipse:LF mine 3 steps [1], 7VP+2ore [1], 6VP+2kn [1], 7VP+6cr [1], Twilight:LF mine any range [1]
Xenos           3 in 1 seat-games: 7VP+6cr 2 [1], TFMars:LF 12VP 1, 8VP+2pw [3], 12VP [3], 7VP+2ore [3], 8VP+1QIC [3], 6VP+2kn [3], Rebellion:LF 4VP+4kn [1]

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
   "B_unsearched_comparisons": 2093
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
   "B_unsearched_comparisons": 5249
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

<sub>agentmaco · 커밋 9ff06a4d · 2026-12-15T23:41:51+09:00 → 2026-12-15T23:46:35+09:00</sub>
