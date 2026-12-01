# 151d-fedform-one-game — 완료

fed_progress3(가중치 2) + 결성 손해 보정(8f8676d) 한 판 관찰(사용자 12-01 「그렇게 해」, 이론 단계 한 판 예외; 151b는 보정 전이라 시작 전에 뺌). 150b와 같은 시드 · 명령, 공장만 ..._gather3_fedprog2. 151c 테스트가 실패하면 이 판은 무효. 광산 비교 보장 없음. 판정 없음(관찰). 볼 것(정리 턴): ① 완주 ② 좌석별 연방 수(목표 ≥3, E406; 150b 1 · 2 · 1 · 2) · 결성 라운드 ③ R1–3 광산 수 · R4 시작 건물 전력(150b 8 · 9 · 9 · 8) ④ 4파워 타일 선택 ⑤ 최종 VP · 1–3R 충전(참고). 건강: 종료 코드 0, 오류 · 타임아웃 0, 최대 결정 시간. 예상 ≈1–2시간, 제한 4시간.

종료 코드 0

```
{"game": "runs/lab-151d-fedform-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 51, "1": 68, "2": 99, "3": 122}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 50 / 0 |
| Firaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 43 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 42 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 72 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 93 / 114 |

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
   "A_decisions": 80,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 50,
   "A_unsearched_comparisons": 5071,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Firaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 67,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 43,
   "A_unsearched_comparisons": 6737,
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
   "B_decisions": 65,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 42,
   "B_unsearched_comparisons": 4836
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
   "B_decisions": 99,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 72,
   "B_unsearched_comparisons": 9637
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 147,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 93,
   "A_unsearched_comparisons": 11808,
   "B_decisions": 164,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 114,
   "B_unsearched_comparisons": 14473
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

<sub>agentmaco · 커밋 70b6f95 · 2026-12-01T12:54:02+09:00 → 2026-12-01T13:47:30+09:00</sub>
