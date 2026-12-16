# 202-gimt-sourcetracks-one-game — 완료

사용자 12-16 「진행해」(E809 · E811 확인 판): 관찰 한 판, A/B 아님. 200과 같은 스펙 · 같은 시드 gimt-quartet-729(모웨이드 · 아이타 · 지오덴 · 타클론), 6R. 바뀐 것: owner_bans source_tracks(연구 한 칸은 종족 자료 트랙만, 같은 행동에 자료 트랙 후보 없으면 예외, b617ffc · 93cc2d3), mj01 경제 상한을 LF 경제 타일 면으로(앞면 2 · 뒷면 4, 8b65592). 읽을 것: ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0 ② 종족별 라운드별 연구 트랙(research_counts) — 자료 밖 트랙 상승 0인지(200: 타클론 R3–R4 AI 4, 아이타 R4–R6 AI 3), 그 판 경제 타일 면과 경제 최고 단계 ③ 기술 타일 선택 — 좋은 타일을 자료 밖 열 때문에 버렸는지(tile_counts · 판 로그) ④ R1–4 새 건물 · 첫 연방 라운드(200: 타클론 R3–R4 새 건물 0) ⑤ 최종 VP 참고(200: 지오덴 115 · 아이타 102 · 모웨이드 100 · 타클론 84). 한계: 한 판. 예상 ≈5–10분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-202-gimt-sourcetracks-one-game-engine/gaia_rl/__init__.py 565f77ff64290ca5573191b9e635da3f9837ca6e1ef50f8fed411feea37eca64
{"game": "runs/lab-202-gimt-sourcetracks-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 103, "1": 86, "2": 137, "3": 88}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Geodens | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 24 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 21 |
| Moweyds | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 23 / 0 |
| Taklons | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 24 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 47 / 45 |

pair-000/game-0-A02 step 109 R3 seat 1 Itars: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore0 credits4 knowledge4 qic1
pair-000/game-0-A02 step 112 R3 seat 0 Moweyds: took TFMars:LF 4VP+4kn; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore1 credits0 knowledge6 qic0
pair-000/game-0-A02 step 115 R3 seat 2 Geodens: took Eclipse:LF 4VP+2ore1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 7VP+2pw3']; held ore2 credits4 knowledge9 qic0
pair-000/game-0-A02 step 166 R4 seat 3 Taklons: took Rebellion:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore0 credits2 knowledge2 qic0
pair-000/game-0-A02 step 216 R5 seat 2 Geodens: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore4 credits0 knowledge6 qic0
pair-000/game-0-A02 step 218 R5 seat 1 Itars: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore2 credits2 knowledge0 qic1
pair-000/game-0-A02 step 308 R6 seat 2 Geodens: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore0 credits4 knowledge4 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Geodens         3 in 1 seat-games: Eclipse:LF 4VP+2ore1QIC 1, 8VP+1QIC 1 [1], 12VP 1 [2], 8VP+2pw [3], 6VP+2kn [3], 7VP+6cr [3], 7VP+2ore [3], Rebellion:LF 7VP+2pw3 [1]
Itars           2 in 1 seat-games: 8VP+1QIC 2, 8VP+2pw [2], 6VP+2kn [2], 7VP+6cr [2], 12VP [2], 7VP+2ore [2]
Moweyds         1 in 1 seat-games: TFMars:LF 4VP+4kn 1, 8VP+2pw [1], 6VP+2kn [1], 7VP+6cr [1], 8VP+1QIC [1], 12VP [1], 7VP+2ore [1]
Taklons         1 in 1 seat-games: Rebellion:LF 7VP+2pw3 1, 8VP+2pw [1], 6VP+2kn [1], 7VP+6cr [1], 8VP+1QIC [1], 12VP [1], 7VP+2ore [1]

by round
Geodens       R3: Eclipse:LF 4VP+2ore1QIC 1  R5: 8VP+1QIC 1  R6: 12VP 1
Itars         R3: 8VP+1QIC 1  R5: 8VP+1QIC 1
Moweyds       R3: TFMars:LF 4VP+4kn 1
Taklons       R4: Rebellion:LF 7VP+2pw3 1
rounds 1-6     TF   Nav    AI  Gaia   Eco   Sci
A Geodens        4     4     3     1     2     0
A Itars          0     0     0     0     0     0
A Moweyds        1     3     5     3     1     4
A Taklons        0     0     0     0     0     0
B Geodens        0     0     0     0     0     0
B Itars          1     0     0     4     2     1
B Moweyds        0     0     0     0     0     0
B Taklons        3     1     0     0     3     3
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
   "A_decisions": 91,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 24,
   "A_unsearched_comparisons": 2767,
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
   "B_decisions": 85,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 21,
   "B_unsearched_comparisons": 2337
  },
  "Moweyds": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 67,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 23,
   "A_unsearched_comparisons": 2233,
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
   "B_decisions": 74,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 24,
   "B_unsearched_comparisons": 2505
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 158,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 47,
   "A_unsearched_comparisons": 5000,
   "B_decisions": 159,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 45,
   "B_unsearched_comparisons": 4842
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

<sub>agentmaco · 커밋 e1cbffe3 · 2026-12-16T19:12:07+09:00 → 2026-12-16T19:14:43+09:00</sub>
