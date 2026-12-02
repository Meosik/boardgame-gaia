# 154-gaia4-targetmine-one-game — 완료

발타크 가이아 4 먼저 + 광산 비교 자리 한 판 관찰(사용자 12-02 「돌려」, 이론 단계 한 판 예외; HANDOFF E459). 153과 같은 시드 · 예산(비교 4, 60초), 공장은 …_fedtokens → …_fedtokens_fedup2_targetmine. 153 뒤 달라진 것 전부가 함께 들어감: gaia4_first(E448 · E455 · E457 · E458, 이클립스 연구 행동 포함), track_first(전 종족 R1–2 목표 트랙, E449), fed_up_cap 2(E419), target_mine(발타크, E453 · E454), menu_tie · blocked_reasons 기록(E435). 그래서 153과의 차이를 한 규칙의 효과로 돌리지 않는다. 테스트 244 OK(봇 턴). 판정 없음(관찰). 볼 것(정리 턴): ① 완주 ② 발타크가 가이아 4를 찍은 라운드(153: R5, 목표 R1 · 늦어도 R2)와 경로(연구 · 연구소/아카데미 타일 · 이클립스 행동), 못 찍으면 막힌 결정과 그때 자원 ③ gaia4_first 발동: 광석 파워 행동 · 소각 · 이클립스 행동이 앞섰는지와 실제로 골랐는지, 지식 파워 행동 사용 ④ 발타크 광산: 라운드별 신축 수(153: R3–R5 0), target-mine이 비교에 든 결정 수 · 이긴 수 ⑤ 다른 종족 R1–2 목표 트랙 도달 ⑥ 153 대비 좌석별 연방 수(153 합 6) · 1–3R 충전 · 최종 VP(120 · 83 · 86 · 87)는 참고, 한 판. 건강: 종료 코드 0, 오류 · 타임아웃 0, `No eligible continuation` 없음. 예상 ≈1–2시간(153은 57분), 제한 4시간.

종료 코드 0

```
{"game": "runs/lab-154-gaia4-targetmine-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 75, "1": 73, "2": 90, "3": 114}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 45 / 0 |
| Firaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 37 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 49 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 64 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 82 / 113 |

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
   "A_decisions": 72,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 45,
   "A_unsearched_comparisons": 4705,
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
   "A_decisions": 47,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 37,
   "A_unsearched_comparisons": 5424,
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
   "B_decisions": 68,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 49,
   "B_unsearched_comparisons": 6379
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
   "B_unsearched_decisions": 64,
   "B_unsearched_comparisons": 9309
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 119,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 82,
   "A_unsearched_comparisons": 10129,
   "B_decisions": 149,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 113,
   "B_unsearched_comparisons": 15688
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

<sub>agentmaco · 커밋 65848a1 · 2026-12-02T21:33:34+09:00 → 2026-12-02T22:30:31+09:00</sub>
