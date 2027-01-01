H = 'gaia-rl/lab/HANDOFF.md'; A = 'gaia-rl/lab/HANDOFF-archive.md'
L = open(H).read().split('\n')
e = ("- E913(2027-01-01 17:10) **E899 (ㅇ) 자료 찾기 + 설계 초안**(사용자 「대기말고 다른 것」 → 코덱스 이상 없음 ⏩, 메모 2건 반영) → `research/strategy/fed-prebuild-r4r5-design.md`(문서만, 코드 · 게임 없음). "
     "이미 있는 부품: fed_next(다음 연방 계획 · 비교 자리, 점수 할인은 사용자 E858 fed_progress_fixed로 꺼짐) · fed_site · fed_refill · fed_adjacent · fed_up. "
     "자료: 사용자 11-27(미리 정함, 인접 밖 전력 3–4에 시작) · SH03-S17/S19/S21 · B17-S07(하드쉬 할라 R4–R5 교역소 스윙) · B07-S11 · PG22-S19; **둘째 · 셋째 연방 라운드 시점의 직접 자료는 못 찾음(자료 없음)**. "
     "초안 A(총량 부족 11좌석) `fed_prebuild`: R4–R5 연방 < 3이고 다음 계획 전력 모자랄 때 전력 1당 가장 싼 건설 · 업그레이드를 비교 자리에(순서만, 점수 규칙 E858 안 건드림), 패스 대신 한 번 비교; 비용 환산은 임시(자료 없음). "
     "초안 B(쌓임 4좌석, 코덱스 메모 1): B1 전력 보너스 타일 가치를 밖 건물 몫만; 하드쉬 할라 연방 안 2→4는 fed_up 누락 의심 → 먼저 explain. "
     "측정(코덱스 메모 2): 206–210과 같은 조건 다섯 시드 6R 20좌석 FormFederation 재측정(연방 3개 이상 2/20 기준). "
     "**사용자 답 대기(큐 안 넣음)**: (ㄱ) 208 하드쉬 할라 연방 안 업그레이드 explain(봇 턴) (ㄴ) A · B1 구현(기본 꺼짐, 테스트, 봇 턴) (ㄷ) 20좌석 6R 재측정(≈30분); 봇 추천 (ㄱ) → (ㄴ) → (ㄷ), 223 결과와 독립.")
i = next(i for i, l in enumerate(L) if l.startswith('- E912('))
L.insert(i, e)
i890 = next(i for i, l in enumerate(L) if l.startswith('- E890('))
e890 = L.pop(i890)
s = '\n'.join(L)
old = 'E889는 E912 때 이동.'
assert old in s
s = s.replace(old, 'E889는 E912 때, E890은 E913 때 이동.', 1)
old = '사용자 답 대기: E912 (ㄱ)'
assert old in s
s = s.replace(old, '**E913: 둘째 · 셋째 연방 R4–R5 사전 건물 설계 초안(fed-prebuild-r4r5-design.md)**. 사용자 답 대기: E913 (ㄱ)(ㄴ)(ㄷ) · E912 (ㄱ)', 1)
open(H, 'w').write(s)
arc = open(A).read().rstrip('\n')
arc += "\n\n## 5a E890 (2027-01-01 HANDOFF 5a에서 그대로 이동, E913 커밋 때)\n\n" + e890 + "\n"
open(A, 'w').write(arc)
print('ok')
