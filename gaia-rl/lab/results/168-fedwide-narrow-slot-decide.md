# 168-fedwide-narrow-slot-decide — 실패

E587 (ㄱ') (165 토론 1/1 코덱스 지적 ① 수용 → ⏩, 코덱스 이상 없음 뒤 진행; 사용자 2026-11-13 「codex 이상 없으면 추천대로 진행해」): 165에서 좁은 큐가 이겼던 두 네블라 장면(162 70행 · 163 66행, 장면 결정 = 165에서 좁은 큐가 이긴 그 차례, 두 팔의 상태가 같은 곳)에서 같은 상태 · 같은 교사 난수 · 같은 계산량으로 narrow(fed_queue_wide 꺼짐, 좁은 큐가 비교 자리) 대 wide(켬, 넓은 큐가 그 자리)의 교사 선택을 비교. scratch_fedwide_play.py --decide: 교사 …_qicore, 비교 4, 시계 없음(budget_teacher.install(4) = 같은 입력이면 같은 결정), 직렬, 교사 seed = 판 seed + k (k 0–4, 팔마다 5번), fed_round_keep 꺼짐. 읽는 법: 장면마다 narrow에서 큐가 이긴 k 수와 wide에서 이긴 k 수, k별로 두 팔이 같은 수를 골랐는지. narrow 큐가 대부분(≥4/5) 이기고 wide에서 그 수(교역소/연구소 → 연방 선언)가 대부분 안 나오면 「좁은 큐를 넓은 큐로 바꾼 것이 165의 차이를 만듦」(후보 교체 영향 확인); narrow도 k에 따라 갈리면(≤3/5) 「시계 없는 조건에서 좁은 큐의 승리가 안정적으로 재현되지 않음」까지만 — 165(60초 제한 · 병렬 2)와 계산 조건이 달라 165 차이의 잡음 여부는 여기서 판정하지 않고 167(같은 설정 반복)과 함께 읽음(E588 토론 1/1 코덱스 지적 수용). k를 바꿔도 결과가 모두 같으면 난수가 이 결정에 안 닿음 = 결정적 비교 한 번으로 읽음. 함께: 비교 후보(plans)의 값, 넓은 큐 수순 대 좁은 큐 수순(narrow_steps), 결정 시간. 관찰, 채택 판정 아님. 166 · 167 다음. 예상 30분 안쪽, 제한 2시간.

종료 코드 1

```
    teacher = make_teacher(result['seed']+k, max_seconds=None)
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

163 66 Nevlas narrow 4 ERROR           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py", line 247, in decide
    teacher = make_teacher(result['seed']+k, max_seconds=None)
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

163 66 Nevlas wide 0 ERROR           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py", line 247, in decide
    teacher = make_teacher(result['seed']+k, max_seconds=None)
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

163 66 Nevlas wide 1 ERROR           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py", line 247, in decide
    teacher = make_teacher(result['seed']+k, max_seconds=None)
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

163 66 Nevlas wide 2 ERROR           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py", line 247, in decide
    teacher = make_teacher(result['seed']+k, max_seconds=None)
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

163 66 Nevlas wide 3 ERROR           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py", line 247, in decide
    teacher = make_teacher(result['seed']+k, max_seconds=None)
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

163 66 Nevlas wide 4 ERROR           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py", line 247, in decide
    teacher = make_teacher(result['seed']+k, max_seconds=None)
                           ~~~~~~~~~~~~~~^~
TypeError: can only concatenate str (not "int") to str

```

지표

```json
{
 "errors": 20,
 "rows": [
  {
   "game": "162",
   "row": 70,
   "faction": "Nevlas",
   "arm": "narrow",
   "k": 0,
   "error": "Traceback (most recent call last):\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 565, in <module>\n    main()\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 505, in main\n    print(json.dumps(decide(**json.loads(args.one))))\n                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 247, in decide\n    teacher = make_teacher(result['seed']+k, max_seconds=None)\n                           ~~~~~~~~~~~~~~^~\nTypeError: can only concatenate str (not \"int\") to str\n"
  },
  {
   "game": "162",
   "row": 70,
   "faction": "Nevlas",
   "arm": "narrow",
   "k": 1,
   "error": "Traceback (most recent call last):\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 565, in <module>\n    main()\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 505, in main\n    print(json.dumps(decide(**json.loads(args.one))))\n                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 247, in decide\n    teacher = make_teacher(result['seed']+k, max_seconds=None)\n                           ~~~~~~~~~~~~~~^~\nTypeError: can only concatenate str (not \"int\") to str\n"
  },
  {
   "game": "162",
   "row": 70,
   "faction": "Nevlas",
   "arm": "narrow",
   "k": 2,
   "error": "Traceback (most recent call last):\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 565, in <module>\n    main()\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 505, in main\n    print(json.dumps(decide(**json.loads(args.one))))\n                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 247, in decide\n    teacher = make_teacher(result['seed']+k, max_seconds=None)\n                           ~~~~~~~~~~~~~~^~\nTypeError: can only concatenate str (not \"int\") to str\n"
  },
  {
   "game": "162",
   "row": 70,
   "faction": "Nevlas",
   "arm": "narrow",
   "k": 3,
   "error": "Traceback (most recent call last):\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 565, in <module>\n    main()\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 505, in main\n    print(json.dumps(decide(**json.loads(args.one))))\n                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/home/sohegi/projects/gaia-lab/gaia-rl/lab/scratch_fedwide_play.py\", line 247, in decide\n    teacher = make_teacher(result['seed']+k, max_seconds=None)\n                           ~~~~~~~~~~~~~~^~\nTypeError: can only concatenate str (not \"int\") to str\n"
  },
  {
   "game": "162",
   "row": 70,

```

<sub>agentmaco · 커밋 cb4812e2 · 2026-12-05T18:08:53+09:00 → 2026-12-05T18:09:58+09:00</sub>
