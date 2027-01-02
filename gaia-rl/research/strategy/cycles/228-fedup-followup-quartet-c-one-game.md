# Cycle 228 — teacher-current (E926 고침 뒤) 관찰 한 판 — fed_up 후속 누수 실제 판 확인, 6R

A = B = `tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json`(208과 같은 스펙, 기본 스택에 E926
`teacher_patches.install_fed_up_follow_up` 포함, 78e18fa). 고친 부분: QIC→광석 후속 증명과 변환 목적 점수가
fed_up(`_fed_up_out`)이 막는 업그레이드를 목표로 삼지 않음(E925: 208 하드쉬 할라 결정 93–94 연방 안 아카데미). 출처 = 사용자
규칙 12-13 「금지는 계획 쪽 고침과 같이」 · 12-17 fed_up 모든 라운드. Queued 2027-01-02 by E927(⏩, 코덱스 이상 없음 + 메모 1, 토론 1/1).
Pre-registered verdict(관찰, A/B 아님): 건강 = 완주 1/1, 오류 · 폴백 0, federation_token_counts에 'skipped … no longer replay' 없음 ·
4종족 'in 1 seat-games', fedup_violations에 'replay diverged' 없음(하나라도 어기면 집계 무효). 228 TOTAL violations 0 →
「E926 고침 뒤 fed_up 누수 없음」; non_lab · over_cap · outside 중 어느 것이든 > 0 → 그 결정 explain. 연방 수 208 대비는 참고.
하드쉬 할라 · 제노스 · 엠바스 · 테란, 시드 quartet-c-60 × 1판(--single), 비교 4 · 상한 15초, 6R, agentmaco, commit 5024b114,
2027-01-02 15:54 → 16:05(10.7분, 빌드 · 재생 2회 포함). Result: lab/results/228-fedup-followup-quartet-c-one-game.md.

**Health: clean.** 완주 1/1, 종료 0, 오류 · 시간 초과 0, 폴백 시간 초과 0(결정 A 159 · B 160 — --single이라 A/B는 좌석 표시일 뿐).
federation_token_counts: 4종족 모두 'in 1 seat-games'(건너뛴 판이 있었다면 seat-games가 0이 됨). fedup_violations 228 · 208 출력에
'replay diverged' 없음. 결과 페이지는 출력 꼬리만 담아 'skipped' 줄의 부재는 4종족 seat-games 1로 간접 확인(봇 턴 재실행은 권한 거부).

## Charges in rounds 1–3 (the verdict)

해당 없음 — 관찰 한 판, 같은 코드 양 팔. 판정은 fedup_violations 집계(아래).

## Activation (fed_up 위반, `tools/fedup_violations.py`, 228 · 208 같은 환경)

| 판 | 종족 | 연방 안 업그레이드 | non_lab | lab_ok | over_cap | outside |
|---|---|---:|---:|---:|---:|---:|
| 228(고친 뒤) | 하드쉬 할라 | 2 | 0 | 2 | 0 | 0 |
| 228 | 테란 | 1 | 0 | 1 | 0 | 0 |
| **228 TOTAL violations** | | | | | | **0** |
| 208(고치기 전) | 하드쉬 할라 | 2 | **1**(결정 94 아카데미) | 1 | 0 | 0 |
| 208 | 제노스 | 1 | 0 | 1 | 0 | 0 |
| **208 TOTAL violations** | | | | | | **1** |

228 lab_ok 셋: 결정 74 하드쉬 할라 트와일라잇 무료 연구소(1,-2) · 192 테란 연구소(-1,-1) · 242 하드쉬 할라 연구소(-6,0) —
모두 허용된 교역소→연구소 예외, 좌석별 2번째 이하, 연방 밖 업그레이드 후보 없음. 208의 결정 94 non_lab 1건이 예상대로 잡혔고(도구 확인),
228에서는 같은 좌표 1,-2가 연구소(lab_ok)로 남고 아카데미는 없음.

연방 결성(federation_token_counts --list, 참고 · 판정 아님): 하드쉬 할라 3(R1 · R4 · R5, 모두 7VP+6돈) · 엠바스 2 · 테란 2 · 제노스 2
(208: 2 · 1 · 1 · 2). 한 판이고 E926 이후 판이 결정 94부터 갈라지므로 인과 주장 없음.

## Reading (HANDOFF 1 order)

- fed_up 누수: 사전 등록 분기 「TOTAL 0 → E926 고침 뒤 누수 없음」에 해당. ② 발동: 208의 같은 좌석 같은 좌표에서 아카데미가 사라짐,
  도구는 208의 non_lab 1을 같은 환경에서 다시 잡아 측정 경로가 살아 있음을 보임. ① 한 판이라 「다른 경로의 누수가 없다」까지는 말하지 않음
  — 이 시드의 좌석 넷에서만 0.
- 연방 수: 하드쉬 할라가 이 시드에서 PPO 관문(≥3, 사용자 12-30) 처음 충족, 나머지 셋은 2. ① 한 판 · 판이 갈라진 뒤라 잡음과 구분 불가.
  E898–E901의 주 병목(전력 부족)은 이 고침과 무관.
- 검수: 결과 페이지에 `## 검수` 절 없음(검수 미실행 또는 결과 페이지에 안 붙음) — 기록은 막지 않음.

코드 · 배포 변경 없음. lab 큐 비어 있음.

## Proposal (user decision, nothing queued)

- (ㄱ) 기존 관문 판 206 · 207 · 209 · 210(고치기 전)에 fedup_violations만 재생 — 208 밖에도 연방 안 업그레이드 누수가 있었는지(있으면 그 결정
  explain, QIC 후속 경로인지 다른 경로인지). command, 판 4개 재생 ≈10분, 새 판 없음.
- (ㄴ) 다른 시드 관찰 한 판(고친 뒤) — (ㄱ)에서 위반이 나온 시드만. ≈10분/판.
- (ㄷ) 관문 본줄기 복귀: 전력 부족(E898–E901) 갈래 — 사용자 답 대기 E899 (ㅂ)(ㅅ)(ㄹ)(ㅇ) 등.
Bot recommendation: (ㄱ) → 위반 있으면 explain · (ㄴ), 없으면 fed_up 갈래 닫고 (ㄷ).
