# 210-gate-quartet-e-one-game — 완료

210(HANDOFF E893 뒤, 토론 1/1 뒤 코덱스 이상 없음 ⏩): PPO 관문(E876 모든 종족 연방 3개 이상) 선별 측정 다섯째 판 — 관찰, A/B 아님, 판정 없음. 206–209와 같은 스펙 · 집계 · 유효 조건. 기준 교사 199 스펙, quartet-e 고정 시드 quartet-e-2697(088 목록의 quartet-e 첫 시드, 209와 같은 고르기) × 1판, 6R 완주, 비교 4. 집계 = 결정 기록의 실제 FormFederation 횟수(federation_token_counts.py --list, 종족별); 의회 · 연구 5단계로 받은 토큰은 세지 않음. 한 판으로 관문 판정하지 않고 3개 미만 종족만 고른다. 건강: 완주 1/1, 오류 · 폴백 0, federation_token_counts 출력에 'skipped … games that no longer replay' 줄 없음, 종족별 집계 4행(네 종족 모두 'in 1 seat-games'); 하나라도 어기면 집계 무효. 다음은 결과 검토 뒤 다섯 판 묶음 셈(federation_chances 연방 순번 분리 옵션 먼저, E893 (ㄴ)). 예상 ≈5분(206 4.6분 · 207 3.5분 · 208 6.3분 · 209 2.9분).

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-210-gate-quartet-e-one-game-engine/gaia_rl/__init__.py aa1fb466a8b896c4e9589232fe59b9f425dcb3dd834561537c602ef03749025c
{"game": "runs/lab-210-gate-quartet-e-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 134, "1": 91, "2": 103, "3": 76}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Darkanians | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 20 |
| SpaceGiants | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 19 / 0 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 21 / 0 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 21 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 40 / 41 |

pair-000/game-0-A02 step 101 R3 seat 3 Xenos: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'TFMars:LF mine any range']; held ore3 credits6 knowledge3 qic1
pair-000/game-0-A02 step 111 R3 seat 1 Darkanians: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Eclipse:LF 4VP+2ore1QIC']; held ore5 credits5 knowledge4 qic1
pair-000/game-0-A02 step 130 R3 seat 2 SpaceGiants: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore0 credits4 knowledge3 qic0
pair-000/game-0-A02 step 192 R5 seat 0 Terrans: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Eclipse:LF 4VP+2ore1QIC', 'Rebellion:LF mine 3 steps', 'Twilight:LF 4VP+4kn']; held ore0 credits0 knowledge1 qic2
pair-000/game-0-A02 step 237 R6 seat 3 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+2pw', 'TFMars:LF mine any range']; held ore6 credits3 knowledge4 qic0
pair-000/game-0-A02 step 249 R6 seat 3 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+2pw', 'TFMars:LF mine any range']; held ore4 credits6 knowledge4 qic0
pair-000/game-0-A02 step 252 R6 seat 2 SpaceGiants: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '8VP+2pw']; held ore1 credits16 knowledge3 qic1
pair-000/game-0-A02 step 278 R6 seat 1 Darkanians: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '8VP+2pw', 'Eclipse:LF 4VP+2ore1QIC', 'Twilight:LF 4VP+4kn']; held ore2 credits0 knowledge1 qic1
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Darkanians      2 in 1 seat-games: 8VP+1QIC 1, 12VP 1 [1], 7VP+2ore [2], 8VP+2pw [2], 6VP+2kn [2], Eclipse:LF 4VP+2ore1QIC [2], 7VP+6cr [1], Twilight:LF 4VP+4kn [1]
SpaceGiants     2 in 1 seat-games: 8VP+1QIC 1, 12VP 1 [1], 7VP+2ore [2], 8VP+2pw [2], 6VP+2kn [2], 7VP+6cr [1]
Terrans         1 in 1 seat-games: 8VP+1QIC 1, Rebellion:LF mine 3 steps [1], 7VP+2ore [1], 7VP+6cr [1], Twilight:LF 4VP+4kn [1], 8VP+2pw [1], 12VP [1], 6VP+2kn [1], Eclipse:LF 4VP+2ore1QIC [1]
Xenos           3 in 1 seat-games: 7VP+6cr 2 [1], 8VP+2pw 1 [2], 7VP+2ore [3], TFMars:LF mine any range [3], 12VP [3], 6VP+2kn [3], 8VP+1QIC [1]

by round
Darkanians    R3: 8VP+1QIC 1  R6: 12VP 1
SpaceGiants   R3: 8VP+1QIC 1  R6: 12VP 1
Terrans       R5: 8VP+1QIC 1
Xenos         R3: 8VP+2pw 1  R6: 7VP+6cr 2
```

지표

```json
{
 "factions": {
  "Darkanians": {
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
   "B_decisions": 80,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 20,
   "B_unsearched_comparisons": 1642
  },
  "SpaceGiants": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 70,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 19,
   "A_unsearched_comparisons": 1583,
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
   "A_decisions": 61,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 21,
   "A_unsearched_comparisons": 2306,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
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
   "B_decisions": 80,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 21,
   "B_unsearched_comparisons": 2667
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 131,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 40,
   "A_unsearched_comparisons": 3889,
   "B_decisions": 160,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 41,
   "B_unsearched_comparisons": 4309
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

<sub>agentmaco · 커밋 05716a20 · 2026-12-30T22:50:59+09:00 → 2026-12-30T22:55:58+09:00</sub>
