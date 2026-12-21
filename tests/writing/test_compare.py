"""Offline tests for the live writing harness. Run: python3 -m unittest discover -s tests/writing"""
from contextlib import redirect_stderr
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

from compare import execute, response

CLAUDE_DENIAL = {"tool_name": "Bash", "tool_input": {"command": "cat draft.md"}}
AGY_DENIAL = {"action": "command", "display_name": "Bash"}
DRAFT = "# 정렬 문제\n\n오래된 클립이 새 클립보다 위에 보였다.\n\n새 클립도 위에 보였다.\n"
EDIT = {"file": "draft.md", "seen": "오래된 클립이", "replace": ["위에 보였다", "아래에 보였다"]}
FAKE = """
import json, pathlib, sys, time
for step in json.loads(pathlib.Path(sys.argv[0]).with_name("plan.json").read_text()):
    if isinstance(step, str):
        for _ in range(500):
            if step in pathlib.Path("draft.md").read_text(encoding="utf8"):
                break
            time.sleep(0.01)
        else:
            sys.exit(3)
    else:
        print(json.dumps(step), flush=True)
"""


def claude(result="done", is_error=False, denials=()):
    return {"type": "result", "is_error": is_error, "result": result, "permission_denials": list(denials)}


def agy(answer="done", status="SUCCESS", denials=()):
    return {"event": "result", "result": {"status": status, "response": answer, "denied_actions": list(denials)}}


class Response(unittest.TestCase):
    def parse(self, tool, event):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            path.write_text(json.dumps(event) + "\n", encoding="utf8")
            return response(tool, path)

    def test_a_denial_alone_is_not_a_problem(self):
        self.assertEqual(self.parse("claude", claude(denials=[CLAUDE_DENIAL])), ("done", [], [CLAUDE_DENIAL]))
        self.assertEqual(self.parse("agy", agy(denials=[AGY_DENIAL])), ("done", [], [AGY_DENIAL]))

    def test_an_error_or_empty_answer_is_a_problem(self):
        events = [
            ("claude", claude(is_error=True)), ("claude", claude(result=" ")),
            ("agy", agy(status="ERROR")), ("agy", agy(answer="")),
        ]
        for tool, event in events:
            with self.subTest(tool=tool, event=event):
                self.assertTrue(self.parse(tool, event)[1])


