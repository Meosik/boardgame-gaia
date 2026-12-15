# 190c-fedsat4-artkeep6-seed2-one-game — 완료

사용자 12-15 「진행해」(E732–E735): 190b와 같은 스펙 · 같은 시드 quartet-c-75715, 단 코드 9694061 이후 — 첫 연방 위성 상한 모든 라운드 4(2b17946, 전엔 3), 유물 전 남길 토큰 6(9694061, 전엔 5). 1판 6R, 관찰 · 판정 없음. 읽을 것(사전 등록): ① 건강 — 완주, 오류 · 타임아웃 0, 폴백(190b 6, 엠바스 5) · 최대 결정 초(190b 141.0), root_rank 60초 넘는 결정 수(lab/scratch_190b_fb.py 방식) ② 주 — 엠바스 연방 수 · 첫 연방 라운드(190b 0), 테란 첫 연방 라운드(190b R5), 첫 연방 위성 수 분포 ③ 작동 — fed_sat5 · artifact_refill switch_hits, 엠바스 유물 수 ④ 부작용 — 연방 합(190b 6), 첫 연방 R3 이하(190b 2/4), 하드쉬 할라 의회 라운드(190b R5) ⑤ 1–3R 충전(charge_rounds.py --games, 190b 257 · 94 · 98 · 139) 참고, 190b와 갈리는 첫 결정. 한 판이라 일반화하지 않음. 예상 ≈75분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-190c-fedsat4-artkeep6-seed2-one-game-engine/gaia_rl/__init__.py 8219ed51c05d8b9485553c1278a771d860c760c27639218f0cae42aba1ae95d4
{"game": "runs/lab-190c-fedsat4-artkeep6-seed2-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 83, "1": 69, "2": 47, "3": 82}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 6 / 0 | 0 / 0 | 16 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 26 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 26 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 24 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 6 / 0 | 0 / 0 | 40 / 52 |

pair-000/game-0-A02 step 126 R3 seat 3 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF mine 3 steps', 'TFMars:LF 12VP']; held ore2 credits2 knowledge6 qic0
pair-000/game-0-A02 step 143 R3 seat 0 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 4VP+4kn']; held ore0 credits3 knowledge6 qic0
pair-000/game-0-A02 step 190 R4 seat 1 Terrans: took Rebellion:LF 4VP+4kn; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore0 credits0 knowledge0 qic1
pair-000/game-0-A02 step 226 R5 seat 3 HadschHallas: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'TFMars:LF 12VP']; held ore0 credits7 knowledge4 qic1
pair-000/game-0-A02 step 228 R5 seat 0 Xenos: took 7VP+2ore; passed over ['12VP', '6VP+2kn', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF mine 3 steps', 'TFMars:LF 12VP']; held ore2 credits20 knowledge6 qic0
pair-000/game-0-A02 step 266 R6 seat 2 Ambas: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore14 credits0 knowledge3 qic1
pair-000/game-0-A02 step 305 R6 seat 0 Xenos: took 7VP+2ore; passed over ['12VP', '6VP+2kn', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF mine 3 steps', 'TFMars:LF 12VP']; held ore1 credits17 knowledge9 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           1 in 1 seat-games: 12VP 1, 8VP+2pw [1], 7VP+2ore [1], 7VP+6cr [1], 6VP+2kn [1], 8VP+1QIC [1]
HadschHallas    2 in 1 seat-games: 7VP+6cr 1 [1], 8VP+2pw 1 [1], 12VP [2], TFMars:LF 12VP [2], 7VP+2ore [2], 6VP+2kn [2], 8VP+1QIC [2], Eclipse:LF mine 3 steps [1]
Terrans         1 in 1 seat-games: Rebellion:LF 4VP+4kn 1, 12VP [1], 7VP+2ore [1], 8VP+2pw [1], 7VP+6cr [1], 6VP+2kn [1], 8VP+1QIC [1]
Xenos           3 in 1 seat-games: 7VP+2ore 2 [1], 7VP+6cr 1 [2], 12VP [3], 8VP+2pw [3], 6VP+2kn [3], 8VP+1QIC [3], Eclipse:LF mine 3 steps [2], TFMars:LF 12VP [2], Rebellion:LF 4VP+4kn [1]

by round
Ambas         R6: 12VP 1
HadschHallas  R3: 7VP+6cr 1  R5: 8VP+2pw 1
Terrans       R4: Rebellion:LF 4VP+4kn 1
Xenos         R3: 7VP+6cr 1  R5: 7VP+2ore 1  R6: 7VP+2ore 1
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
   "A_decisions": 71,
   "A_fallback_timeouts": 6,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 1651,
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
   "B_decisions": 75,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 26,
   "B_unsearched_comparisons": 2784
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
   "B_decisions": 78,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 26,
   "B_unsearched_comparisons": 3780
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 93,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 24,
   "A_unsearched_comparisons": 3061,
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
   "A_decisions": 164,
   "A_fallback_timeouts": 6,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 40,
   "A_unsearched_comparisons": 4712,
   "B_decisions": 153,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 52,
   "B_unsearched_comparisons": 6564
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

<sub>agentmaco · 커밋 b3ea4587 · 2026-12-15T09:39:05+09:00 → 2026-12-15T10:44:44+09:00</sub>
