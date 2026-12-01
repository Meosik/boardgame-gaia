# Cycle 151a — test only — fed_progress3(3연방 목표 연방 진척, 가중치 2) 단위 테스트, 대국 없음

A = B = 없음(대국 없음). 대상: 0560c68 `teacher_patches.py`의 `fed_progress3` — `federation_progress`를 직접 인접 덩어리마다 전력 문턱(7, Xenos 행성 의회 6)까지
합산, 남은 연방 수(3 − 만든 연방) × 문턱 상한, 4파워 기술 타일 +1(덮이면 없음), 가중치 w = 2(사용자 12-01; 설계는 `cycles/150b-fedgather3-one-game.md` 「연방 진척 항목 재설계」).
공장 스펙 `tools/teacher-a-…-fedspread-gather3-fedprog2-cap60-p2.json`. 큐 이유: 봇 턴 python 실행 불가 → lab에서 실행.
Pre-registered verdict: 없음(건강만) — 종료 코드 0, `test_teacher_patches` 전부 통과(`test_fed_progress3_*` 6개 포함), 실패하면 fedprog2 교사 안 씀.
agentmaco, commit 0560c68, 2026-12-01 12:23:28 → 12:23:39(11초). Result: lab/results/151a-test-fedprog2.md.

**Health: clean.** 종료 코드 0, `Ran 198 tests … OK`(FAIL · ERROR 0). 파일의 `    def test_` 198개(grep -c) = 전부 실행, 150a 192개 + fed_progress3 6개.

## Charges in rounds 1–3 (the verdict)

해당 없음(대국 없음).

## Activation

테스트가 확인한 것(`gaia-rl/tools/test_teacher_patches.py:1014–1068`):
- 두 무리 모두 셈(옛 항: 가장 큰 무리만) · 직접 인접 덩어리는 문턱에서 자름(룰북 p.14), 한 칸 띄면 두 덩어리.
- 4파워 타일: 큰 건물 셋 모두 +1, 고급 기술로 덮이면 원래대로. Xenos 행성 의회 문턱 6.
- 가중치 2에서 연방을 만들 때 진척 감소 = 토큰 값 18/1.5(연방 짓기 중립), 연방 3개 뒤에는 더 세지 않음(테라포밍 5단계 토큰은 연방으로 안 셈).
테스트 로그 꼬리에는 fed_progress3 줄이 안 보이나(출력 잘림) 전체 OK이므로 통과.

## Reading (HANDOFF 1 order)

- ③ 구현: 설계 (1)(2)(3)이 테스트로 고정됨 → fedprog2 공장으로 대국 가능. 실제 판에서 덩어리 판정 · 4파워 타일 선택 과다 여부는 아직 모름(⑤ 대국 필요).
- **토론 1/1 수용(구멍)**: 연방 짓기 중립은 정확히 문턱(7)인 경우만 테스트됨(`test_teacher_patches.py:1051–1056`). 떨어진 덩어리 3 · 3 · 2를 위성으로 묶으면(덩어리마다 ≤7이라 `teacher_patches.py:575` 상한에 안 걸림) 결성 전 18×(8+8)/7 = 41.1충전(27.4점), 결성 뒤 유지분 18 + 토큰 18 = 36충전(24점) → **3.4점 손해**, 문턱 넘는 전력 1당 w × 18/7충전. 교사가 결성을 미룰 수 있음 → 151b 전에 고칠 것. 고치는 법은 부작용이 있어 사용자 결정: 연방 안 건물 전력 − 연방 수 × 문턱(초과분)을 진척으로 계속 인정하면 결성은 중립이 되지만, 연방 옆에 지어 흡수되는 광산 · 연방 안 건물 업그레이드도 진척을 올려 fed_absorb(흡수 광산은 손해, known-bad 37)의 억제가 사라짐.
- 광산 비교 보장(7daf528 설계)은 아직 코드 없음(`teacher_patches.py`에 guarantee 0건) — fedprog2 판은 보장 없이 돈다.

코드 · 배포 변화 없음. lab 큐 비어 있음.

## Proposal (user decision, nothing queued)

- (0) 151b 전에 결성 손해 수정(토론 1/1): (가) 초과분 인정(결성 중립, 흡수 억제 사라짐) (나) 초과분 인정 + 결성 뒤 생긴 흡수 · 업그레이드 전력은 빼기 — 결성 때 전력을 상태에서 못 읽어 연방별 기록이 필요(엔진 또는 교사 쪽 추가) (다) 그대로 둠(문턱 넘는 결성은 실제로 전력 낭비라는 해석). 사용자 선택 → 봇 턴 구현 + 문턱 초과 결성 테스트 + 테스트 큐.
- (ㄱ) 151b 한 판: 150b와 같은 시드 `e362-20388`(Firaks · Itars · BalTaks · Xenos) · 같은 명령, 공장만 fedprog2. 볼 것: 좌석별 연방 수(E406 게이트 ≥3), R1–3 광산 수 · R4 시작 전력(150b 8/9/9/8), 4파워 타일 선택, 1–3R 충전(참고). ≈2시간. 이론 단계라 사용자 확인 필요.
- (ㄴ) 광산 비교 보장(가지치기 뒤 이웃 · 경합 루트 상위 2 + 기타 1, 후보별 로그 · 시간 초과 테스트) 구현 뒤 (ㄱ)과 합쳐 한 판 — 봇 턴 구현 + 테스트 큐 + ≈2시간.
Bot recommendation: (ㄱ) 먼저 — fed_progress3 효과만 따로 보이게; 보장은 그 뒤.