class Execute(unittest.TestCase):
    """The fake CLI prints each event in plan.json. A text step waits for that text in draft.md and exits 3 without it."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.work, self.home, self.bin, self.runs = root / "blog", root / "private", root / "bin", root / "runs"
        self.work.mkdir()
        self.bin.mkdir()
        (self.work / "draft.md").write_text(DRAFT, encoding="utf8")
        for tool in ("codex", "claude", "agy"):
            (self.bin / tool).write_text(f"#!{sys.executable}\n{FAKE}", encoding="utf8")
            (self.bin / tool).chmod(0o755)
        path = f"{self.bin}{os.pathsep}{os.environ['PATH']}"
        patch = mock.patch.dict(os.environ, {"HOME": str(root), "PATH": path})
        patch.start()
        self.addCleanup(patch.stop)

    def run_fake(self, tool, plan, name="run", **options):
        (self.bin / "plan.json").write_text(json.dumps(plan), encoding="utf8")
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            record = execute(tool, self.work, self.home, self.runs / name, "prompt", **options)
        return record, stderr.getvalue()

    def test_default_arguments_match_phase_two(self):
        work, home = str(self.work), str(self.home)
        claude_tail = [
            "--model", "claude-opus-5-5", "--effort", "high", "--settings", '{"fastMode":false}',
            "--verbose", "--output-format", "stream-json", "-p",
        ]
        claude_head = [
            "--setting-sources", "", "--allowedTools", "Bash(python3 *)", "--strict-mcp-config",
            "--no-session-persistence", "--tools", "Read,Glob,Grep,Edit,Write,Bash", "--permission-mode",
        ]
        reads = f'"command(ls)", "command(ls -la)", "command(ls -la {work})", "command(pwd)"'
        expected = {
            ("codex", True, False): [
                "codex", "exec", "-c", f'projects."{work}".trust_level="trusted"',
                "-c", "skills.bundled.enabled=false", "-c", "skills.config=[]", "--ignore-user-config",
                "--disable", "apps", "--disable", "plugins", "--disable", "hooks", "--no-subagents",
                "--ephemeral", "--skip-git-repo-check", "-s", "workspace-write", "-m", "gpt-6.3-astra",
                "-c", 'model_reasoning_effort="high"', "--json", "--add-dir", home,
            ],
            ("claude", True, False): [
                "claude", "--plugin-dir", f"{work}/.agents", *claude_head, "acceptEdits", *claude_tail,
            ],
            ("claude", False, True): ["claude", *claude_head, "auto", *claude_tail],
            ("agy", True, False): [
                "agy", "--add-dir", home, "--no-server",
                "--settings", '{"permissions": {"allow": [' + reads + "]}}", "--sandbox", "--mode", "auto",
                "--model", "gemini-4-neon-high", "--output-format", "stream-json", "--print-timeout", "180s", "-p",
            ],
        }
        plan = [
            {"type": "item.completed", "item": {"type": "agent_message", "text": "done"}},
            claude(), agy(),
        ]
        for (tool, installed, auto), args in expected.items():
            with self.subTest(tool=tool, installed=installed, auto=auto):
                name = f"{tool}-{installed}-{auto}"
                record, _ = self.run_fake(tool, plan, name, installed=installed, auto=auto)
                self.assertEqual(record["args"], args)
                with_agents, _ = self.run_fake(tool, plan, name + "-agents", installed=installed, auto=auto,
                                               subagents=True)
                if tool == "codex":
                    args = ["--subagents" if arg == "--no-subagents" else arg for arg in args]
                if tool == "claude":
                    args = [arg + ",Agent" if arg.startswith("Read,") else arg for arg in args]
                self.assertEqual(with_agents["args"], args)

    def test_denials_are_recorded_without_failing_the_run(self):
        record, stderr = self.run_fake("claude", [claude(denials=[CLAUDE_DENIAL])])
        saved = json.loads((self.runs / "run/record.json").read_text(encoding="utf8"))
        self.assertEqual(record["denials"], [CLAUDE_DENIAL])
        self.assertEqual(saved["denials"], [CLAUDE_DENIAL])
        self.assertEqual(len(stderr.splitlines()), 1)
        self.assertIn(str(self.runs / "run"), stderr)
        with self.assertRaises(RuntimeError):
            self.run_fake("claude", [claude(is_error=True)], "error")

    def test_author_edit_lands_while_the_cli_runs(self):
        read = {"type": "user", "message": {"content": [{"type": "tool_result", "content": DRAFT}]}}
        record, _ = self.run_fake("claude", [read, read, "아래에 보였다", claude()], author_edit=EDIT)
        edited = DRAFT.replace("위에 보였다", "아래에 보였다", 1)
        self.assertTrue(record["author_edit"])
        self.assertEqual(record["inputs"]["draft.md"], DRAFT)
        self.assertEqual(record["files"]["draft.md"], edited)
        self.assertEqual((self.work / "draft.md").read_text(encoding="utf8"), edited)

    def test_timeout_stops_the_cli_and_keeps_the_record(self):
        with self.assertRaises(RuntimeError):
            self.run_fake("claude", ["never"], author_edit=EDIT, timeout=0.3)
        saved = json.loads((self.runs / "run/record.json").read_text(encoding="utf8"))
        self.assertEqual(saved["exit"], "timeout")
        self.assertFalse(saved["author_edit"])

    def test_author_edit_is_false_when_the_text_never_appears(self):
        record, _ = self.run_fake("claude", [claude()], author_edit=EDIT)
        self.assertFalse(record["author_edit"])
        self.assertEqual(record["files"], record["inputs"])


if __name__ == "__main__":
    unittest.main()
