# 200-gimt-one-game — 완료

사용자(2026-12-16 「기오덴, 아이타, 타클론, 모웨이드로 겜 돌려보자. 뭐가 문젠지」, E803 · E804): 관찰 한 판, A/B 아님. 199 스펙(teacher_current 전 규칙 + owner_bans tf_reserve) 그대로, 네 좌석 같은 교사, 새 고정 시드 gimt-quartet-729(Moweyds · Itars · Geodens · Taklons, find_seeds.py로 찾음), 6R 끝까지(멈춤 없음). 읽을 것: ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0 ② 종족별 라운드별 새 건물(lab/scratch_199_rounds.py 방식; 199 좌석당 지오덴 1.8 · 아이타 2.0 · 타클론 2.5 · 모웨이드 5.5) ③ 첫 연방 라운드 · 6R까지 연방 수(federation_token_counts) ④ 지오덴 · 아이타 · 타클론 R2–R3 차례마다 고른 것과 그때 광산 후보 유무, 모웨이드는 건물 덩어리 파워값 · 합법 연방 기회 ⑤ 최종 VP(참고). 한계: 한 판. 예상 ≈15–25분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-200-gimt-one-game-engine/gaia_rl/__init__.py 565f77ff64290ca5573191b9e635da3f9837ca6e1ef50f8fed411feea37eca64
{"game": "runs/lab-200-gimt-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 100, "1": 102, "2": 115, "3": 84}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Geodens | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 21 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 19 |
| Moweyds | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 20 / 0 |
| Taklons | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 21 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 41 / 40 |

pair-000/game-0-A02 step 100 R3 seat 1 Itars: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore0 credits4 knowledge4 qic1
pair-000/game-0-A02 step 116 R3 seat 0 Moweyds: took Rebellion:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore3 credits0 knowledge1 qic2
pair-000/game-0-A02 step 123 R3 seat 2 Geodens: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore0 credits8 knowledge1 qic0
pair-000/game-0-A02 step 174 R4 seat 3 Taklons: took Eclipse:LF 4VP+2ore1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore0 credits2 knowledge3 qic1
pair-000/game-0-A02 step 179 R4 seat 2 Geodens: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore1 credits3 knowledge0 qic1
pair-000/game-0-A02 step 254 R6 seat 1 Itars: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore3 credits3 knowledge8 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Geodens         2 in 1 seat-games: 8VP+1QIC 2, 12VP [2], 6VP+2kn [2], 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2]
Itars           2 in 1 seat-games: 8VP+1QIC 1, 12VP 1 [1], 6VP+2kn [2], 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2]
Moweyds         1 in 1 seat-games: Rebellion:LF 7VP+2pw3 1, 8VP+1QIC [1], 12VP [1], 6VP+2kn [1], 7VP+2ore [1], 7VP+6cr [1], TFMars:LF 4VP+4kn [1], 8VP+2pw [1]
Taklons         1 in 1 seat-games: Eclipse:LF 4VP+2ore1QIC 1, 8VP+1QIC [1], 12VP [1], 6VP+2kn [1], 8VP+2pw [1], 7VP+2ore [1], 7VP+6cr [1]

by round
Geodens       R3: 8VP+1QIC 1  R4: 8VP+1QIC 1
Itars         R3: 8VP+1QIC 1  R6: 12VP 1
Moweyds       R3: Rebellion:LF 7VP+2pw3 1
Taklons       R4: Eclipse:LF 4VP+2ore1QIC 1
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
   "A_decisions": 72,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 21,
   "A_unsearched_comparisons": 2252,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Itars": {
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
   "B_decisions": 71,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 19,
   "B_unsearched_comparisons": 2606
  },
  "Moweyds": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 61,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 20,
   "A_unsearched_comparisons": 2570,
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
   "B_decisions": 76,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 21,
   "B_unsearched_comparisons": 2530
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 133,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 41,
   "A_unsearched_comparisons": 4822,
   "B_decisions": 147,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 40,
   "B_unsearched_comparisons": 5136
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

<sub>agentmaco · 커밋 9f61684e · 2026-12-16T17:28:16+09:00 → 2026-12-16T17:31:28+09:00</sub>
