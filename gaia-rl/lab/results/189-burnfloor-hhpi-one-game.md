# 189-burnfloor-hhpi-one-game — 완료

사용자 12-14 「1. 자료대로 따라. 하드쉬 4라 의회로 해.」(E724 → E725): 188 재실행 + owner_bans 6 burn_floor(4724de3 · 98caca3 · 3aa58e1: R1–5 소각 뒤 그릇 토큰 ≥5, 네블라 6 · 타클론 4, 하이브 · 아이타 제외, 소각 뒤 3구역 ≥3, 하한 아래 추가 소각이 필요한 파워 액션을 노린 소각 금지; 자료 B02-S03 · B8-01 · B10-S02 · PG22-S02 · B18-S32) + 7 hh_pi_r4(4724de3: 하드쉬 할라 의회 없고 R4부터 의회가 합법이면 의회 + 자유 행동만). 오프라인 재현: 188 결정 52 소각 → 화성 기술 보너스, 230 파워 액션 → 의회 -2,1. 188과 같은 스펙 · 시드 quartet-c-79300, 1판 6R, 관찰 · 판정 없음. 읽을 것(사전 등록): ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0 ② 주 — 하드쉬 할라 R4–R5 의회 지었나(188 없음), R1 소각 수(188 2), 연방 수(188 2) · 최종 VP(188 76) ③ 작동 — burn_floor · hh_pi_r4 switch_hits, 판 전체 소각 좌석별 ④ 부작용 — 네 좌석 첫 연방 R3 이하 유지(188 4/4), 연방 합(188 10) ⑤ 1–3라운드 충전(charge_rounds.py --games) 188(164 · 121 · 136 · 198) 대비 참고. 한 판이라 일반화하지 않음. 예상 ≈20–40분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.10s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-189-burnfloor-hhpi-one-game-engine/gaia_rl/__init__.py 8219ed51c05d8b9485553c1278a771d860c760c27639218f0cae42aba1ae95d4
{"game": "runs/lab-189-burnfloor-hhpi-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 110, "1": 85, "2": 131, "3": 95}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 16 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 15 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 20 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 16 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 32 / 35 |

pair-000/game-0-A02 step 113 R3 seat 2 Xenos: took Eclipse:LF 8VP+8cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Twilight:LF 4VP+2ore1QIC']; held ore4 credits1 knowledge6 qic0
pair-000/game-0-A02 step 121 R3 seat 0 Ambas: took Rebellion:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Twilight:LF 4VP+2ore1QIC']; held ore4 credits2 knowledge0 qic0
pair-000/game-0-A02 step 136 R3 seat 1 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn', 'Twilight:LF 4VP+2ore1QIC']; held ore1 credits9 knowledge1 qic0
pair-000/game-0-A02 step 139 R3 seat 3 Terrans: took Twilight:LF 4VP+2ore1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore2 credits0 knowledge0 qic0
pair-000/game-0-A02 step 187 R4 seat 2 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw']; held ore4 credits0 knowledge8 qic2
pair-000/game-0-A02 step 244 R5 seat 1 HadschHallas: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'TFMars:LF 4VP+4kn']; held ore5 credits2 knowledge8 qic0
pair-000/game-0-A02 step 245 R5 seat 0 Ambas: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore3 credits1 knowledge0 qic0
pair-000/game-0-A02 step 277 R5 seat 3 Terrans: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore0 credits3 knowledge1 qic0
pair-000/game-0-A02 step 278 R5 seat 2 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw']; held ore0 credits6 knowledge9 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 1 seat-games: Rebellion:LF 7VP+2pw3 1, 8VP+1QIC 1 [1], 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2], 12VP [2], 6VP+2kn [2], Twilight:LF 4VP+2ore1QIC [1]
HadschHallas    2 in 1 seat-games: 7VP+6cr 1 [1], 8VP+2pw 1 [1], TFMars:LF 4VP+4kn [2], 7VP+2ore [2], 8VP+1QIC [2], 12VP [2], 6VP+2kn [2], Twilight:LF 4VP+2ore1QIC [1]
Terrans         2 in 1 seat-games: Twilight:LF 4VP+2ore1QIC 1, 8VP+1QIC 1 [1], 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2], 12VP [2], 6VP+2kn [2]
Xenos           3 in 1 seat-games: 7VP+6cr 2 [1], Eclipse:LF 8VP+8cr 1, 7VP+2ore [3], 8VP+1QIC [3], 8VP+2pw [3], 12VP [3], 6VP+2kn [3], Twilight:LF 4VP+2ore1QIC [1]

by round
Ambas         R3: Rebellion:LF 7VP+2pw3 1  R5: 8VP+1QIC 1
HadschHallas  R3: 7VP+6cr 1  R5: 8VP+2pw 1
Terrans       R3: Twilight:LF 4VP+2ore1QIC 1  R5: 8VP+1QIC 1
Xenos         R3: Eclipse:LF 8VP+8cr 1  R4: 7VP+6cr 1  R5: 7VP+6cr 1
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
   "A_decisions": 82,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 1621,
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
   "B_unsearched_decisions": 15,
   "B_unsearched_comparisons": 1768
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
   "B_decisions": 96,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 20,
   "B_unsearched_comparisons": 2907
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 97,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 2213,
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
   "A_decisions": 179,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 32,
   "A_unsearched_comparisons": 3834,
   "B_decisions": 178,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 35,
   "B_unsearched_comparisons": 4675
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

<sub>agentmaco · 커밋 050a52a7 · 2026-12-14T22:32:43+09:00 → 2026-12-14T22:47:57+09:00</sub>
