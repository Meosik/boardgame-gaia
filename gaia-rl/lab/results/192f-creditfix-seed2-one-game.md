# 192f-creditfix-seed2-one-game — 완료

봇 12-16 E756 (사용자 「진행해」): 192e와 같은 스펙 · 시드 quartet-c-75715 · 엔진 플래그, 바뀐 것은 코드 — target_mine 모든 종족 R2–R5(9bd8286, E752), 엠바스 · 란티다 첫 연구소 · 아카데미 4돈 타일이 track_first에 안 막힘(5bfa705, E754), owner_bans 9 pa_first(합법 파워 행동이 있으면 파워 3 이상 자유변환 금지, bfe46c1, E755). 1판 6R, 관찰 · 판정 없음. 읽을 것(사전 등록, 192e와 비교): ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0, 최대 결정 초(192e 15.1) ② 엠바스 첫 연구소 타일이 4돈(3)인가, R1 7원 파워 행동, 종족별 라운드 시작 돈 · 광석(scratch_resource_balance.py; 192e 엠바스 돈 0–6 · 광석 R5 15), pa_first switch_hits, 패스 때 남은 주 행동(scratch_early_pass.py) ③ 첫 연방 R3 이하(192e 4/4), 연방 수(8), 포밍 → 광산 지연, 1–3R 충전 참고(192e 251 · 85 · 120 · 125), 최종 VP 참고(132 · 87 · 26 · 72), 192e와 갈리는 첫 결정 ④ 점수 출처(사용자 12-16 「점수도 봤으면」, scratch_vp_by_source.py: 행동 묶음 · 라운드별 · 끝 트랙 · 끝 목표+나머지; 192e 엠바스 R4–R5 +0, 함선 탐사 −5씩). 한 판이라 일반화 안 함. 예상 ≈5–10분, 제한 1시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-192f-creditfix-seed2-one-game-engine/gaia_rl/__init__.py 565f77ff64290ca5573191b9e635da3f9837ca6e1ef50f8fed411feea37eca64
{"game": "runs/lab-192f-creditfix-seed2-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 103, "1": 136, "2": 75, "3": 44}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 19 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 18 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 20 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 23 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 42 / 38 |

pair-000/game-0-A02 step 96 R2 seat 3 HadschHallas: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'TFMars:LF 12VP']; held ore0 credits6 knowledge2 qic0
pair-000/game-0-A02 step 170 R4 seat 1 Terrans: took Rebellion:LF 4VP+4kn; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore0 credits3 knowledge4 qic0
pair-000/game-0-A02 step 208 R5 seat 2 Ambas: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Eclipse:LF mine 3 steps']; held ore7 credits6 knowledge3 qic0
pair-000/game-0-A02 step 224 R5 seat 0 Xenos: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Eclipse:LF mine 3 steps', 'Twilight:LF mine any range']; held ore8 credits12 knowledge6 qic0
pair-000/game-0-A02 step 226 R5 seat 3 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore6 credits0 knowledge4 qic0
pair-000/game-0-A02 step 237 R5 seat 2 Ambas: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore1 credits0 knowledge1 qic2
pair-000/game-0-A02 step 251 R5 seat 0 Xenos: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'Eclipse:LF mine 3 steps']; held ore1 credits7 knowledge3 qic0
pair-000/game-0-A02 step 291 R6 seat 0 Xenos: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'Eclipse:LF mine 3 steps', 'Twilight:LF mine any range']; held ore6 credits18 knowledge10 qic0
pair-000/game-0-A02 step 302 R6 seat 1 Terrans: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC']; held ore0 credits2 knowledge1 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 1 seat-games: 8VP+1QIC 2, 7VP+2ore [2], 6VP+2kn [2], 12VP [2], 8VP+2pw [2], 7VP+6cr [2], Eclipse:LF mine 3 steps [1]
HadschHallas    2 in 1 seat-games: 8VP+2pw 1 [1], 7VP+6cr 1 [1], TFMars:LF 12VP [2], 7VP+2ore [2], 6VP+2kn [2], 8VP+1QIC [2], 12VP [2]
Terrans         2 in 1 seat-games: Rebellion:LF 4VP+4kn 1, 12VP 1 [1], 7VP+2ore [2], 6VP+2kn [2], 8VP+1QIC [2], 7VP+6cr [2], 8VP+2pw [1]
Xenos           3 in 1 seat-games: 12VP 2 [1], 8VP+2pw 1 [1], Eclipse:LF mine 3 steps [3], 7VP+2ore [3], 6VP+2kn [3], 8VP+1QIC [3], 7VP+6cr [3], Twilight:LF mine any range [2]

by round
Ambas         R5: 8VP+1QIC 2
HadschHallas  R2: 8VP+2pw 1  R5: 7VP+6cr 1
Terrans       R4: Rebellion:LF 4VP+4kn 1  R6: 12VP 1
Xenos         R5: 12VP 1, 8VP+2pw 1  R6: 12VP 1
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
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 19,
   "A_unsearched_comparisons": 1768,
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
   "B_decisions": 82,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 18,
   "B_unsearched_comparisons": 1996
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
   "B_decisions": 69,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 20,
   "B_unsearched_comparisons": 2097
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 96,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 23,
   "A_unsearched_comparisons": 5121,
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
   "A_decisions": 167,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 42,
   "A_unsearched_comparisons": 6889,
   "B_decisions": 151,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 38,
   "B_unsearched_comparisons": 4093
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

<sub>agentmaco · 커밋 815d3baf · 2026-12-16T01:17:23+09:00 → 2026-12-16T01:23:39+09:00</sub>
