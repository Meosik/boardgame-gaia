# 184d-fedcap-plan-fixed-one-game — 완료

184c 재실행(184c는 동결 교사 검사 실패 — ca678ac가 baseline current_actions/conservation.py를 고침). 이번 수정(E695): conservation.py 원상 복구, 같은 상한 필터를 owner_bans.capped_critical_paths로 옮기고 install()이 conservation.critical_paths를 바꿔 끼움(frozen_problems [] 확인, 184b step 134 QIC→광석 2 후속 경로 65 → 0). 나머지는 184c와 같음: 같은 시드 quartet-c-79300, 같은 스펙(teacher-current-allrules-advlead-cmp4-cap60-p2), 1판 6R, 비교 4 · 60초, 관찰 · 판정 없음. 읽을 것(사전 등록): ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0 ② 주 — 상한 위반 0(첫 연방 >3, 이후 >5), 좌석별 연방 수 · 위성 · 결성 라운드를 184b와 나란히(184b: 엠바스 2 · 하드쉬 할라 2 · 제노스 3 · 테란 2, 합 9, 위반 1 = 제노스 R3 위성 10) ③ 따로 — 제노스 첫 연방이 늦어졌는지 · 사라졌는지, 제노스 3연방 유지 여부, fed_sat5 switch_hits 결정 수. 한 판이라 일반화하지 않음. 예상 ≈15–30분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-184d-fedcap-plan-fixed-one-game-engine/gaia_rl/__init__.py 8219ed51c05d8b9485553c1278a771d860c760c27639218f0cae42aba1ae95d4
{"game": "runs/lab-184d-fedcap-plan-fixed-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 124, "1": 84, "2": 140, "3": 85}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 15 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 16 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 20 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 17 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 32 / 36 |

pair-000/game-0-A02 step 129 R3 seat 0 Ambas: took Eclipse:LF 8VP+8cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 7VP+2pw3']; held ore7 credits2 knowledge0 qic1
pair-000/game-0-A02 step 131 R3 seat 3 Terrans: took 6VP+2kn; passed over ['12VP', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore1 credits0 knowledge0 qic1
pair-000/game-0-A02 step 175 R4 seat 2 Xenos: took Rebellion:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore3 credits1 knowledge4 qic0
pair-000/game-0-A02 step 178 R4 seat 0 Ambas: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'Twilight:LF 4VP+2ore1QIC']; held ore0 credits1 knowledge0 qic1
pair-000/game-0-A02 step 196 R4 seat 1 HadschHallas: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'TFMars:LF 4VP+4kn', 'Twilight:LF 4VP+2ore1QIC']; held ore0 credits0 knowledge5 qic0
pair-000/game-0-A02 step 221 R5 seat 3 Terrans: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore10 credits2 knowledge2 qic0
pair-000/game-0-A02 step 234 R5 seat 1 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn', 'Twilight:LF 4VP+2ore1QIC']; held ore0 credits4 knowledge6 qic0
pair-000/game-0-A02 step 283 R6 seat 2 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore6 credits4 knowledge6 qic1
pair-000/game-0-A02 step 301 R6 seat 2 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore3 credits1 knowledge6 qic1
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 1 seat-games: Eclipse:LF 8VP+8cr 1, 8VP+2pw 1 [1], 8VP+1QIC [2], 6VP+2kn [2], 7VP+2ore [2], 12VP [2], 7VP+6cr [2], Rebellion:LF 7VP+2pw3 [1], Twilight:LF 4VP+2ore1QIC [1]
HadschHallas    2 in 1 seat-games: 8VP+2pw 1 [1], 7VP+6cr 1 [1], 8VP+1QIC [2], 6VP+2kn [2], 7VP+2ore [2], 12VP [2], Twilight:LF 4VP+2ore1QIC [2], TFMars:LF 4VP+4kn [2]
Terrans         2 in 1 seat-games: 6VP+2kn 1 [1], 8VP+1QIC 1 [1], 7VP+2ore [2], 12VP [2], 8VP+2pw [2], 7VP+6cr [2]
Xenos           3 in 1 seat-games: 7VP+6cr 2 [1], Rebellion:LF 7VP+2pw3 1, 8VP+1QIC [3], 6VP+2kn [3], 7VP+2ore [3], 12VP [3], 8VP+2pw [3], TFMars:LF 4VP+4kn [3]

by round
Ambas         R3: Eclipse:LF 8VP+8cr 1  R4: 8VP+2pw 1
HadschHallas  R4: 8VP+2pw 1  R5: 7VP+6cr 1
Terrans       R3: 6VP+2kn 1  R5: 8VP+1QIC 1
Xenos         R4: Rebellion:LF 7VP+2pw3 1  R6: 7VP+6cr 2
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
   "A_decisions": 74,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 15,
   "A_unsearched_comparisons": 1526,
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
   "B_decisions": 76,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 16,
   "B_unsearched_comparisons": 1907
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
   "B_decisions": 72,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 20,
   "B_unsearched_comparisons": 3013
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 90,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 17,
   "A_unsearched_comparisons": 2508,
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
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 32,
   "A_unsearched_comparisons": 4034,
   "B_decisions": 148,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 36,
   "B_unsearched_comparisons": 4920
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

<sub>agentmaco · 커밋 c3586370 · 2026-12-13T22:05:11+09:00 → 2026-12-13T22:17:46+09:00</sub>
