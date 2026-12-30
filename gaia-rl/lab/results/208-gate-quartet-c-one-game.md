# 208-gate-quartet-c-one-game — 완료

208(HANDOFF E889 뒤, 토론 2/2 정정 반영, 사용자 「해」): PPO 관문(E876 모든 종족 연방 3개 이상) 선별 측정 셋째 판 — 관찰, A/B 아님, 판정 없음. 206 · 207과 같은 스펙 · 집계 · 유효 조건. 기준 교사 199 스펙, quartet-c 고정 시드 quartet-c-60(quartet-c 첫 시드 — 083의 quartet-a-2470 · quartet-b-5187과 같은 고르기) × 1판, 6R 완주, 비교 4. 집계 = 결정 기록의 실제 FormFederation 횟수(federation_token_counts.py --list, 종족별); 의회 · 연구 5단계로 받은 토큰은 세지 않음. 한 판으로 관문 판정하지 않고 3개 미만 종족만 고른다. 건강: 완주 1/1, 오류 · 폴백 0, federation_token_counts 출력에 'skipped … games that no longer replay' 줄 없음, 종족별 집계 4행(네 종족 모두 'in 1 seat-games'); 하나라도 어기면 집계 무효. 다음 판은 결과 검토 뒤 quartet-d → e 한 판씩. 예상 ≈5분(206 4.6분 · 207 3.5분).

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-208-gate-quartet-c-one-game-engine/gaia_rl/__init__.py aa1fb466a8b896c4e9589232fe59b9f425dcb3dd834561537c602ef03749025c
{"game": "runs/lab-208-gate-quartet-c-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 136, "1": 106, "2": 65, "3": 67}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 16 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 24 / 0 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 23 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 24 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 40 / 47 |

pair-000/game-0-A02 step 66 R1 seat 0 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF 7VP+2pw3', 'Rebellion:LF 4VP+2ore1QIC']; held ore0 credits0 knowledge0 qic0
pair-000/game-0-A02 step 152 R4 seat 2 Ambas: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore4 credits5 knowledge5 qic0
pair-000/game-0-A02 step 153 R4 seat 1 Xenos: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF 7VP+2pw3', 'Rebellion:LF 4VP+2ore1QIC', 'Twilight:LF mine 3 steps']; held ore4 credits12 knowledge5 qic1
pair-000/game-0-A02 step 235 R6 seat 3 Terrans: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF 7VP+2pw3', 'Rebellion:LF 4VP+2ore1QIC', 'TFMars:LF mine any range']; held ore5 credits2 knowledge5 qic1
pair-000/game-0-A02 step 244 R6 seat 0 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF 7VP+2pw3', 'Rebellion:LF 4VP+2ore1QIC']; held ore13 credits5 knowledge6 qic2
pair-000/game-0-A02 step 254 R6 seat 1 Xenos: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF 7VP+2pw3', 'Rebellion:LF 4VP+2ore1QIC', 'Twilight:LF mine 3 steps']; held ore4 credits21 knowledge8 qic1
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           1 in 1 seat-games: 8VP+1QIC 1, 7VP+2ore [1], 6VP+2kn [1], 7VP+6cr [1], 12VP [1], 8VP+2pw [1]
HadschHallas    2 in 1 seat-games: 7VP+6cr 2, 7VP+2ore [2], Rebellion:LF 4VP+2ore1QIC [2], 6VP+2kn [2], 12VP [2], 8VP+1QIC [2], 8VP+2pw [2], Eclipse:LF 7VP+2pw3 [2]
Terrans         1 in 1 seat-games: 12VP 1, 7VP+2ore [1], Rebellion:LF 4VP+2ore1QIC [1], 6VP+2kn [1], 7VP+6cr [1], TFMars:LF mine any range [1], 8VP+1QIC [1], 8VP+2pw [1], Eclipse:LF 7VP+2pw3 [1]
Xenos           2 in 1 seat-games: 12VP 2, Twilight:LF mine 3 steps [2], 7VP+2ore [2], Rebellion:LF 4VP+2ore1QIC [2], 6VP+2kn [2], 7VP+6cr [2], 8VP+1QIC [2], 8VP+2pw [2], Eclipse:LF 7VP+2pw3 [2]

by round
Ambas         R4: 8VP+1QIC 1
HadschHallas  R1: 7VP+6cr 1  R6: 7VP+6cr 1
Terrans       R6: 12VP 1
Xenos         R4: 12VP 1  R6: 12VP 1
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
   "A_decisions": 40,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 1485,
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
   "A_decisions": 88,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 24,
   "A_unsearched_comparisons": 2495,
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
   "B_decisions": 74,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 23,
   "B_unsearched_comparisons": 2274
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
   "B_decisions": 86,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 24,
   "B_unsearched_comparisons": 2164
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 128,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 40,
   "A_unsearched_comparisons": 3980,
   "B_decisions": 160,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 47,
   "B_unsearched_comparisons": 4438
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

<sub>agentmaco · 커밋 e75ca151 · 2026-12-30T22:31:36+09:00 → 2026-12-30T22:37:53+09:00</sub>
