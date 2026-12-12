# 180-own3-fixed-one-game — 완료

E631–E632(코덱스 이상 없음 진행): 179 재실행 — 179는 own3가 한 번도 안 켜진 판(E631: 차례 좌석을 current_player 0 고정값으로 읽음 → d0611de active_player로 수정, 9c9218f 충전 대기 상태 제외). 같은 교사 · 같은 조건: teacher_current + own3(비교 8 · 60초 상한 · 2프로세스), 네 좌석 같은 교사(--single), 시드 quartet-a-77579, 4R 시작 종료. 사전 등록(판정은 시간 기준만, 사용자 E629 확정): 1–3R 결정 시간 p90 ≤ 20초면 통과, 초과면 불통과 — 중앙 · 평균 · 최대 · 60초 이상 수, 179(사실상 own3 없음) 1–3R p90 48.4 · 60초 이상 13/156과 나란히. 함께 볼 것: ① 건강(완주, 오류 · 타임아웃 · 폴백 0) ② 활성: switch_hits own3 수(병렬 워커 안 비교는 안 보일 수 있음) · timing.comparisons의 비교 1개 길이 R1–3 중앙(179: 16.6 · 11.8 · 3.2초) ③ 좌석별 1–3R 충전(참고, 판정 아님) ④ 다시보기 게시. 예상 ≈30분, 제한 3시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.06s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-180-own3-fixed-one-game-engine/gaia_rl/__init__.py a6999173086c7931a68ffe8b05ac061dd09f02d1768b631cc61a781d4b302043
{"game": "runs/lab-180-own3-fixed-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 7, "1": 8, "2": 0, "3": 1}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Firaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 11 |
| Ivits | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 14 |
| Lantids | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 8 / 0 |
| Nevlas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 11 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 19 / 25 |

```

<sub>agentmaco · 커밋 972c52f5 · 2026-12-12T15:36:41+09:00 → 2026-12-12T15:47:44+09:00</sub>
