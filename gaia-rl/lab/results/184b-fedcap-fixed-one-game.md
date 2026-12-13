# 184b-fedcap-fixed-one-game — 완료

사용자(2026-12-13 「ㄱ. 게임 다시 돌려」, HANDOFF E692): 184 재실행 — 같은 시드 quartet-c-79300, 같은 스펙(teacher-current-allrules-advlead-cmp4-cap60-p2), 1판 6R, 비교 4 · 60초, 관찰 · 판정 없음. 바뀐 것: 1cd8af0 — fed_sat5가 federation-N 목표가 읽는 기억 점수(_fed_scores)도 막고, round_queue · fed_queue 고정 전에 먼저 걸림(184 엠바스 R3 위성 6 · 제노스 R3 위성 10 누수). 읽을 것(사전 등록): ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0 ② 주 — 상한 위반 0(첫 연방 >3, 이후 >5), 좌석별 연방 수 · 위성 · 결성 라운드를 184와 나란히(184: 엠바스 1 · 하드쉬 할라 2 · 제노스 3 · 테란 2, 합 8) ③ 따로 — fed_sat5 switch_hits 결정 수, 엠바스 · 제노스 첫 연방이 늦어졌는지 · 사라졌는지. 한 판이라 일반화하지 않음. 예상 ≈15–30분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-184b-fedcap-fixed-one-game-engine/gaia_rl/__init__.py 8219ed51c05d8b9485553c1278a771d860c760c27639218f0cae42aba1ae95d4
{"game": "runs/lab-184b-fedcap-fixed-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 92, "1": 90, "2": 111, "3": 109}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 18 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 15 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 22 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 18 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 36 / 37 |

pair-000/game-0-A02 step 128 R3 seat 1 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 7VP+2pw3', 'TFMars:LF 4VP+4kn']; held ore0 credits0 knowledge8 qic0
pair-000/game-0-A02 step 136 R3 seat 2 Xenos: took Rebellion:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF 8VP+8cr']; held ore0 credits6 knowledge4 qic0
pair-000/game-0-A02 step 142 R3 seat 3 Terrans: took Eclipse:LF 8VP+8cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore1 credits0 knowledge1 qic0
pair-000/game-0-A02 step 167 R4 seat 0 Ambas: took Twilight:LF 4VP+2ore1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore10 credits0 knowledge3 qic0
pair-000/game-0-A02 step 204 R4 seat 1 HadschHallas: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'TFMars:LF 4VP+4kn']; held ore0 credits5 knowledge1 qic0
pair-000/game-0-A02 step 243 R5 seat 0 Ambas: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore2 credits2 knowledge1 qic1
pair-000/game-0-A02 step 260 R5 seat 3 Terrans: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore0 credits3 knowledge2 qic0
pair-000/game-0-A02 step 267 R5 seat 2 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore0 credits5 knowledge1 qic0
pair-000/game-0-A02 step 311 R6 seat 2 Xenos: took 7VP+2ore; passed over ['12VP', '6VP+2kn', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore1 credits17 knowledge6 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 1 seat-games: Twilight:LF 4VP+2ore1QIC 1, 8VP+1QIC 1 [1], 12VP [2], 6VP+2kn [2], 8VP+2pw [2], 7VP+6cr [2], 7VP+2ore [2]
HadschHallas    2 in 1 seat-games: 7VP+6cr 1 [1], 8VP+2pw 1 [1], 12VP [2], 6VP+2kn [2], 8VP+1QIC [2], TFMars:LF 4VP+4kn [2], 7VP+2ore [2], Rebellion:LF 7VP+2pw3 [1]
Terrans         2 in 1 seat-games: Eclipse:LF 8VP+8cr 1, 8VP+1QIC 1 [1], 12VP [2], 6VP+2kn [2], 8VP+2pw [2], 7VP+6cr [2], 7VP+2ore [2]
Xenos           3 in 1 seat-games: Rebellion:LF 7VP+2pw3 1, 7VP+6cr 1 [2], 7VP+2ore 1 [2], 12VP [3], 6VP+2kn [3], 8VP+2pw [3], 8VP+1QIC [3], TFMars:LF 4VP+4kn [2], Eclipse:LF 8VP+8cr [1]

by round
Ambas         R4: Twilight:LF 4VP+2ore1QIC 1  R5: 8VP+1QIC 1
HadschHallas  R3: 7VP+6cr 1  R4: 8VP+2pw 1
Terrans       R3: Eclipse:LF 8VP+8cr 1  R5: 8VP+1QIC 1
Xenos         R3: Rebellion:LF 7VP+2pw3 1  R5: 7VP+6cr 1  R6: 7VP+2ore 1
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
   "A_decisions": 77,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 18,
   "A_unsearched_comparisons": 2006,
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
   "B_decisions": 77,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 15,
   "B_unsearched_comparisons": 1755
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
   "B_decisions": 88,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 22,
   "B_unsearched_comparisons": 3424
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 99,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 18,
   "A_unsearched_comparisons": 2666,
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
   "A_decisions": 176,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 36,
   "A_unsearched_comparisons": 4672,
   "B_decisions": 165,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 37,
   "B_unsearched_comparisons": 5179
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

<sub>agentmaco · 커밋 11d5e4f2 · 2026-12-13T21:34:36+09:00 → 2026-12-13T21:50:00+09:00</sub>
