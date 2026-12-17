# 204-gimt-e823-one-game — 완료

사용자 12-17 「일단 그렇게 해」(E823 ⏩): 관찰 한 판, A/B 아님. 203과 같은 스펙 · 시드 gimt-quartet-729, 6R. 바뀐 것: 타일 13(광석1+지식3) 모든 라운드 good(8e6c2c8, E820), 타일 가지치기가 리벨리온 · 아이타 능력 타일 행동도 셈(a857fe3, E822), resource_balance가 ore_credit일 때 광석을 (돈 + 다음 돈 수입)/비율까지만 셈(7d469b4, E823). 읽을 것: ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0 ② 패스 때 돈 · 광석(203 R4+ 광석 4–9 · 돈 0–3) ③ 아이타 · 모웨이드 의회 라운드(203 둘 다 없음) ④ 리벨리온 · 능력 타일이 good인지(203 good 밖 5장 중 리벨리온 3) · 종족별 good 타일 수(203 15/20) ⑤ 라운드 시작 돈 · 광석 균형 ⑥ 최종 VP 참고(203 모웨이드 118 · 아이타 109 · 지오덴 107 · 타클론 94). 한계: 한 판. 예상 ≈3–5분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.11s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-204-gimt-e823-one-game-engine/gaia_rl/__init__.py 565f77ff64290ca5573191b9e635da3f9837ca6e1ef50f8fed411feea37eca64
{"game": "runs/lab-204-gimt-e823-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 129, "1": 68, "2": 87, "3": 100}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Geodens | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 19 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 18 |
| Moweyds | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 23 / 0 |
| Taklons | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 20 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 42 / 38 |

pair-000/game-0-A02 step 119 R3 seat 2 Geodens: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Rebellion:LF 7VP+2pw3']; held ore0 credits2 knowledge3 qic0
pair-000/game-0-A02 step 133 R3 seat 0 Moweyds: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Rebellion:LF 7VP+2pw3', 'TFMars:LF 4VP+4kn']; held ore1 credits1 knowledge4 qic1
pair-000/game-0-A02 step 167 R4 seat 3 Taklons: took Rebellion:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore5 credits8 knowledge3 qic2
pair-000/game-0-A02 step 174 R4 seat 1 Itars: took 7VP+2ore; passed over ['12VP', '6VP+2kn', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore1 credits7 knowledge2 qic0
pair-000/game-0-A02 step 222 R5 seat 2 Geodens: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'Eclipse:LF 4VP+2ore1QIC']; held ore4 credits0 knowledge0 qic0
pair-000/game-0-A02 step 252 R6 seat 0 Moweyds: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore4 credits2 knowledge3 qic0
pair-000/game-0-A02 step 289 R6 seat 3 Taklons: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore0 credits15 knowledge1 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Geodens         2 in 1 seat-games: 8VP+1QIC 1 [1], 8VP+2pw 1 [1], 7VP+2ore [2], 6VP+2kn [2], 7VP+6cr [2], 12VP [2], Rebellion:LF 7VP+2pw3 [1], Eclipse:LF 4VP+2ore1QIC [1]
Itars           1 in 1 seat-games: 7VP+2ore 1, 8VP+2pw [1], 6VP+2kn [1], 7VP+6cr [1], 8VP+1QIC [1], 12VP [1]
Moweyds         2 in 1 seat-games: 8VP+1QIC 1 [1], 12VP 1 [1], 7VP+2ore [2], 8VP+2pw [2], 6VP+2kn [2], 7VP+6cr [2], TFMars:LF 4VP+4kn [2], Rebellion:LF 7VP+2pw3 [1]
Taklons         2 in 1 seat-games: Rebellion:LF 7VP+2pw3 1, 12VP 1 [1], 7VP+2ore [2], 8VP+2pw [2], 6VP+2kn [2], 7VP+6cr [2], 8VP+1QIC [2]

by round
Geodens       R3: 8VP+1QIC 1  R5: 8VP+2pw 1
Itars         R4: 7VP+2ore 1
Moweyds       R3: 8VP+1QIC 1  R6: 12VP 1
Taklons       R4: Rebellion:LF 7VP+2pw3 1  R6: 12VP 1
rounds 1-6     TF   Nav    AI  Gaia   Eco   Sci
A Geodens        1     2     2     1     1     0
A Itars          0     0     0     0     0     0
A Moweyds        0     3     4     3     0     1
A Taklons        0     0     0     0     0     0
B Geodens        0     0     0     0     0     0
B Itars          1     1     0     2     4     1
B Moweyds        0     0     0     0     0     0
B Taklons        4     2     0     0     4     4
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
   "A_decisions": 65,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 19,
   "A_unsearched_comparisons": 2125,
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
   "B_decisions": 78,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 18,
   "B_unsearched_comparisons": 2091
  },
  "Moweyds": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 66,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 23,
   "A_unsearched_comparisons": 1851,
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
   "B_decisions": 84,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 20,
   "B_unsearched_comparisons": 2426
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
   "A_unsearched_decisions": 42,
   "A_unsearched_comparisons": 3976,
   "B_decisions": 162,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 38,
   "B_unsearched_comparisons": 4517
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

<sub>agentmaco · 커밋 fa7de11f · 2026-12-17T10:22:22+09:00 → 2026-12-17T10:24:45+09:00</sub>
