# 184e-fedcap-cap-wrap-one-game — 완료

사용자 「진행해 재실행」(E696 뒤): 184d 재실행 — 184d는 5b1b318 판(QIC 후속 증명을 conservation에서만 바꾸고 free_conversions 래퍼를 덮어써 증명 없는 QIC→광석이 모두 막힘)이라 참고만. 이번 코드 cb23a74 이후: owner_bans.install_follow_up_cap이 conservation · funding · native 후속 증명 모두에서 상한 넘는 연방을 빼고 free_conversions 「허용, 후속 없음」을 보존(184b step 134 QIC→광석 2: 10위성 연방 후속 → 허용 · 후속 없음). 같은 시드 quartet-c-79300, 같은 스펙(teacher-current-allrules-advlead-cmp4-cap60-p2), 1판 6R, 비교 4 · 60초, 관찰 · 판정 없음. 읽을 것(사전 등록): ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0 ② 주 — 상한 위반 0(첫 연방 >3, 이후 >5), 좌석별 연방 수 · 위성 · 결성 라운드를 184b와 나란히(184b: 엠바스 2 · 하드쉬 할라 2 · 제노스 3 · 테란 2, 합 9, 위반 1 = 제노스 R3 위성 10) ③ 따로 — 제노스 첫 연방이 늦어졌는지 · 사라졌는지, 제노스 3연방 유지 여부, fed_sat5 switch_hits 결정 수. 위반이 남으면 그 결정의 선택 경로(라운드 큐 · 탐색 수순)를 확인. 한 판이라 일반화하지 않음. 예상 ≈15–30분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-184e-fedcap-cap-wrap-one-game-engine/gaia_rl/__init__.py 8219ed51c05d8b9485553c1278a771d860c760c27639218f0cae42aba1ae95d4
{"game": "runs/lab-184e-fedcap-cap-wrap-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 105, "1": 59, "2": 131, "3": 102}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 19 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 16 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 19 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 27 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 46 / 35 |

pair-000/game-0-A02 step 128 R3 seat 1 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 7VP+2pw3', 'TFMars:LF 4VP+4kn']; held ore0 credits0 knowledge8 qic0
pair-000/game-0-A02 step 142 R3 seat 3 Terrans: took Eclipse:LF 8VP+8cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore1 credits0 knowledge1 qic0
pair-000/game-0-A02 step 176 R4 seat 0 Ambas: took Rebellion:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Twilight:LF 4VP+2ore1QIC']; held ore9 credits0 knowledge3 qic0
pair-000/game-0-A02 step 205 R4 seat 2 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore0 credits0 knowledge4 qic0
pair-000/game-0-A02 step 253 R5 seat 1 HadschHallas: took 7VP+2ore; passed over ['12VP', '6VP+2kn', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn', 'Twilight:LF 4VP+2ore1QIC']; held ore0 credits10 knowledge4 qic0
pair-000/game-0-A02 step 257 R5 seat 2 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore5 credits14 knowledge4 qic0
pair-000/game-0-A02 step 292 R6 seat 0 Ambas: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', 'Twilight:LF 4VP+2ore1QIC']; held ore4 credits29 knowledge2 qic1
pair-000/game-0-A02 step 296 R6 seat 3 Terrans: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw']; held ore7 credits11 knowledge5 qic3
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 1 seat-games: Rebellion:LF 7VP+2pw3 1, 8VP+2pw 1 [1], 12VP [2], 6VP+2kn [2], 8VP+1QIC [2], 7VP+2ore [2], Twilight:LF 4VP+2ore1QIC [2], 7VP+6cr [1]
HadschHallas    2 in 1 seat-games: 7VP+6cr 1 [1], 7VP+2ore 1 [1], 8VP+2pw [2], 12VP [2], 6VP+2kn [2], TFMars:LF 4VP+4kn [2], 8VP+1QIC [2], Rebellion:LF 7VP+2pw3 [1], Twilight:LF 4VP+2ore1QIC [1]
Terrans         2 in 1 seat-games: Eclipse:LF 8VP+8cr 1, 12VP 1 [1], 8VP+2pw [2], 6VP+2kn [2], 8VP+1QIC [2], 7VP+2ore [2], 7VP+6cr [1]
Xenos           2 in 1 seat-games: 7VP+6cr 2, 8VP+2pw [2], 12VP [2], 6VP+2kn [2], TFMars:LF 4VP+4kn [2], 8VP+1QIC [2], 7VP+2ore [2]

by round
Ambas         R4: Rebellion:LF 7VP+2pw3 1  R6: 8VP+2pw 1
HadschHallas  R3: 7VP+6cr 1  R5: 7VP+2ore 1
Terrans       R3: Eclipse:LF 8VP+8cr 1  R6: 12VP 1
Xenos         R4: 7VP+6cr 1  R5: 7VP+6cr 1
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
   "A_decisions": 87,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 19,
   "A_unsearched_comparisons": 2071,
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
   "B_decisions": 84,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 16,
   "B_unsearched_comparisons": 1997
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
   "B_decisions": 77,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 19,
   "B_unsearched_comparisons": 3087
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 107,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 27,
   "A_unsearched_comparisons": 7165,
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
   "A_decisions": 194,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 46,
   "A_unsearched_comparisons": 9236,
   "B_decisions": 161,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 35,
   "B_unsearched_comparisons": 5084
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

<sub>agentmaco · 커밋 afad6c39 · 2026-12-13T22:22:51+09:00 → 2026-12-13T22:48:19+09:00</sub>
