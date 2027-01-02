# Cycle 226 — 발타크 두 좌석 재생, burn_route_r1 켬 — command, 재생만, R1–R3

A = 기록된 수(221 B팔 · 223 A팔 판, 스위치 없음). B = 같은 좌석을 `lab/scratch_221_replay.py --switch burn_route_r1`로 재생
(E919 판단 · E920 구현 4ff2f76 · dd604e1 · 3d733db: `owner_bans.pa_first_scores` R1 좁은 예외 + `teacher_patches.burn_needless_scores`
「태움 없이 4단계 안에 아카데미가 열리면 태움 금지」; 근거 B11-03 · 사용자 12-16 pa_first · 11-26 · 12-05 · 기본 룰북 파워 태움). Queued 2027-01-02 by E921 ⏩.
Pre-registered verdict: 건강 = 두 재생이 예외 없이 R3 끝까지(‘No eligible continuation’ 0). 발동 읽기: 'root hit burn_route_r1' 수와 R1 줄;
223 기록된 태움 결정에 루트 발동 → 「새 규칙이 루트에서 작동」, former True → 「가이아포머 규칙이 먼저 반환」, 둘 다 없음 → 「루트에선 발동 없음」.
효과 판정 없음(빈도 2건). 좌석: ① 221 런 pair-001/game-0-A23 s1(발타크 B팔) ② 223 런 pair-006/game-1-A13 s3(발타크 A팔, 실패 덤프 판).
agentmaco, 실행 커밋 d1ccd5c1(토론 1/1 고침 785cb015 — 기록된 태움 줄 · 실패 시 종료 1 — 이전), 15:23 → 15:24 (**1분**). Result: lab/results/226-burn-route-replay.md.

**Health: 예외 0, 종료 0 — 단 223 좌석은 R3까지 못 감(기록이 R1 step 40에서 끝남).** ① 222 좌석 35결정 R1–R3 완주(R3 step 107까지), agree 35/35.
② 223 좌석 9결정, agree 9/9 — 원래 판이 R1 step 40에서 worker 종료 1로 끝나(`result.json` complete False, failure_kind error, step 40)
기록된 수가 거기서 끊김 → **예외를 냈던 그 결정(step 40)은 재생되지 않았다**. 사전 등록 「R3 끝까지」는 ①만 충족, ②는 판정 불가.

## 충전 (해당 없음)

command · 재생이라 충전 판정 없음(사전 등록).

## Activation (R1–R3, 재생 좌석)

`scratch_221_replay.py` 집계(결과 페이지):

| 좌석 | 결정 | root hit burn_route_r1 | 가이아포머 규칙(former) | R1 태움 |
|---|---:|---:|---:|---|
| ① 222 (221 pair-001 s1) | 35 | **0** | 1 (R1 step 33 GaiaformerToQic) | step 34 BurnPower 3 고름 = 기록, 루트 발동 burn_floor · own3 · prefilter |
| ② 223 (223 pair-006 s3) | 9 | **0** | 0 | 기록된 R1 수 중 태움 없음(R1 burn chosen 0, agree 9/9라 기록 = 선택) |

- ①: 태움(step 34) → PowerToOre(35) → QicToOre(36) → 아카데미(37)가 기록대로 나옴. burn_needless는 안 막음 = E920 덤프 「222 = 태움 없이는 불가」와 같음.
  pa_first 예외도 이 결정들에선 발동 안 함(step 35 루트 발동 prefilter만) — 이 기록은 221 B팔로 경로가 이미 열려 있던 판. 전체에서 pa_first 루트 발동 1(R1 줄 밖).
- ②: E920 덤프가 「켬 = 태움 금지」를 보인 결정은 step 40(예외 난 결정)이라 기록에 없음. 사전 분기로는 「기록된 태움 결정 없음」 → 세 갈래 어느 쪽도 읽을 수 없음.
- 실행 코드가 785cb015 이전이라 기록 수(recorded_action) 칸이 없지만, 두 좌석 agree 100%라 놓친 기록 태움 없음.

## Reading (HANDOFF 1 order)

- ① noise: 해당 없음(재생). ② activation: 스위치는 켜졌고(switches on 출력) 두 좌석 모두 루트 발동 0 — ①은 발동 안 해야 맞는 좌석(태움 필요),
  ②는 발동해야 할 결정이 기록 밖. ③ scope/구현: **재생 설계 한계** — 223 판은 예외 직전에 끊긴 기록이라, 기록을 따라가는 재생은 문제 결정에 못 닿음.
  새 규칙의 실제 점수 흐름에서의 발동은 여전히 미확인(E920은 덤프 점수 「전부 열림」 확인).
- 건강: 스위치 켠 채 ① 35결정 예외 0 → 켜는 것만으로 생기는 오류는 안 보임(한 좌석). 원래 예외의 뿌리는 E916 a37cda5(예산이 선택지를 안 비움)로 이미 고쳐져 있음.

코드 · 배포 변경 없음, burn_route_r1 꺼진 채(기본), lab 큐 비어 있음.

## 검수

결과 페이지에 검수 절 없음.

## Proposal (user decision, nothing queued)

- (ㄱ) `scratch_221_replay.py`에 `--tail`: 기록을 다 적용한 뒤 다음 차례가 그 좌석이면(223 = step 40, 예외 난 결정) 교사로 한 번 더 고르고
  고른 수를 출력(다음 차례가 다른 좌석이면 그렇다고 출력하고 종료 1). 발동명 `burn_route_r1`은 pa_first 예외(`owner_bans.py:1131`)와
  burn_needless 차단(`teacher_patches.py:4420`)이 같이 쓰므로(토론 1/1), `burn_needless_scores`를 감싸 그 결정의 루트에서 **태움 후보 수 ·
  BURN_NEEDLESS_REASON으로 새로 막힌 태움 후보 수**를 따로 출력. 223 좌석을 스위치 끔/켬 두 번. 판정: 둘 다 예외 0, 켬에서 태움 후보 ≥1이
  전부 burn_needless로 막힘 **그리고** 고른 수가 태움 아님; 끔은 참고(막힘 0 예상). Sonnet 수정 + lab ≈5분.
- (ㄴ) (ㄱ)이 통과하면 burn_route_r1을 발타크 기본에 넣을지 판단(빈도 2건이라 A/B 없이, E919 판단 그대로) — 봇 턴.
- 봇 추천: (ㄱ) → (ㄴ).
