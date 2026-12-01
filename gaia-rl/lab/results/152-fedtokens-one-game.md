# 152-fedtokens-one-game — 완료

fed_tokens(E414, a8b5556) 한 판 관찰(사용자 12-01 「일단 한판 더 돌려. 모두 2연방이 될 때쯤 한번 보지」, 이론 단계 한 판 예외). 151d와 같은 시드 · 명령, 공장만 ..._gather3_fedprog2_fedfirst_fedtokens(151d 대비 fedfirst 메뉴 1번 자리 + fed_tokens 두 가지가 다름 — 토큰 규칙만 단독 공장은 없음). 테스트 215/215 OK(봇 턴). 판정 없음(관찰). 볼 것(정리 턴): ① 완주 ② 좌석별 연방 수 · 결성 라운드(151d 첫 연방 R4–5, 연방 7) ③ 결성 뒤 남은 토큰(그릇 1–3 · 가이아 구역 따로; 151d 0개 4/7) ④ 광석→토큰 · 소각 차단 발동 결정 수 ⑤ R4 시작 · 최종 건물 전력(151d Firaks · Itars 최종 15) ⑥ 모든 좌석이 2연방이 된 첫 행 — 사용자에게 그 프레임 리플레이(없으면 가장 가까운 행과 좌석별 연방 수) ⑦ 최종 VP · 1–3R 충전(참고). 건강: 종료 코드 0, 오류 · 타임아웃 0, 최대 결정 시간(결성 후보 미리보기 비용). 예상 ≈1–2시간, 제한 4시간.

종료 코드 0

```
{"game": "runs/lab-152-fedtokens-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 93, "1": 122, "2": 96, "3": 79}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 62 / 0 |
| Firaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 50 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 57 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 57 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 112 / 114 |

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
   "A_decisions": 86,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 62,
   "A_unsearched_comparisons": 6388,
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
   "A_decisions": 73,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 50,
   "A_unsearched_comparisons": 4837,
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
   "B_decisions": 84,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 57,
   "B_unsearched_comparisons": 6372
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
   "B_decisions": 69,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 57,
   "B_unsearched_comparisons": 8053
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 159,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 112,
   "A_unsearched_comparisons": 11225,
   "B_decisions": 153,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 114,
   "B_unsearched_comparisons": 14425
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

<sub>agentmaco · 커밋 d422813 · 2026-12-01T19:18:27+09:00 → 2026-12-01T20:17:37+09:00</sub>
