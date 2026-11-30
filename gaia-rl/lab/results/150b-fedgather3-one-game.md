# 150b-fedgather3-one-game — 완료

fed_gather 거리 3 한 판 관찰(사용자 11-30 「3으로 한번 해봐. 연방이 3개 만들어 지는지」, 이론 단계 한 판 예외). 149와 같은 시드 · 명령, 공장만 ..._cutbad_fedspread_gather3(fednav + cut_bad + fed_spread + 연방 밖 우리 건물에서 거리 3 넘는 광산은 가까운 광산이 있으면 뺌; 위성 비용 순위 없음, N=3 가설). 150a 테스트가 실패하면 이 판은 무효. 판정 없음(관찰). 볼 것(정리 턴): ① 완주 여부 ② 좌석별 연방 수(목표 좌석마다 ≥3, E406 게이트) · 남은 연방 토큰 · 라운드별 연방 시점 ③ 149와 나란히 연방 밖 건물 무리 수 · 무리 사이 거리(tools/fed_split.py) ④ fed_gather가 뺀 후보 수 ⑤ 최종 VP · 1–3R 충전(참고). 건강: 종료 코드 0, 오류 · 타임아웃 0, 최대 결정 시간. 예상 ≈2시간, 제한 4시간. 리플레이 게시는 정리 턴 제안.

종료 코드 0

```
{"game": "runs/lab-150b-fedgather3-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 64, "1": 99, "2": 110, "3": 65}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 71 / 0 |
| Firaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 52 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 57 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 51 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 123 / 108 |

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
   "A_decisions": 96,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 71,
   "A_unsearched_comparisons": 8520,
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
   "A_decisions": 75,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 52,
   "A_unsearched_comparisons": 5403,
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
   "B_decisions": 75,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 57,
   "B_unsearched_comparisons": 8676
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
   "B_decisions": 66,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 51,
   "B_unsearched_comparisons": 6691
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 171,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 123,
   "A_unsearched_comparisons": 13923,
   "B_decisions": 141,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 108,
   "B_unsearched_comparisons": 15367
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

<sub>agentmaco · 커밋 f8ea2d6 · 2026-11-30T16:55:39+09:00 → 2026-11-30T17:45:22+09:00</sub>
