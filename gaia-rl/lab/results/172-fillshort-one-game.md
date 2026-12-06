# 172-fillshort-one-game — 완료

163 · 170과 같은 판을 fill_short 켠 교사로 한 판(관찰; 사용자 2026-12-07 「1」 = E604 뒤 「건물 수 · 자원 쪽으로, fill_short 켜고 한 판」, 코덱스는 사용자 지시로 꺼져 있음). 170과 다른 것: 공장 접미사 _pinow(E571, 네블라 1R 의회를 첫 차례에) + _fillshort(E581, 부족한 광석 · 돈을 주는 열린 파워 행동에 비교 1개) 둘, 그리고 엔진 키 정렬 직렬화(E602, 동점 갈림이 달라질 수 있음) — fed_round_keep은 E601 뒤 늘 켜짐이라 170과 같음. 맵 · 시드 · 종족 · 예산(비교 4, 60초, 2프로세스) · 엔진 사본 만드는 법 같음. 엔진 사본은 runs/lab-172-fillshort-one-game-engine, 이 판을 재생하는 분석은 그 사본 폴더를 sys.path 맨 앞에 놓을 것. 판정 없음(한 판, 두 부분이 함께 바뀜, 잡음과 분리 못 함). 볼 것(정리 턴, 170 · 163과 나란히): ① 건강: complete true, 오류 · 타임아웃 · 폴백 0, 걸린 시간, 60초 초과 결정 ② fill-short 비교가 들어간 결정 수와 그것이 이긴(둔) 수, 좌석 · 라운드별 ③ 좌석별 R3 끝 · 최종 건물 수와 연방 전력(E409 목표 R3 끝 ≥11 · 최종 ≥22) ④ 좌석별 연방 수 · ≥3 좌석(170: 163과 같음, ≥3 1/4) ⑤ 1–3R 충전(표준 charge_rounds.py). 최종 VP는 참고. 예상 ≈40분–1.5시간(빌드 포함), 제한 4시간.

종료 코드 0

```
   Compiling pyo3-build-config v0.23.5
   Compiling pyo3-macros-backend v0.23.5
   Compiling pyo3-ffi v0.23.5
   Compiling pyo3 v0.23.5
   Compiling pyo3-macros v0.23.5
   Compiling gaia-rl v0.1.0 (/home/sohegi/projects/gaia-lab/gaia-rl)
    Finished `release` profile [optimized] target(s) in 10.15s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-172-fillshort-one-game-engine/gaia_rl/__init__.py a6999173086c7931a68ffe8b05ac061dd09f02d1768b631cc61a781d4b302043
{"game": "runs/lab-172-fillshort-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 68, "1": 89, "2": 137, "3": 101}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 15 / 0 |
| Bescods | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 16 / 0 |
| Nevlas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 18 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 13 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 31 / 31 |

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
   "A_decisions": 106,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 15,
   "A_unsearched_comparisons": 1910,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Bescods": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 77,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 1820,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Nevlas": {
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
   "B_decisions": 83,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 18,
   "B_unsearched_comparisons": 1626
  },
  "Xenos": {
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
   "B_decisions": 81,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 13,
   "B_unsearched_comparisons": 1882
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 183,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 31,
   "A_unsearched_comparisons": 3730,
   "B_decisions": 164,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 31,
   "B_unsearched_comparisons": 3508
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

<sub>agentmaco · 커밋 ed1ec362 · 2026-12-07T01:45:36+09:00 → 2026-12-07T02:18:41+09:00</sub>
