# 153-banblock-one-game — 완료

금지 규칙 막기(E432, a743928) 한 판 관찰(사용자 12-02 「돌려.」, 이론 단계 한 판 예외). 152와 같은 시드 · 명령 · 공장(…_fedfirst_fedtokens) — 코드만 다름: building_limits · academy_kind가 금지 후보를 전부 BLOCKED(탐색 root-N · 계획도 못 고름), 파이락 아카데미 금지 R1–3(이전 R6, 순서 바꾸기). 테스트 235 OK(봇 턴). 판정 없음(관찰). 볼 것(정리 턴): ① 완주 ② 파이락: R1–3 아카데미 0인지, 의회 지은 라운드 · 능력(연구소→교역소) 사용 수(152: 의회 없음 · 0, R3 아카데미 · R6 QIC 아카데미), 교역소 수 R1–R4(152: R2–R5 0개) ③ 다른 금지(BalTaks 의회 ≤R5 · 이타 QIC 아카데미)가 막혔는지 ④ 152 대비 좌석별 연방 수 · 최종 건물 전력 · 최종 VP · 1–3R 충전(참고, 한 판). 건강: 종료 코드 0, 오류 · 타임아웃 0, `No eligible continuation` 없음. 예상 ≈1–2시간, 제한 4시간.

종료 코드 0

```
{"game": "runs/lab-153-banblock-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 120, "1": 83, "2": 86, "3": 87}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 58 / 0 |
| Firaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 58 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 49 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 61 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 116 / 110 |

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
   "A_decisions": 84,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 58,
   "A_unsearched_comparisons": 7522,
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
   "A_decisions": 83,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 58,
   "A_unsearched_comparisons": 6833,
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
   "B_decisions": 76,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 49,
   "B_unsearched_comparisons": 6644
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
   "B_decisions": 75,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 61,
   "B_unsearched_comparisons": 8769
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
   "A_unsearched_decisions": 116,
   "A_unsearched_comparisons": 14355,
   "B_decisions": 151,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 110,
   "B_unsearched_comparisons": 15413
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

<sub>agentmaco · 커밋 e3d8abf · 2026-12-02T02:53:46+09:00 → 2026-12-02T03:50:39+09:00</sub>
