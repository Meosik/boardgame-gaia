"""lab/discord_claude.py: reply parsing, Discord chunking and the claude command line."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'lab'))
import discord_claude as bot  # noqa: E402


class DiscordClaudeTests(unittest.TestCase):
    def test_reply_reports_refused_tools_and_keeps_the_session(self):
        out = json.dumps({'type': 'result', 'subtype': 'success', 'is_error': False, 'result': '확인했습니다.',
                          'session_id': 'abc', 'permission_denials': [
                              {'tool_name': 'Bash', 'tool_input': {'command': 'docker compose -p gaia restart'}},
                              {'tool_name': 'Bash', 'tool_input': {'command': 'docker compose -p gaia restart'}}]})
        text, session = bot.summarize(out, '', 0)
        self.assertEqual(session, 'abc')
        self.assertIn('확인했습니다.', text)
        self.assertEqual(text.count('docker compose -p gaia restart'), 1)

    def test_non_json_output_is_an_error_without_a_session(self):
        text, session = bot.summarize('', 'boom', 1)
        self.assertIsNone(session)
        self.assertIn('boom', text)

    def test_command_resumes_only_with_a_session_and_never_bypasses_permissions(self):
        model = bot.primary_model()
        fresh, resumed = bot.command('claude', None, model), bot.command('claude', 's1', model, fallback=False)
        self.assertNotIn('--resume', fresh)
        self.assertEqual(resumed[-2:], ['--resume', 's1'])
        self.assertNotIn('--fallback-model', resumed)          # a resumed failure must reach the new-session retry
        self.assertTrue(bot.failed_early('{"is_error": true, "num_turns": 1, "result": "Prompt is too long"}', 1))
        self.assertFalse(bot.failed_early('{"is_error": false, "num_turns": 5, "result": "ok"}', 0))
        self.assertEqual(fresh[fresh.index('--permission-mode')+1], 'dontAsk')
        settings = json.loads(bot.SETTINGS.read_text())['permissions']
        self.assertIn('Bash(docker compose -p gaia up:*)', settings['deny'])
        self.assertIn('Read(**/.env)', settings['deny'])

    def test_chunks_fit_discord_and_keep_fences_closed(self):
        parts = bot.chunks('a\n```\n' + '\n'.join(['x' * 80] * 60) + '\n```\nb', size=500)
        self.assertGreater(len(parts), 1)
        self.assertTrue(all(len(p) <= 520 and p.count('```') % 2 == 0 for p in parts))

    def test_only_the_experiment_name_is_taken_from_a_result_notice(self):
        self.assertEqual(bot.finished_experiment('✅ # 029-search4-h2-cap20 — 완료\n\n표...'), '029-search4-h2-cap20')
        self.assertIsNone(bot.finished_experiment('⚠️ 실험 실패: **029**'))
        self.assertIsNone(bot.finished_experiment('✅ # rm -rf ~ — 완료'))
        prompt = bot.review_prompt('029-search4-h2-cap20')
        self.assertIn('lab/results/029-search4-h2-cap20.md', prompt)
        self.assertIn('큐에 넣지 않는다', prompt)   # wording since af5caa65 (2026-11-13)

    def test_memo_only_needs_a_memo_tag_and_no_blocking_item(self):
        self.assertTrue(bot.memo_only('1. [메모] 범위 확인\n2. [메모] 표현'))
        self.assertFalse(bot.memo_only('1. [메모] 범위\n2. [막음] 수치 틀림'))
        self.assertFalse(bot.memo_only('1. 수치가 틀렸다'))                      # untagged = blocking
        self.assertFalse(bot.memo_only('1. [메모] 범위\n2. 태그 없는 지적'))
        self.assertFalse(bot.memo_only(''))
        self.assertFalse(bot.memo_only(None))
        # debate 1/1: the tag must open the item, unindented lines outside an item block
        self.assertFalse(bot.memo_only('1. [메모] 범위 확인\n- 수치가 틀림'))
        self.assertFalse(bot.memo_only('1. 범위 확인 [메모]'))
        self.assertFalse(bot.memo_only('수치가 틀림\n1. [메모] 범위'))
        self.assertTrue(bot.memo_only('1. **[메모]** 범위 확인\n   근거 `a.py:3`\n\n2. [메모] 표현'))

    def test_memo_messages_are_not_objections_and_reach_the_proceed_prompt(self):
        rows = [(False, True, '🔍 코덱스(m): 이상 없음', 3), (False, True, '📝 코덱스(m) 메모 — 진행은 막지 않음\n1. [메모] 시드 확인', 2),
                (True, False, '답\n⏩ 진행: X', 1)]
        self.assertEqual(bot.objections_from(rows), '')
        rows5 = [(a, b, c, d, False) for a, b, c, d in rows]
        self.assertEqual(bot.codex_memos(rows5), '1. [메모] 시드 확인')
        self.assertEqual(bot.codex_memos([(True, False, 'x', 9, False), *rows5]), '')   # after this bot's newer reply: none
        self.assertEqual(bot.proceed_prompt('⏩ 진행: X'), bot.proceed_prompt('⏩ 진행: X', ''))
        self.assertNotIn('코덱스 메모', bot.proceed_prompt('⏩ 진행: X'))
        with_memo = bot.proceed_prompt('⏩ 진행: X', '1. [메모] 시드 확인')
        self.assertIn('코덱스 메모(진행은 막지 않음', with_memo)
        self.assertTrue(with_memo.endswith('1. [메모] 시드 확인\n'))


if __name__ == '__main__':
    unittest.main()
