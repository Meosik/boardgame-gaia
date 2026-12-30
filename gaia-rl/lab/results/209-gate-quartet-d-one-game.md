# 209-gate-quartet-d-one-game — 완료

209(HANDOFF E891 뒤, 토론 1/1 뒤 코덱스 이상 없음 ⏩): PPO 관문(E876 모든 종족 연방 3개 이상) 선별 측정 넷째 판 — 관찰, A/B 아님, 판정 없음. 206 · 207 · 208과 같은 스펙 · 집계 · 유효 조건. 기준 교사 199 스펙, quartet-d 고정 시드 quartet-d-2145(083에는 quartet-a–c만 있어 quartet-d가 처음 나온 088 목록의 첫 시드) × 1판, 6R 완주, 비교 4. 집계 = 결정 기록의 실제 FormFederation 횟수(federation_token_counts.py --list, 종족별); 의회 · 연구 5단계로 받은 토큰은 세지 않음. 한 판으로 관문 판정하지 않고 3개 미만 종족만 고른다. 건강: 완주 1/1, 오류 · 폴백 0, federation_token_counts 출력에 'skipped … games that no longer replay' 줄 없음, 종족별 집계 4행(네 종족 모두 'in 1 seat-games'); 하나라도 어기면 집계 무효. 다음 판은 결과 검토 뒤 quartet-e 한 판. 예상 ≈6분(206 4.6분 · 207 3.5분 · 208 6.3분).

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-209-gate-quartet-d-one-game-engine/gaia_rl/__init__.py aa1fb466a8b896c4e9589232fe59b9f425dcb3dd834561537c602ef03749025c
{"game": "runs/lab-209-gate-quartet-d-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 120, "1": 65, "2": 72, "3": 96}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Geodens | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 21 |
| Moweyds | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 19 / 0 |
| Taklons | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 17 |
| Tinkeroids | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 24 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 43 / 38 |

pair-000/game-0-A02 step 75 R2 seat 0 Tinkeroids: took 7VP+2ore; passed over ['12VP', '6VP+2kn', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore3 credits10 knowledge1 qic1
pair-000/game-0-A02 step 98 R3 seat 1 Geodens: took Rebellion:LF tech tile; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore1 credits1 knowledge4 qic0
pair-000/game-0-A02 step 113 R3 seat 2 Moweyds: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'TFMars:LF 12VP']; held ore3 credits2 knowledge2 qic2
pair-000/game-0-A02 step 185 R5 seat 3 Taklons: took TFMars:LF 12VP; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore7 credits4 knowledge1 qic1
pair-000/game-0-A02 step 217 R6 seat 0 Tinkeroids: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore3 credits6 knowledge5 qic6
pair-000/game-0-A02 step 230 R6 seat 1 Geodens: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore0 credits7 knowledge6 qic0
pair-000/game-0-A02 step 266 R6 seat 3 Taklons: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore5 credits7 knowledge0 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Geodens         2 in 1 seat-games: Rebellion:LF tech tile 1, 12VP 1 [1], 7VP+2ore [2], 8VP+2pw [2], 7VP+6cr [2], 6VP+2kn [2], 8VP+1QIC [2], TFMars:LF 12VP [1]
Moweyds         1 in 1 seat-games: 8VP+1QIC 1, TFMars:LF 12VP [1], 7VP+2ore [1], 12VP [1], 8VP+2pw [1], 7VP+6cr [1], 6VP+2kn [1]
Taklons         2 in 1 seat-games: TFMars:LF 12VP 1, 12VP 1 [1], 7VP+2ore [2], 8VP+2pw [2], 7VP+6cr [2], 6VP+2kn [2], 8VP+1QIC [2]
Tinkeroids      2 in 1 seat-games: 7VP+2ore 1 [1], 12VP 1 [1], 8VP+2pw [2], 7VP+6cr [2], 6VP+2kn [2], 8VP+1QIC [2], TFMars:LF 12VP [1]

by round
Geodens       R3: Rebellion:LF tech tile 1  R6: 12VP 1
Moweyds       R3: 8VP+1QIC 1
Taklons       R5: TFMars:LF 12VP 1  R6: 12VP 1
Tinkeroids    R2: 7VP+2ore 1  R6: 12VP 1
```

지표

```json
{
 "factions": {
  "Geodens": {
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
   "B_decisions": 73,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 21,
   "B_unsearched_comparisons": 2131
  },
  "Moweyds": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 59,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 19,
   "A_unsearched_comparisons": 1722,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Taklons": {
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
   "B_decisions": 65,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 17,
   "B_unsearched_comparisons": 1589
  },
  "Tinkeroids": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 78,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 24,
   "A_unsearched_comparisons": 2089,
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
   "A_decisions": 137,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 43,
   "A_unsearched_comparisons": 3811,
   "B_decisions": 138,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 38,
   "B_unsearched_comparisons": 3720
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

<sub>agentmaco · 커밋 c6af98a0 · 2026-12-30T22:43:00+09:00 → 2026-12-30T22:45:54+09:00</sub>
