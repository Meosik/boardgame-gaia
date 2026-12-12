# 181-place-own3-one-game — 완료

E635(사용자 「규칙표 만들고 그거 대로만 배치해 부스터까지. 그 후 own3 적용해」): 180과 같은 조건(쿼텟 a, quartet-a-77579, 네 좌석 같은 교사 --single, 비교 8 · 60초 상한 · 2프로세스, 4R 시작 종료)에서 teacher_current + place_rules(시작 건물을 규칙표 `research/strategy/placement-rules-20261212.md`대로, 롤아웃 없음; 부스터는 이미 티어표) + own3. 사전 등록(판정 없음, 확인 한 판): ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0 ② 활성 — 배치 결정 전부 switch_hits place_rules, 배치 결정 시간 < 1초(180 R0 중앙 5.6 · 179 53.5) ③ 1–3R 결정 시간 p90 ≤ 20초 유지(180: 17.4) ④ 배치 자리와 키 기록(`lab/scratch_635_place.py` 재계산과 같아야 함). 예상 ≈15분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-181-place-own3-one-game-engine/gaia_rl/__init__.py a6999173086c7931a68ffe8b05ac061dd09f02d1768b631cc61a781d4b302043
{"game": "runs/lab-181-place-own3-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 7, "1": 2, "2": 2, "3": 15}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Firaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 10 |
| Ivits | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 12 |
| Lantids | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 10 / 0 |
| Nevlas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 7 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 17 / 22 |

```

<sub>agentmaco · 커밋 019b0d04 · 2026-12-12T17:08:01+09:00 → 2026-12-12T17:13:47+09:00</sub>
