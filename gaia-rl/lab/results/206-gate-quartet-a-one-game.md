# 206-gate-quartet-a-one-game — 완료

206(HANDOFF E885 뒤, 사용자 「해」, 코덱스 토론 1/1 · 2/2): PPO 관문(E876 모든 종족 연방 3개 이상) 선별 측정 첫 판 — 관찰, A/B 아님, 판정 없음. 기준 교사 199 스펙, quartet-a(파이락 · 하이브 · 란티다 · 네블라) 고정 시드 quartet-a-2470 × 1판, 6R 완주, 비교 4. 집계 = 결정 기록의 실제 FormFederation 횟수(federation_token_counts.py --list, 종족별); 의회 · 연구 5단계로 받은 토큰은 결성이 아니라 세지 않음. 한 판 결과로 관문 통과를 판정하지 않고 3개 미만 종족만 고른다(시드 · 좌석 기준 미정). 다음 판은 결과 검토 뒤 quartet-b → c → d → e 한 판씩. 건강: 완주 1/1, 오류 · 폴백 0. 예상 ≈5분(200–204 6R 한 판 2.4–4.8분).

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.11s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-206-gate-quartet-a-one-game-engine/gaia_rl/__init__.py aa1fb466a8b896c4e9589232fe59b9f425dcb3dd834561537c602ef03749025c
{"game": "runs/lab-206-gate-quartet-a-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 103, "1": 91, "2": 48, "3": 102}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Firaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 24 |
| Ivits | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 20 / 0 |
| Lantids | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 18 |
| Nevlas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 16 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 36 / 42 |

pair-000/game-0-A02 step 69 R2 seat 0 Ivits: took 7VP+2ore; passed over ['12VP', '6VP+2kn', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF 7VP+2pw3']; held ore5 credits14 knowledge2 qic2
pair-000/game-0-A02 step 98 R3 seat 1 Firaks: took Eclipse:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Twilight:LF mine 3 steps']; held ore4 credits2 knowledge3 qic0
pair-000/game-0-A02 step 163 R4 seat 3 Lantids: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF mine any range']; held ore4 credits2 knowledge3 qic0
pair-000/game-0-A02 step 198 R5 seat 0 Ivits: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw']; held ore6 credits1 knowledge3 qic8
pair-000/game-0-A02 step 238 R6 seat 3 Lantids: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore8 credits24 knowledge1 qic5
pair-000/game-0-A02 step 242 R6 seat 0 Ivits: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Twilight:LF mine 3 steps']; held ore2 credits15 knowledge9 qic5
pair-000/game-0-A02 step 291 R6 seat 2 Nevlas: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Twilight:LF mine 3 steps']; held ore1 credits9 knowledge0 qic0
pair-000/game-0-A02 step 292 R6 seat 1 Firaks: took 7VP+6cr; passed over ['6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF mine any range', 'Twilight:LF mine 3 steps']; held ore2 credits2 knowledge0 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Firaks          2 in 1 seat-games: Eclipse:LF 7VP+2pw3 1, 7VP+6cr 1 [1], 8VP+2pw [2], 7VP+2ore [2], 6VP+2kn [2], 8VP+1QIC [2], Twilight:LF mine 3 steps [2], 12VP [1], Rebellion:LF mine any range [1]
Ivits           3 in 1 seat-games: 7VP+2ore 1 [2], 7VP+6cr 1 [2], 12VP 1 [2], 8VP+2pw [3], 6VP+2kn [3], 8VP+1QIC [3], Eclipse:LF 7VP+2pw3 [1], Twilight:LF mine 3 steps [1]
Lantids         2 in 1 seat-games: 7VP+6cr 1 [1], 12VP 1 [1], 8VP+2pw [2], 7VP+2ore [2], 6VP+2kn [2], 8VP+1QIC [2], Rebellion:LF mine any range [1]
Nevlas          1 in 1 seat-games: 12VP 1, 7VP+6cr [1], 8VP+2pw [1], 7VP+2ore [1], 6VP+2kn [1], 8VP+1QIC [1], Twilight:LF mine 3 steps [1]

by round
Firaks        R3: Eclipse:LF 7VP+2pw3 1  R6: 7VP+6cr 1
Ivits         R2: 7VP+2ore 1  R5: 7VP+6cr 1  R6: 12VP 1
Lantids       R4: 7VP+6cr 1  R6: 12VP 1
Nevlas        R6: 12VP 1
```

지표

```json
{
 "factions": {
  "Firaks": {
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
   "B_unsearched_decisions": 24,
   "B_unsearched_comparisons": 2538
  },
  "Ivits": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 98,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 20,
   "A_unsearched_comparisons": 3539,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Lantids": {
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
   "B_decisions": 67,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 18,
   "B_unsearched_comparisons": 3470
  },
  "Nevlas": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 56,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 1474,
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
   "A_decisions": 154,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 36,
   "A_unsearched_comparisons": 5013,
   "B_decisions": 145,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 42,
   "B_unsearched_comparisons": 6008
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

<sub>agentmaco · 커밋 dfc8feec · 2026-12-30T21:38:17+09:00 → 2026-12-30T21:42:51+09:00</sub>
