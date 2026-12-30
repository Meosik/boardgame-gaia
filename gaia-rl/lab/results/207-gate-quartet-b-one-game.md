# 207-gate-quartet-b-one-game — 완료

207(HANDOFF E887 뒤, 코덱스 검수 이상 없음 → 진행): PPO 관문(E876 모든 종족 연방 3개 이상) 선별 측정 둘째 판 — 관찰, A/B 아님, 판정 없음. 206과 같은 스펙 · 집계 · 유효 조건. 기준 교사 199 스펙, quartet-b 고정 시드 quartet-b-5187(quartet-b 첫 시드 — 206의 quartet-a-2470과 같은 고르기, 182 6R에서도 씀) × 1판, 6R 완주, 비교 4. 집계 = 결정 기록의 실제 FormFederation 횟수(federation_token_counts.py --list, 종족별); 의회 · 연구 5단계로 받은 토큰은 세지 않음. 한 판으로 관문 판정하지 않고 3개 미만 종족만 고른다. 건강: 완주 1/1, 오류 · 폴백 0, federation_token_counts 출력에 'skipped … games that no longer replay' 줄 없음, 종족별 집계 4행(네 종족 모두 'in 1 seat-games'); 하나라도 어기면 집계 무효. 다음 판은 결과 검토 뒤 quartet-c → d → e 한 판씩. 예상 ≈5분(206 4.6분).

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-207-gate-quartet-b-one-game-engine/gaia_rl/__init__.py aa1fb466a8b896c4e9589232fe59b9f425dcb3dd834561537c602ef03749025c
{"game": "runs/lab-207-gate-quartet-b-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 101, "1": 55, "2": 86, "3": 49}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 16 |
| Bescods | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 15 / 0 |
| Gleens | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 15 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 17 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 32 / 31 |

pair-000/game-0-A02 step 88 R2 seat 0 Bescods: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore1 credits1 knowledge2 qic1
pair-000/game-0-A02 step 122 R3 seat 2 Itars: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore0 credits1 knowledge0 qic1
pair-000/game-0-A02 step 168 R5 seat 0 Bescods: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Rebellion:LF mine any range']; held ore12 credits18 knowledge3 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
BalTaks         0 in 1 seat-games: 
Bescods         2 in 1 seat-games: 8VP+1QIC 2, 7VP+6cr [2], 7VP+2ore [2], 8VP+2pw [2], 12VP [2], 6VP+2kn [2], Rebellion:LF mine any range [1]
Gleens          0 in 1 seat-games: 
Itars           1 in 1 seat-games: 8VP+1QIC 1, 7VP+6cr [1], 7VP+2ore [1], 8VP+2pw [1], 12VP [1], 6VP+2kn [1]

by round
BalTaks       
Bescods       R2: 8VP+1QIC 1  R5: 8VP+1QIC 1
Gleens        
Itars         R3: 8VP+1QIC 1
```

지표

```json
{
 "factions": {
  "BalTaks": {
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
   "B_decisions": 51,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 16,
   "B_unsearched_comparisons": 1468
  },
  "Bescods": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 63,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 15,
   "A_unsearched_comparisons": 1599,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Gleens": {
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
   "B_decisions": 39,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 15,
   "B_unsearched_comparisons": 1458
  },
  "Itars": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 56,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 17,
   "A_unsearched_comparisons": 1824,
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
   "A_decisions": 119,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 32,
   "A_unsearched_comparisons": 3423,
   "B_decisions": 90,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 31,
   "B_unsearched_comparisons": 2926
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

<sub>agentmaco · 커밋 26dcf95a · 2026-12-30T21:47:56+09:00 → 2026-12-30T21:51:23+09:00</sub>
