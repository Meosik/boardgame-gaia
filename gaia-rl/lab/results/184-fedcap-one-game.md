# 184-fedcap-one-game — 완료

사용자(2026-12-13 「3개. 최대 연방 5개로 하자 일단. 오히려 연방 수가 늘어날 수 있어」 → 관찰 한 판 「차라리 그게 나을지도」; HANDOFF E690 · E691): 관찰 1판, A/B 아님, 판정 없음. 네 좌석 모두 183과 같은 교사 스펙(teacher-current-allrules-advlead-cmp4-cap60-p2) — 이제 teacher_current에 연방 위성 상한(첫 연방 3 · 이후 5, 금지 + 계획 한도, 7dac33f · ad350b1)이 상시 들어 있음. 시드 quartet-c-79300(183 pair-005 game-0, 엠바스 R3 위성 8개 결성 판 — 재사용, 같은 판 비교용), 6R 끝까지, 비교 4 · 60초 · 2프로세스. 읽을 것(사전 등록): ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0, 결정 시간 ② 주 — 좌석별 연방 수와 각 연방의 위성 수 · 결성 라운드를 183 같은 판(엠바스 3 · 하드쉬 할라 · 제노스 · 테란)과 나란히, 상한 위반 0(첫 >3, 이후 >5) ③ 따로 — fed_sat5 switch_hits 횟수(금지가 실제로 막은 결정 수), 합법 연방이 있었는데 전부 상한 초과라 미룬 결정 수, 결성 직후 그릇 토큰 ≥2. 한 판이라 일반화하지 않음(사용자 12-13 한 판씩). 예상 ≈30–40분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-184-fedcap-one-game-engine/gaia_rl/__init__.py 8219ed51c05d8b9485553c1278a771d860c760c27639218f0cae42aba1ae95d4
{"game": "runs/lab-184-fedcap-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 82, "1": 70, "2": 123, "3": 120}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 17 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 16 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 20 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 23 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 40 / 36 |

pair-000/game-0-A02 step 125 R3 seat 0 Ambas: took Rebellion:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF 8VP+8cr']; held ore5 credits2 knowledge0 qic0
pair-000/game-0-A02 step 128 R3 seat 1 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore0 credits0 knowledge8 qic0
pair-000/game-0-A02 step 137 R3 seat 2 Xenos: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'Eclipse:LF 8VP+8cr']; held ore0 credits6 knowledge4 qic0
pair-000/game-0-A02 step 144 R3 seat 3 Terrans: took Eclipse:LF 8VP+8cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore1 credits0 knowledge1 qic0
pair-000/game-0-A02 step 222 R5 seat 1 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn', 'Twilight:LF 4VP+2ore1QIC']; held ore6 credits4 knowledge3 qic0
pair-000/game-0-A02 step 244 R5 seat 2 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore1 credits10 knowledge2 qic1
pair-000/game-0-A02 step 258 R5 seat 3 Terrans: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+2pw']; held ore1 credits12 knowledge2 qic1
pair-000/game-0-A02 step 269 R6 seat 2 Xenos: took TFMars:LF 4VP+4kn; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw']; held ore5 credits22 knowledge8 qic1
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           1 in 1 seat-games: Rebellion:LF 7VP+2pw3 1, 7VP+6cr [1], 8VP+2pw [1], 7VP+2ore [1], Eclipse:LF 8VP+8cr [1], 12VP [1], 6VP+2kn [1], 8VP+1QIC [1]
HadschHallas    2 in 1 seat-games: 7VP+6cr 2, 8VP+2pw [2], 7VP+2ore [2], TFMars:LF 4VP+4kn [2], 12VP [2], 6VP+2kn [2], 8VP+1QIC [2], Twilight:LF 4VP+2ore1QIC [1]
Terrans         2 in 1 seat-games: Eclipse:LF 8VP+8cr 1, 8VP+1QIC 1 [1], 8VP+2pw [2], 7VP+2ore [2], 12VP [2], 6VP+2kn [2], 7VP+6cr [1]
Xenos           3 in 1 seat-games: 8VP+2pw 1 [2], 7VP+6cr 1 [1], TFMars:LF 4VP+4kn 1 [1], 7VP+2ore [3], 12VP [3], 6VP+2kn [3], 8VP+1QIC [3], Eclipse:LF 8VP+8cr [1]

by round
Ambas         R3: Rebellion:LF 7VP+2pw3 1
HadschHallas  R3: 7VP+6cr 1  R5: 7VP+6cr 1
Terrans       R3: Eclipse:LF 8VP+8cr 1  R5: 8VP+1QIC 1
Xenos         R3: 8VP+2pw 1  R5: 7VP+6cr 1  R6: TFMars:LF 4VP+4kn 1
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
   "A_unsearched_decisions": 17,
   "A_unsearched_comparisons": 1726,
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
   "B_decisions": 62,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 16,
   "B_unsearched_comparisons": 1996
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
   "B_decisions": 76,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 20,
   "B_unsearched_comparisons": 3125
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 97,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 23,
   "A_unsearched_comparisons": 3604,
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
   "A_decisions": 174,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 40,
   "A_unsearched_comparisons": 5330,
   "B_decisions": 138,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 36,
   "B_unsearched_comparisons": 5121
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

<sub>agentmaco · 커밋 1ac8a5fe · 2026-12-13T21:11:06+09:00 → 2026-12-13T21:24:29+09:00</sub>
