# 203-gimt-e817-one-game — 완료

사용자 12-17 「진핸해」(E817 ⏩): 관찰 한 판, A/B 아님. 202와 같은 스펙 · 시드 gimt-quartet-729, 6R. 바뀐 것: owner_bans 19 ore_credit(광석 → 돈 전면 금지, 67011c7), itars_rules 패스 전 가이아 구역 4 채우기 소각 · moweyds_rules 연구소 스타트 트랙 (항법 · 가이아 · AI) · 항법 2 거리 타일 예외 · 의회 R3(9c81fa7), 타일 가지치기 good+트랙 밖 > ok+트랙 안 · 타일 13은 R1만 good(3fa5171). 읽을 것: ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0 ② 광석 → 돈 0 ③ 아이타 의회 뒤 라운드 끝 가이아 구역 4의 배수 · 기술 타일 수(202: 능력 타일 1) ④ 모웨이드 R1–R3 트랙(202: AI 5 · 항법 0) · 의회 라운드(202: 없음) ⑤ 종족별 good 타일 수(202: 아이타 2/2 · 모웨이드 3/5 · 타클론 2/5 · 지오덴 1/3) ⑥ 패스 때 놀린 자원 · 최종 VP 참고(202: 지오덴 137 · 모웨이드 103 · 타클론 88 · 아이타 86). 한계: 한 판. 예상 ≈3–5분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-203-gimt-e817-one-game-engine/gaia_rl/__init__.py 565f77ff64290ca5573191b9e635da3f9837ca6e1ef50f8fed411feea37eca64
{"game": "runs/lab-203-gimt-e817-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 118, "1": 109, "2": 107, "3": 94}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Geodens | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 20 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 24 |
| Moweyds | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 23 / 0 |
| Taklons | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 23 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 43 / 47 |

pair-000/game-0-A02 step 118 R3 seat 2 Geodens: took Eclipse:LF 4VP+2ore1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 7VP+2pw3']; held ore1 credits3 knowledge5 qic0
pair-000/game-0-A02 step 132 R3 seat 1 Itars: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore0 credits4 knowledge0 qic0
pair-000/game-0-A02 step 161 R4 seat 0 Moweyds: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 7VP+2pw3', 'TFMars:LF 4VP+4kn']; held ore2 credits0 knowledge3 qic1
pair-000/game-0-A02 step 223 R5 seat 3 Taklons: took Rebellion:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore6 credits8 knowledge2 qic2
pair-000/game-0-A02 step 234 R5 seat 2 Geodens: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore8 credits3 knowledge1 qic0
pair-000/game-0-A02 step 281 R6 seat 3 Taklons: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore6 credits1 knowledge3 qic1
pair-000/game-0-A02 step 287 R6 seat 0 Moweyds: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore3 credits2 knowledge3 qic0
pair-000/game-0-A02 step 301 R6 seat 1 Itars: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore9 credits0 knowledge0 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Geodens         2 in 1 seat-games: Eclipse:LF 4VP+2ore1QIC 1, 8VP+1QIC 1 [1], 8VP+2pw [2], 7VP+2ore [2], 7VP+6cr [2], 6VP+2kn [2], 12VP [2], Rebellion:LF 7VP+2pw3 [1]
Itars           2 in 1 seat-games: 8VP+1QIC 1 [1], 12VP 1 [1], 8VP+2pw [2], 7VP+2ore [2], 7VP+6cr [2], 6VP+2kn [2], TFMars:LF 4VP+4kn [1]
Moweyds         2 in 1 seat-games: 7VP+6cr 1 [1], 12VP 1 [1], 8VP+2pw [2], 8VP+1QIC [2], TFMars:LF 4VP+4kn [2], 7VP+2ore [2], 6VP+2kn [2], Rebellion:LF 7VP+2pw3 [1]
Taklons         2 in 1 seat-games: Rebellion:LF 7VP+2pw3 1, 12VP 1 [1], 8VP+2pw [2], 8VP+1QIC [2], 7VP+2ore [2], 7VP+6cr [2], 6VP+2kn [2]

by round
Geodens       R3: Eclipse:LF 4VP+2ore1QIC 1  R5: 8VP+1QIC 1
Itars         R3: 8VP+1QIC 1  R6: 12VP 1
Moweyds       R4: 7VP+6cr 1  R6: 12VP 1
Taklons       R5: Rebellion:LF 7VP+2pw3 1  R6: 12VP 1
rounds 1-6     TF   Nav    AI  Gaia   Eco   Sci
A Geodens        0     3     3     1     4     0
A Itars          0     0     0     0     0     0
A Moweyds        0     4     4     2     1     1
A Taklons        0     0     0     0     0     0
B Geodens        0     0     0     0     0     0
B Itars          1     1     0     4     4     0
B Moweyds        0     0     0     0     0     0
B Taklons        4     3     0     0     4     3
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
   "A_decisions": 86,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 20,
   "A_unsearched_comparisons": 2208,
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
   "B_decisions": 86,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 24,
   "B_unsearched_comparisons": 2726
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
   "A_unsearched_comparisons": 1932,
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
   "B_decisions": 79,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 23,
   "B_unsearched_comparisons": 2903
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 152,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 43,
   "A_unsearched_comparisons": 4140,
   "B_decisions": 165,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 47,
   "B_unsearched_comparisons": 5629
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

<sub>agentmaco · 커밋 f093cfe4 · 2026-12-16T21:50:16+09:00 → 2026-12-16T21:55:01+09:00</sub>
