# 169-fedroundkeep-toggle-baltaks — 실패

E590 (사용자 2026-12-05 「기본으로 키고 추천대로 한 후 괜찮으면 겜 돌려」; 166 토론 1/1 코덱스 지적 수용): 166에서 165와 수가 갈린 161 발타크 90행 장면(wide)에서 원인 확정. 166 판의 결정 126 직전 상태는 그 판의 전체 수가 기록되지 않아 그대로 되살릴 수 없으므로, 장면 시작 상태를 기록 판에서 되살리고 같은 교사(…_qicore, 비교 4, 시계 없음 = 결정적, 직렬, fed_queue_wide 켬)가 이어 두되 fed_round_keep만 끔/켬으로 바꿈(교사 내부 큐는 같은 교사가 같은 수를 두며 다시 만듦). 교사 seed = 판 seed + k (k 0–2). 좌석의 첫 연방 결성(또는 4R 시작)까지, 좌석 차례마다 수 · 라운드 큐(앞/뒤, fed) · 연방 큐 메모리 · 연방 큐 비교/이김 기록. scratch_fedwide_play.py --keep-toggle. 읽는 법: k마다 끔/켬 수가 처음 갈리는 차례와 그때 두 큐 내용. ① 켬에서 연방 결성이 라운드 큐 안 자기 순서로 밀리고(끔은 연방 큐가 끼어들어 먼저 결성) 그 차례 전까지 수가 같으면 「fed_round_keep이 166의 순서를 고르게 함」 확인 ② k 모두 끔/켬 같으면 「169 조건(시계 없음 · 직렬)에서는 효과 미관측, 165 · 166 차이의 원인은 미확정」까지만(60초 · 병렬 조건의 효과는 배제 못 함, E590 토론 2 수용) ③ 첫 갈림이 연방 큐와 무관한 차례면 표시만. 성능(충전) 비교는 그다음 일. 결과가 깨끗하고 ①이거나 해가 없으면(오류 0, 선언 앞 이상한 수 없음) 사용자 지시대로 fed_round_keep 켠 공장 `…_qicore_fedround`로 한 판(163 판 설정) 큐. 관찰, 채택 판정 아님. 167 · 168 다음. 예상 30–60분, 제한 3시간.

종료 코드 1

```
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

161 90 BalTaks keep 0 k 0 ERROR           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py", line 302, in toggle
    teacher = make_teacher(result['seed']+k, max_seconds=None)
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

161 90 BalTaks keep 0 k 1 ERROR           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py", line 302, in toggle
    teacher = make_teacher(result['seed']+k, max_seconds=None)
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

161 90 BalTaks keep 0 k 2 ERROR           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py", line 302, in toggle
    teacher = make_teacher(result['seed']+k, max_seconds=None)
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

161 90 BalTaks keep 1 k 0 ERROR           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py", line 302, in toggle
    teacher = make_teacher(result['seed']+k, max_seconds=None)
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

161 90 BalTaks keep 1 k 1 ERROR           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py", line 302, in toggle
    teacher = make_teacher(result['seed']+k, max_seconds=None)
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

161 90 BalTaks keep 1 k 2 ERROR           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py", line 302, in toggle
    teacher = make_teacher(result['seed']+k, max_seconds=None)
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

k where moves differ before the first federation: 0 of 0
```

지표

```json
{
 "errors": 6,
 "rows": [
  {
   "game": "161",
   "row": 90,
   "faction": "BalTaks",
   "keep": 0,
   "k": 0,
   "error": "Traceback (most recent call last):\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 565, in <module>\n    main()\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 508, in main\n    print(json.dumps(toggle(**json.loads(args.tog))))\n                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 302, in toggle\n    teacher = make_teacher(result['seed']+k, max_seconds=None)\n                           ~~~~~~~~~~~~~~^~\nTypeError: can only concatenate str (not \"int\") to str\n"
  },
  {
   "game": "161",
   "row": 90,
   "faction": "BalTaks",
   "keep": 0,
   "k": 1,
   "error": "Traceback (most recent call last):\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 565, in <module>\n    main()\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 508, in main\n    print(json.dumps(toggle(**json.loads(args.tog))))\n                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 302, in toggle\n    teacher = make_teacher(result['seed']+k, max_seconds=None)\n                           ~~~~~~~~~~~~~~^~\nTypeError: can only concatenate str (not \"int\") to str\n"
  },
  {
   "game": "161",
   "row": 90,
   "faction": "BalTaks",
   "keep": 0,
   "k": 2,
   "error": "Traceback (most recent call last):\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 565, in <module>\n    main()\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 508, in main\n    print(json.dumps(toggle(**json.loads(args.tog))))\n                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 302, in toggle\n    teacher = make_teacher(result['seed']+k, max_seconds=None)\n                           ~~~~~~~~~~~~~~^~\nTypeError: can only concatenate str (not \"int\") to str\n"
  },
  {
   "game": "161",
   "row": 90,
   "faction": "BalTaks",
   "keep": 1,
   "k": 0,
   "error": "Traceback (most recent call last):\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 565, in <module>\n    main()\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 508, in main\n    print(json.dumps(toggle(**json.loads(args.tog))))\n                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 302, in toggle\n    teacher = make_teacher(result['seed']+k, max_seconds=None)\n                           ~~~~~~~~~~~~~~^~\nTypeError: can only concatenate str (not \"int\") to str\n"
  },
  {
   "game": "161",
   "row": 90,
   "faction": "BalTak
```

<sub>agentmaco · 커밋 40072a3d · 2026-12-05T18:15:01+09:00 → 2026-12-05T18:16:05+09:00</sub>
