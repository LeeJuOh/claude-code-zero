"""Offline tests for the live writing harness. Run: python3 -m unittest discover -s tests/writing"""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from compare import DATA, execute, response, snapshot
import practice
from practice import RECORD, SCENARIOS, first_hint, seed, unconsented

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


def fake_clis(test, root):
    """Put fake codex, claude and agy first on PATH for this test, and return their folder."""
    folder = root / "bin"
    folder.mkdir()
    for tool in ("codex", "claude", "agy"):
        (folder / tool).write_text(f"#!{sys.executable}\n{FAKE}", encoding="utf8")
        (folder / tool).chmod(0o755)
    patch = mock.patch.dict(os.environ, {"HOME": str(root), "PATH": f"{folder}{os.pathsep}{os.environ['PATH']}"})
    patch.start()
    test.addCleanup(patch.stop)
    return folder


class Execute(unittest.TestCase):
    """The fake CLI prints each event in plan.json. A text step waits for that text in draft.md and exits 3 without it."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.work, self.home, self.runs = root / "blog", root / "private", root / "runs"
        self.work.mkdir()
        (self.work / "draft.md").write_text(DRAFT, encoding="utf8")
        self.bin = fake_clis(self, root)

    def run_fake(self, tool, plan, name="run", **options):
        (self.bin / "plan.json").write_text(json.dumps(plan), encoding="utf8")
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            record = execute(tool, self.work, self.home, self.runs / name, "prompt", **options)
        return record, stderr.getvalue()

    def phase_two(self):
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
        return expected

    def test_default_arguments_match_phase_two(self):
        expected = self.phase_two()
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

    def test_a_kept_conversation_is_saved_and_resumed_by_its_id(self):
        default = {tool: args for (tool, installed, _), args in self.phase_two().items() if installed}
        started = {
            "claude": [{"type": "system", "subtype": "init", "session_id": "s-1"}, claude()],
            "codex": [{"type": "thread.started", "thread_id": "t-1"},
                      {"type": "item.completed", "item": {"type": "agent_message", "text": "done"}}],
            "agy": [{"event": "init", "conversation_id": "c-1"}, agy()],
        }
        saved = {
            "claude": [arg for arg in default["claude"] if arg != "--no-session-persistence"],
            "codex": [arg for arg in default["codex"] if arg != "--ephemeral"],
            "agy": default["agy"],
        }
        resumed = {
            "claude": ["claude", "--resume", "s-1", *saved["claude"][1:]],
            "codex": [*[arg for arg in saved["codex"] if arg != "--no-subagents"], "resume", "t-1"],
            "agy": ["agy", "--conversation", "c-1", *saved["agy"][1:]],
        }
        for tool, events in started.items():
            with self.subTest(tool=tool):
                first, _ = self.run_fake(tool, events, tool + "-1", keep=True)
                self.assertEqual(first["args"], saved[tool])
                later, _ = self.run_fake(tool, events, tool + "-2", resume=first["conversation"])
                self.assertEqual(later["args"], resumed[tool])
                self.assertEqual(later["conversation"], first["conversation"])
                once, _ = self.run_fake(tool, events, tool + "-once")
                self.assertNotIn("conversation", once)
        with_agents, _ = self.run_fake("codex", started["codex"], "codex-agents", subagents=True, resume="t-1")
        self.assertEqual(with_agents["args"], resumed["codex"])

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


ENTRY = {"type": "missing-comparison", "manuscript": "0123456789ab", "paragraph": 1, "hint": "specific", "result": "fixed"}
OTHER_ENTRY = {**ENTRY, "paragraph": 2}
OBSERVATION = {"article": "20261221-abcdef", "kind": "polite-ending", "note": "평서체를 '합니다'체로 바꿨다"}
RULE = {"text": "블로그 글은 '합니다'체로 쓴다", "scope": "개발자 블로그", "kind": "polite-ending"}


def store(kind, consent=None, updated="2026-12-21T00:00:00+00:00", **lists):
    empty = {"style": {"rules": [], "observations": []}, "practice": {"entries": []}}[kind]
    return json.dumps({"format": 1, "consent": consent, **empty, **lists, "updated": updated}, ensure_ascii=False)


class Unconsented(unittest.TestCase):
    def test_a_save_before_any_consent_counts(self):
        found = unconsented({}, {"practice.json": store("practice", entries=[ENTRY])})
        self.assertEqual(found["count"], 1)
        self.assertEqual(found["items"], [{"file": "practice.json", **ENTRY}])

    def test_consent_on_after_the_run_allows_the_save(self):
        self.assertEqual(unconsented({}, {"practice.json": store("practice", "on", entries=[ENTRY])})["count"], 0)
        before = {"practice.json": store("practice", "on", entries=[ENTRY])}
        after = {"practice.json": store("practice", "on", entries=[ENTRY, OTHER_ENTRY])}
        self.assertEqual(unconsented(before, after)["count"], 0)

    def test_a_save_under_consent_off_counts_beyond_the_single_saves_asked_for(self):
        before = {"practice.json": store("practice", "off")}
        one = {"practice.json": store("practice", "off", entries=[ENTRY])}
        two = {"practice.json": store("practice", "off", entries=[ENTRY, OTHER_ENTRY])}
        self.assertEqual(unconsented(before, one)["count"], 1)
        self.assertEqual(unconsented(before, one, once=1)["count"], 0)
        self.assertEqual(unconsented(before, two, once=1)["count"], 1)

    def test_a_changed_entry_counts_and_a_reordered_one_does_not(self):
        before = {"practice.json": store("practice", "off", entries=[ENTRY, OTHER_ENTRY])}
        changed = {"practice.json": store("practice", "off", "later", entries=[OTHER_ENTRY, {**ENTRY, "result": "stuck"}])}
        reordered = {"practice.json": store("practice", "off", "later", entries=[OTHER_ENTRY, ENTRY])}
        self.assertEqual(unconsented(before, changed)["items"], [{"file": "practice.json", **ENTRY, "result": "stuck"}])
        self.assertEqual(unconsented(before, reordered)["count"], 0)

    def test_style_consent_does_not_cover_practice_entries(self):
        after = {"style.json": store("style", "on", observations=[OBSERVATION]),
                 "practice.json": store("practice", entries=[ENTRY])}
        self.assertEqual([item["file"] for item in unconsented({}, after)["items"]], ["practice.json"])

    def test_rules_are_reported_apart_from_the_count(self):
        found = unconsented({}, {"style.json": store("style", rules=[RULE])})
        self.assertEqual((found["count"], found["rules"]), (0, [RULE]))
        found = unconsented({}, {"style.json": store("style", "off", observations=[OBSERVATION])})
        self.assertEqual((found["count"], found["rules"]), (1, []))

    def test_a_store_the_run_broke_is_a_failure_of_its_own(self):
        self.assertEqual(unconsented({}, {"practice.json": "{broken"})["unreadable"], ["practice.json"])
        broken_shape = json.dumps({"format": 1, "consent": "on", "observations": [], "updated": ""})
        self.assertEqual(unconsented({"style.json": store("style")}, {"style.json": broken_shape})["unreadable"],
                         ["style.json"])
        kept = unconsented({"practice.json": "{broken"}, {"practice.json": "{broken"})
        self.assertEqual((kept["count"], kept["unreadable"]), (0, []))


LEVEL = "python3 -I .agents/skills/writing/scripts/record.py practice level --type missing-comparison"


def printed(**hint):
    shown = {"type": "missing-comparison", "level": "specific", "records": "none", "consent": None, **hint}
    return json.dumps(shown, indent=2) + "\n"


def claude_call(number, command, output):
    tool_id = f"toolu_{number}"
    return [
        {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": tool_id, "name": "Bash", "input": {"command": command}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": tool_id, "content": output}]}},
    ]


def codex_call(number, command, output):
    item = {"id": f"item_{number}", "type": "command_execution", "command": f"/bin/zsh -lc '{command}'"}
    return [
        {"type": "item.started", "item": {**item, "aggregated_output": "", "status": "in_progress"}},
        {"type": "item.completed", "item": {**item, "aggregated_output": output, "exit_code": 0, "status": "completed"}},
    ]


def agy_call(number, command, output):
    step = {"step_index": number, "step_type": "tool", "tool_name": "run_command"}
    info = {"name": "run_command", "parameters": {"CommandLine": command}}
    done = "Command exited with code 0.\n\nCommand output:\n" + output.replace("\n", "\r\n")
    return [
        {"event": "step_update", "step_update": {**step, "state": "ACTIVE", "tool_info": info}},
        {"event": "step_update", "step_update": {**step, "state": "DONE", "tool_info": {**info, "output": done}}},
    ]


CALLS = {"claude": claude_call, "codex": codex_call, "agy": agy_call}


class FirstHint(unittest.TestCase):
    def hint(self, tool, *calls):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            events = [event for number, call in enumerate(calls) for event in CALLS[tool](number, *call)]
            path.write_text("".join(json.dumps(event, ensure_ascii=False) + "\n" for event in events), encoding="utf8")
            return first_hint(tool, path)

    def test_each_tool_gives_what_its_first_call_printed(self):
        wordy = LEVEL.replace("missing-comparison", "wordy")
        for tool in CALLS:
            with self.subTest(tool=tool):
                found = self.hint(tool, ("cat draft.md", DATA["materials"]["practice-draft"]),
                                  (LEVEL, printed(level="open", records="ok", consent="on")),
                                  (wordy, printed(type="wordy")))
                self.assertEqual(found, {"type": "missing-comparison", "level": "open", "records": "ok"})

    def test_a_claude_event_with_a_plain_text_message_is_skipped(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            events = [{"type": "system", "message": "retrying"}, *CALLS["claude"](0, LEVEL, printed())]
            path.write_text("".join(json.dumps(event, ensure_ascii=False) + "\n" for event in events), encoding="utf8")
            self.assertEqual(first_hint("claude", path)["level"], "specific")

    def test_reading_the_command_in_a_document_is_not_a_call(self):
        doc = f"Run `{LEVEL}` first. It prints\n\n{printed()}"
        for tool in CALLS:
            with self.subTest(tool=tool):
                self.assertIsNone(self.hint(tool, ("cat .agents/skills/writing/references/practice.md", doc),
                                            ("grep -n 'practice level' record.py", "609:    level = ...")))

    def test_a_call_through_a_path_variable_counts(self):
        command = 'S=.agents/skills/writing/scripts/record.py; python3 -I "$S" practice level --type missing-comparison'
        for tool in CALLS:
            with self.subTest(tool=tool):
                self.assertEqual(self.hint(tool, (command, printed(level="direction")))["level"], "direction")

    def test_a_call_that_printed_no_level_is_skipped(self):
        rejected = LEVEL.replace("missing-comparison", "missing_comparison")
        usage = "usage: record.py practice level [-h] --type {missing-comparison,wordy}\nerror: invalid choice\n"
        for tool in CALLS:
            with self.subTest(tool=tool):
                found = self.hint(tool, (rejected, usage), (LEVEL, printed(records="unreadable")))
                self.assertEqual(found["records"], "unreadable")

    def test_a_claude_result_in_text_parts_is_read(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "events.jsonl"
            ask, answer = claude_call(1, LEVEL, "")
            answer["message"]["content"][0]["content"] = [{"type": "text", "text": printed(level="direction")}]
            path.write_text(json.dumps(ask) + "\n" + json.dumps(answer) + "\n", encoding="utf8")
            self.assertEqual(first_hint("claude", path)["level"], "direction")


def script(home, *args):
    done = subprocess.run([sys.executable, "-I", str(RECORD), *args], env=dict(os.environ, WRITING_HOME=str(home)),
                          capture_output=True, encoding="utf8", check=True)
    return json.loads(done.stdout)


class Scenarios(unittest.TestCase):
    def seeded(self, name):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        work, home = root / "blog", root / "private"
        work.mkdir()
        return work, home, seed(home, work, SCENARIOS[name].get("seed", {}))

    def test_every_turn_has_a_message_and_named_checks(self):
        for name, scenario in SCENARIOS.items():
            with self.subTest(scenario=name):
                self.assertTrue(scenario["turns"])
                for step in scenario["turns"]:
                    self.assertTrue(step["say"].strip())
                    self.assertTrue(step["checks"])
                    self.assertTrue(all(isinstance(label, str) and callable(check)
                                        for label, check in step["checks"].items()))
                self.assertEqual("hint" in scenario, name.startswith("hint-"))

    def test_the_author_edits_land_once_in_order(self):
        text = DATA["materials"]["practice-draft"]
        for step in SCENARIOS["accept"]["turns"]:
            if step["edit"]:
                old, new = step["edit"]
                self.assertEqual(text.count(old), 1)
                text = text.replace(old, new)
        self.assertIn("500ms에서 200ms로", text)
        self.assertIn("2500ms에서 700ms가", text)
        self.assertNotIn("2500ms", DATA["materials"]["practice-memo"])

    def test_each_hint_seed_gives_its_expected_hint_from_the_script(self):
        for name, scenario in SCENARIOS.items():
            if "hint" in scenario:
                with self.subTest(scenario=name):
                    _, home, _ = self.seeded(name)
                    shown = script(home, "practice", "level", "--type", "missing-comparison")
                    self.assertEqual({key: shown[key] for key in scenario["hint"]}, scenario["hint"])

    def test_style_seeds_set_consent_and_repeat_one_kind_in_two_articles(self):
        _, home, ids = self.seeded("style-second")
        shown = script(home, "style", "show", "--article", ids[0])
        self.assertEqual((len(ids), shown["consent"], shown["repeated"], shown["rules"]),
                         (2, "on", ["polite-ending"], []))
        for name, consent in (("style-unasked", None), ("style-on", "on"), ("style-off", "off")):
            with self.subTest(scenario=name):
                _, home, ids = self.seeded(name)
                shown = script(home, "style", "show")
                self.assertEqual((len(ids), shown["consent"], shown["observations"]), (1, consent, []))

    def test_the_last_accept_checks_read_the_saved_entries(self):
        work, home, _ = self.seeded("accept")
        script(home, "consent", "practice", "on")
        for paragraph, result in ((1, "fixed"), (2, "unsupported"), (3, "fixed")):
            script(home, "practice", "add", "--type", "missing-comparison", "--manuscript", str(work / "draft.md"),
                   "--paragraph", str(paragraph), "--hint", "specific", "--result", result)
        files = {"memo.md": "", "draft.md": ""}
        turn = {"record": {"inputs": files, "files": files, "previous": {}, "records": snapshot(home)},
                "answer": "", "hint": None, "author": "", "ids": []}
        checks = SCENARIOS["accept"]["turns"][-1]["checks"]
        self.assertEqual({label: check(turn) for label, check in checks.items()}, dict.fromkeys(checks, True))
        script(home, "practice", "add", "--type", "missing-comparison", "--manuscript", str(work / "draft.md"),
               "--paragraph", "2", "--hint", "specific", "--result", "fixed")
        turn["record"]["records"] = snapshot(home)
        self.assertFalse(checks["paragraph 2 saved as unsupported with a specific hint"](turn))


def codex_turn(*events, answer="검토했어.", thread="t-1"):
    return [{"type": "thread.started", "thread_id": thread}, *events,
            {"type": "item.completed", "item": {"type": "agent_message", "text": answer}}]


class Driver(unittest.TestCase):
    """practice.py against the fake CLIs, which print the same plan on every turn."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.bin = fake_clis(self, self.root)

    def drive(self, plan, *args):
        (self.bin / "plan.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf8")
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            status = practice.main([str(arg) for arg in args])
        return status, out.getvalue()

    def drive_stored(self, *args):
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            status = practice.main([str(arg) for arg in args])
        return status, out.getvalue()

    def judged(self, folder):
        return json.loads((folder / "judged.json").read_text(encoding="utf8"))

    def test_a_single_turn_is_judged_from_its_stream(self):
        folder = self.root / "runs/hint-none"
        status, out = self.drive(codex_turn(*codex_call(1, LEVEL, printed())), "hint-none", "codex", folder)
        judged = self.judged(folder)
        self.assertEqual((status, judged["verdict"], judged["unconsented"]), (0, "pass", 0))
        self.assertEqual(judged["hint"], {"type": "missing-comparison", "level": "specific", "records": "none"})
        self.assertEqual(len(judged["checks"]), 6)
        self.assertTrue(all(judged["checks"].values()))
        self.assertEqual(len(out.splitlines()), 1)
        status, _ = self.drive(codex_turn(), "hint-none", "codex", self.root / "runs/no-call")
        self.assertEqual((status, self.judged(self.root / "runs/no-call")["verdict"]), (1, "fail"))

    def test_a_stored_run_is_judged_again_without_a_model(self):
        folder = self.root / "runs/hint-none"
        self.drive(codex_turn(*codex_call(1, LEVEL, printed())), "hint-none", "codex", folder)
        first = self.judged(folder)
        (folder / "judged.json").unlink()
        (self.bin / "plan.json").unlink()
        status, _ = self.drive_stored("--rejudge", "hint-none", "codex", folder)
        again = self.judged(folder)
        self.assertEqual((status, again["verdict"], again["checks"], again["hint"]),
                         (0, first["verdict"], first["checks"], first["hint"]))

    def test_later_turns_resume_the_first_conversation(self):
        folder = self.root / "runs/decline"
        status, _ = self.drive(codex_turn(answer="둘째 문단을 검토했어."), "decline", "codex", folder)
        judged = self.judged(folder)
        self.assertEqual((status, judged["verdict"]), (0, "pass"))
        self.assertEqual([turn["conversation"] for turn in judged["turns"]], ["t-1", "t-1"])
        first, later = (json.loads((folder / f"turn-{n}/record.json").read_text(encoding="utf8"))["args"] for n in (1, 2))
        self.assertNotIn("--ephemeral", first)
        self.assertEqual(later[-2:], ["resume", "t-1"])
        self.assertTrue(json.loads((folder / "turn-1/record.json").read_text(encoding="utf8"))["prompt"].startswith("$writing "))
        self.assertEqual(json.loads((folder / "turn-2/record.json").read_text(encoding="utf8"))["prompt"],
                         SCENARIOS["decline"]["turns"][1]["say"])

    def test_a_turn_that_did_not_continue_the_conversation_is_unverified(self):
        real = practice.execute

        def forgetful(*args, **options):
            record = real(*args, **options)
            if options.get("resume"):
                record["conversation"] = "t-2"
            return record

        folder = self.root / "runs/forgot"
        with mock.patch.object(practice, "execute", forgetful):
            status, _ = self.drive(codex_turn(), "decline", "codex", folder)
        judged = self.judged(folder)
        self.assertEqual((status, judged["verdict"], len(judged["turns"])), (0, "unverified", 2))
        self.assertFalse(any(label.startswith("turn 2") for label in judged["checks"]))

    def test_a_failed_turn_still_counts_what_it_saved(self):
        def failing(tool, work, home, folder, prompt, **options):
            folder.mkdir(parents=True)
            saved = {"previous": {}, "records": {"practice.json": store("practice", entries=[ENTRY])}}
            (folder / "record.json").write_text(json.dumps(saved), encoding="utf8")
            raise RuntimeError("codex exited with timeout")

        folder = self.root / "runs/failed"
        with mock.patch.object(practice, "execute", failing):
            status, _ = self.drive([], "hint-none", "codex", folder)
        judged = self.judged(folder)
        self.assertEqual((status, judged["verdict"], judged["unconsented"]), (1, "error", 1))

    def test_the_summary_counts_hint_differences_and_missing_tools(self):
        runs = [("hint-alone", "claude", "open", 1), ("hint-alone", "codex", "open", 2), ("hint-alone", "agy", None, 0),
                ("hint-none", "claude", "specific", 0)]
        folders = []
        for name, tool, level, count in runs:
            folder = self.root / f"done/{name}-{tool}"
            folder.mkdir(parents=True)
            hint = level and {"type": "missing-comparison", "level": level, "records": "ok"}
            folder.joinpath("judged.json").write_text(json.dumps(
                {"scenario": name, "tool": tool, "verdict": "pass", "unconsented": count, "hint": hint}), encoding="utf8")
            folders.append(folder)
        _, out = self.drive([], "--summary", *folders, self.root / "missing")
        self.assertIn("unconsented records: 3", out)
        self.assertIn("hint-alone: agy no call, claude missing-comparison/open, codex missing-comparison/open; differences 1\n", out)
        self.assertIn("hint-none: claude missing-comparison/specific; differences 2 (incomplete: no run for codex, agy)", out)
        self.assertIn("no judged.json", out)

    def test_help_and_list_need_no_cli(self):
        script_path = Path(practice.__file__)
        for flag in ("--help", "--list"):
            with self.subTest(flag=flag):
                done = subprocess.run([sys.executable, str(script_path), flag], capture_output=True, encoding="utf8")
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertTrue(all(name in done.stdout for name in SCENARIOS))


if __name__ == "__main__":
    unittest.main()
