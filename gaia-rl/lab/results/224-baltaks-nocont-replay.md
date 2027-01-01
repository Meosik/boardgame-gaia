# 224-baltaks-nocont-replay — 실패

E915 ⏩(토론 2/2 뒤 사용자 「계속해」). 222에서 실패한 발타크 좌석(221 런 pair-001/game-0-A23 s1, B팔)을 lab/scratch_221_replay.py로 두 번 재생. ① prefix: 08edbc0 이전 동작(개막 예산 _budget_pays가 발타크 가이아포머 QIC 무시)으로 재생하고 실패 롤아웃을 runs/lab-224-baltaks-nocont-replay/prefix에 덤프 → 덤프마다 lab/scratch_223_nocont.py(좌석 · 개막 목표를 덤프에서 읽음)로 같은 상태에서 가이아포머 QIC 0 vs 실제를 비교. ② 고친 코드로 같은 좌석 재생. 판정(토론 1/1 · 2/2): 덤프가 있고 'without gaiaformer QIC' 줄이 select_action -> None, 'with gaiaformer QIC' 줄이 수 번호면 222도 같은 원인 확정; ①이 실패하지 않거나(탐색 시간 차로 재현 안 됨) 덤프에서 두 줄이 같으면 같은 원인 미확정. ②가 agree = decisions로 끝까지 가면 「고친 뒤 재발 없음」(같은 원인의 증거로는 안 씀 — 재생은 기록된 수를 따라가고 내부 탐색 경로 일치는 안 봄). 223 덤프는 같은 검사로 확인됨(0: 열린 수 없음 · None, 실제: [42] · 42). 예상 ≈5–10분, 제한 1시간.

종료 코드 1

```
    search(self.env, snapshot, self.memory, publish, **kwargs)
  File "/home/sohegi/projects/gaia-lab/gaia-rl/tools/teacher_patches.py", line 6382, in search
    result = inner_search(env, snapshot, memory, publish_tie, *args, **kwargs)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/tools/teacher_patches.py", line 2675, in search
    result = inner_search(env, snapshot, memory, publish_value_max, *args, **kwargs)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/baseline-teacher-20260917/four_factions/preparation.py", line 692, in search
    comparison = (rollout(env, snapshot, first, goal, policies, hard_deadline, capture_r1=True)
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/tools/teacher_patches.py", line 2381, in rollout
    return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/tools/teacher_patches.py", line 9322, in rollout
    return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/tools/teacher_patches.py", line 9222, in rollout
    return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/tools/teacher_patches.py", line 10664, in rollout
    plan = inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/tools/teacher_patches.py", line 10482, in rollout
    return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/tools/teacher_patches.py", line 10598, in rollout
    return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/tools/teacher_patches.py", line 10406, in rollout
    return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/tools/teacher_patches.py", line 2349, in rollout
    return inner_rollout(env, snapshot, first, goal, policies, deadline, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/tools/teacher_patches.py", line 458, in rollout
    return rollout.__wrapped__(env, snapshot, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sohegi/projects/gaia-lab/gaia-rl/baseline-teacher-20260917/four_factions/preparation.py", line 555, in rollout
    raise ValueError('No eligible continuation; do not silently pass')
ValueError: No eligible continuation; do not silently pass
```

<sub>agentmaco · 커밋 221a48c1 · 2027-01-02T00:05:16+09:00 → 2027-01-02T00:05:22+09:00</sub>
