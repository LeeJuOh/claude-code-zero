"""Behavior tests for the writing record CLI. Run: python3 -m unittest tests/writing/test_record.py"""
import hashlib
import itertools
import json
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[2] / "plugins/writing/skills/writing/scripts/record.py"


class RecordTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = self.root / "writing-home"
        self.blog = self.root / "blog"
        self.blog.mkdir()
        self.env = {**os.environ, "HOME": str(self.root / "user"), "WRITING_HOME": str(self.home)}

    def run_cli(self, *args, cwd=None, env=None, **kwargs):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args], cwd=cwd or self.root,
            env=env or self.env, capture_output=True, text=True, **kwargs,
        )

    def ok(self, *args, **kwargs):
        result = self.run_cli(*args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def fails(self, code, *args):
        result = self.run_cli(*args)
        self.assertEqual(result.returncode, 1, result.stdout)
        error = json.loads(result.stderr)
        self.assertEqual(error["error"], code, error)
        return error

    def record_file(self, article_id):
        return self.home / "articles" / article_id / "record.json"

    def draft(self, pending, manuscript=None, text=None):
        args = ["new", "--title", "Duplicate payments", "--pending", pending]
        if manuscript is not None:
            if text is not None:
                Path(manuscript).write_bytes(text)
            args += ["--manuscript", str(manuscript)]
        return self.ok(*args)["id"]


class ReadTest(RecordTest):
    def test_reads_create_nothing(self):
        self.assertEqual(self.ok("list"), [])
        self.fails("not_found", "show", "20261220-abcdef")
        self.fails("invalid_id", "show", "../../etc")
        self.assertFalse(self.home.exists())

    def test_list_summarizes_and_show_returns_everything(self):
        created = self.ok(
            "new", "--title", "중복 결제 해결기", "--goal", "Explain the lock",
            "--source", "notes.md", "--manuscript", "blog/post.md", "--notes", "Interview: why Redis",
            "--outline", "1. Problem", "--pending", "## Problem", "--next", "Write the fix",
        )
        self.assertEqual(created["revision"], 1)
        listed = self.ok("list", cwd=self.blog)
        self.assertEqual(listed, [{
            "id": created["id"], "title": "중복 결제 해결기", "goal": "Explain the lock",
            "manuscript": str(self.root / "blog/post.md"), "source": str(self.root / "notes.md"),
            "revision": 1,
        }])
        shown = self.ok("show", created["id"], cwd=self.blog)
        self.assertEqual(shown["notes"], ["Interview: why Redis"])
        self.assertEqual(
            (shown["outline"], shown["pending"], shown["next"]), ("1. Problem", "## Problem", "Write the fix"),
        )
        self.assertIn("중복 결제 해결기", self.record_file(created["id"]).read_text(encoding="utf-8"))

    def test_list_skips_damaged_records_and_says_so(self):
        good = self.ok("new", "--title", "Good")["id"]
        bad = self.ok("new", "--title", "Bad")["id"]
        self.record_file(bad).write_text("{not json", encoding="utf-8")
        (self.home / "articles" / "20261220-000000").mkdir()
        result = self.run_cli("list")
        self.assertEqual([a["id"] for a in json.loads(result.stdout)], [good])
        self.assertEqual(json.loads(result.stderr)["skipped"], bad)


class StorageTest(RecordTest):
    def test_default_home_and_private_permissions(self):
        env = {**self.env}
        del env["WRITING_HOME"]
        article_id = self.ok("new", "--title", "Default", env=env)["id"]
        record = self.root / "user/.local/share/claude-code-zero/writing/articles" / article_id / "record.json"
        self.assertTrue(record.is_file())
        self.assertEqual(stat.S_IMODE(record.stat().st_mode), 0o600)
        for folder in (record.parent, record.parent.parent, record.parent.parent.parent):
            self.assertEqual(stat.S_IMODE(folder.stat().st_mode), 0o700, folder)

    def test_newer_or_damaged_format_is_never_overwritten(self):
        article_id = self.ok("new", "--title", "Future")["id"]
        path = self.record_file(article_id)
        record = json.loads(path.read_text(encoding="utf-8"))
        for content, code in (
            (json.dumps({**record, "format": 2}), "unsupported_format"),
            ("{broken", "corrupt_record"),
        ):
            path.write_text(content, encoding="utf-8")
            self.fails(code, "show", article_id)
            self.fails(code, "update", article_id, "1", "--goal", "x")
            self.fails(code, "adopt", article_id, "1", "--manuscript", str(self.blog / "post.md"))
            self.assertEqual(path.read_text(encoding="utf-8"), content)
        self.assertFalse((self.blog / "post.md").exists())


class UpdateTest(RecordTest):
    def test_only_one_writer_can_commit_a_revision(self):
        article_id = self.draft("first")
        def update(value):
            return self.run_cli("update", article_id, "1", "--pending", str(value))

        with ThreadPoolExecutor(8) as pool:
            attempts = list(pool.map(update, range(8)))
        winners = [i for i, result in enumerate(attempts) if result.returncode == 0]
        self.assertEqual(len(winners), 1)
        for result in attempts:
            if result.returncode:
                self.assertEqual(json.loads(result.stderr)["error"], "stale_revision")
        self.assertEqual(self.ok("show", article_id)["pending"], str(winners[0]))

    def test_multiline_pending_text_is_data(self):
        article_id = self.draft("first")
        text = "# The author's title\n\n`$HOME`\n\n## Details\n"
        self.ok("update", article_id, "1", "--pending-stdin", input=text)
        self.assertEqual(self.ok("show", article_id)["pending"], text)
        self.ok("update", article_id, "2", "--outline-stdin", input="## Plan\n")
        record = self.ok("show", article_id)
        self.assertEqual((record["outline"], record["pending"]), ("## Plan\n", text))

    def test_changes_only_given_fields(self):
        article_id = self.ok("new", "--title", "Cache", "--goal", "Pick a TTL", "--notes", "first")["id"]
        self.assertEqual(self.ok("update", article_id, "1", "--notes", "second", "--pending", "draft A")["revision"], 2)
        self.ok("update", article_id, "2", "--pending", "draft B", "--source", "src/cache.md")
        shown = self.ok("show", article_id)
        self.assertEqual(shown["notes"], ["first", "second"])
        self.assertEqual(shown["pending"], "draft B")
        self.assertEqual(shown["source"], str(self.root / "src/cache.md"))
        self.assertEqual((shown["title"], shown["goal"]), ("Cache", "Pick a TTL"))

    def test_empty_value_discards_the_field(self):
        article_id = self.ok("new", "--title", "Cache", "--goal", "g", "--notes", "n", "--pending", "p")["id"]
        self.ok("update", article_id, "1", "--goal", "", "--notes", "", "--pending", "")
        shown = self.ok("show", article_id)
        self.assertEqual((shown["goal"], shown["notes"], shown["pending"]), ("", [], ""))
        self.fails("invalid_value", "update", article_id, "2", "--title", "")
        self.fails("invalid_value", "update", article_id, "2")

    def test_stale_revision_is_rejected(self):
        article_id = self.ok("new", "--title", "Cache")["id"]
        self.ok("update", article_id, "1", "--goal", "from Codex")
        error = self.fails("stale_revision", "update", article_id, "1", "--goal", "from Claude")
        self.assertEqual(error["revision"], 2)
        self.assertEqual(self.ok("show", article_id)["goal"], "from Codex")


class AdoptTest(RecordTest):
    def test_appends_pending_once_and_keeps_the_rest(self):
        post = self.blog / "post.md"
        original = b"# Title\n\nThe author's edit.\n"
        article_id = self.draft("## Fix\n\nUse a lock.", post, original)
        result = self.ok("adopt", article_id, "1")
        self.assertEqual(result, {"id": article_id, "revision": 2, "manuscript": str(post), "appended": True})
        self.assertEqual(post.read_bytes(), original + b"\n## Fix\n\nUse a lock.\n")
        self.assertEqual(self.ok("show", article_id)["pending"], "")
        self.fails("stale_revision", "adopt", article_id, "1")
        self.fails("no_pending", "adopt", article_id, "2")
        self.assertEqual(post.read_bytes(), original + b"\n## Fix\n\nUse a lock.\n")

    def test_rerun_after_a_stop_between_the_two_writes_does_not_duplicate(self):
        post = self.blog / "post.md"
        article_id = self.draft("## Fix", post, b"# Title\n")
        before = self.record_file(article_id).read_bytes()
        self.ok("adopt", article_id, "1")
        adopted = post.read_bytes()
        self.record_file(article_id).write_bytes(before)
        self.assertFalse(self.ok("adopt", article_id, "1")["appended"])
        self.assertEqual(post.read_bytes(), adopted)
        self.assertEqual(self.ok("show", article_id)["pending"], "")

    def test_draft_the_author_already_pasted_is_not_added_again(self):
        post = self.blog / "post.md"
        text = b"# Title\n\nUse a lock.\n\n## Next\n"
        article_id = self.draft("Use a lock.", post, text)
        self.assertFalse(self.ok("adopt", article_id, "1")["appended"])
        self.assertEqual(post.read_bytes(), text)
        partial = self.draft("Use a lock", self.blog / "other.md", b"Use a lock.\n")
        self.assertTrue(self.ok("adopt", partial, "1")["appended"])

    def test_first_save_creates_only_the_explicit_path(self):
        article_id = self.draft("## Intro")
        self.fails("manuscript_missing", "adopt", article_id, "1")
        self.fails("manuscript_missing", "adopt", article_id, "1", "--manuscript", str(self.root / "nowhere/post.md"))
        self.assertFalse((self.root / "nowhere").exists())
        self.assertEqual(list(self.blog.iterdir()), [])
        result = self.ok("adopt", article_id, "1", "--manuscript", "blog/new.md")
        self.assertEqual(result["manuscript"], str(self.blog / "new.md"))
        self.assertEqual((self.blog / "new.md").read_bytes(), b"## Intro\n")
        self.assertEqual(self.ok("show", article_id)["manuscript"], str(self.blog / "new.md"))

    def test_first_save_to_the_path_given_at_new(self):
        post = self.blog / "post.md"
        article_id = self.draft("## Intro", post)
        error = self.fails("manuscript_missing", "adopt", article_id, "1")
        self.assertIn("--manuscript PATH", error["message"])
        self.assertFalse(post.exists())
        self.assertTrue(self.ok("adopt", article_id, "1", "--manuscript", str(post))["appended"])
        self.assertEqual(post.read_bytes(), b"## Intro\n")

    def test_unwritable_folder_reports_json(self):
        post = self.blog / "post.md"
        article_id = self.draft("## Fix")
        self.blog.chmod(0o500)
        self.addCleanup(self.blog.chmod, 0o700)
        self.fails("storage", "adopt", article_id, "1", "--manuscript", str(post))
        self.assertFalse(post.exists())
        self.assertEqual(self.ok("show", article_id)["pending"], "## Fix")

    def test_read_only_manuscript_reports_json(self):
        post = self.blog / "post.md"
        article_id = self.draft("## Fix", post, b"# Title\n")
        post.chmod(0o400)
        self.fails("storage", "adopt", article_id, "1")
        self.assertEqual(post.read_bytes(), b"# Title\n")
        self.assertEqual(self.ok("show", article_id)["pending"], "## Fix")

    def test_moved_or_other_manuscript_is_refused(self):
        post = self.blog / "post.md"
        article_id = self.draft("## Fix", post, b"# Title\n")
        post.rename(self.blog / "moved.md")
        self.fails("manuscript_missing", "adopt", article_id, "1")
        self.fails("manuscript_missing", "adopt", article_id, "1", "--manuscript", str(post))
        self.assertFalse(post.exists())
        self.fails("manuscript_mismatch", "adopt", article_id, "1", "--manuscript", str(self.blog / "moved.md"))
        self.assertEqual((self.blog / "moved.md").read_bytes(), b"# Title\n")
        self.assertEqual(self.ok("show", article_id)["pending"], "## Fix")

    def test_damaged_format_is_refused(self):
        cases = (
            ("## Fix", b"# Title\n\n```python\nprint(1)\n", "open_fence"),
            ("```\nunclosed", b"# Title\n", "open_fence"),
            ("## Fix", b"\xff\xfe# Title\n", "manuscript_unreadable"),
        )
        for index, (pending, text, code) in enumerate(cases):
            post = self.blog / f"post{index}.md"
            article_id = self.draft(pending, post, text)
            self.fails(code, "adopt", article_id, "1")
            self.assertEqual(post.read_bytes(), text)
            self.assertEqual(self.ok("show", article_id)["pending"], pending)

    def test_keeps_line_endings_and_permissions(self):
        post = self.blog / "post.md"
        original = b"# Title\r\n\r\nBody"
        article_id = self.draft("## Fix\nUse a lock.", post, original)
        post.chmod(0o644)
        self.ok("adopt", article_id, "1")
        self.assertEqual(post.read_bytes(), original + b"\r\n\r\n## Fix\r\nUse a lock.\r\n")
        self.assertEqual(stat.S_IMODE(post.stat().st_mode), 0o644)
        self.assertEqual([p.name for p in self.blog.iterdir()], ["post.md"])

    def test_keeps_the_same_file(self):
        post = self.blog / "post.md"
        article_id = self.draft("## Fix", post, b"# Title\n")

        def identity():
            info = post.stat()
            return info.st_ino, getattr(info, "st_birthtime", None)

        before = identity()
        self.ok("adopt", article_id, "1")
        self.assertEqual(post.read_bytes(), b"# Title\n\n## Fix\n")
        self.assertEqual(identity(), before)


class HistoryTest(RecordTest):
    def use_home(self, name):
        self.home = self.root / name
        self.env = {**self.env, "WRITING_HOME": str(self.home)}

    def store(self, kind):
        return self.home / f"{kind}.json"

    def saved(self, kind):
        return json.loads(self.store(kind).read_text(encoding="utf-8"))

    def article(self, title="Cache"):
        return self.ok("new", "--title", title)["id"]

    def observe(self, article, kind="shorter-intro", note="Cut the intro to two sentences", once=False):
        return ("style", "observe", "--article", article, "--kind", kind, "--note", note) + ("--once",) * once

    def add(self, paragraph=1, hint="direction", result="fixed", manuscript=None, problem="missing-comparison",
            once=False):
        args = ("practice", "add", "--type", problem, "--paragraph", str(paragraph), "--hint", hint, "--result", result)
        if manuscript is not None:
            args += ("--manuscript", manuscript)
        return args + ("--once",) * once

    def level(self, problem="missing-comparison"):
        return self.ok("practice", "level", "--type", problem)["level"]


class ConsentTest(HistoryTest):
    def test_reads_create_nothing(self):
        empty = {"records": "none", "consent": None, "rules": [], "observations": [], "repeated": []}
        self.assertEqual(self.ok("style", "show"), empty)
        self.assertEqual(self.ok("style", "show", "--article", "20261221-abcdef"), empty)
        self.assertEqual(
            self.ok("practice", "level", "--type", "wordy"),
            {"type": "wordy", "level": "specific", "records": "none", "consent": None},
        )
        self.assertFalse(self.home.exists())

    def test_a_refused_save_leaves_no_file(self):
        self.fails("no_consent", *self.add())
        self.assertFalse(self.home.exists())
        article = self.article()
        self.fails("no_consent", *self.observe(article))
        self.assertEqual([p.name for p in self.home.iterdir()], ["articles"])
        for kind, write in (("practice", self.add()), ("style", self.observe(article))):
            self.assertEqual(self.ok("consent", kind, "off"), {"kind": kind, "consent": "off"})
            before = self.store(kind).read_bytes()
            self.fails("no_consent", *write)
            self.assertEqual(self.store(kind).read_bytes(), before)

    def test_each_file_has_its_own_consent(self):
        for allowed, refused in (("style", "practice"), ("practice", "style")):
            with self.subTest(allowed=allowed):
                self.use_home(f"home-{allowed}")
                article = self.article()
                writes = {"style": self.observe(article), "practice": self.add()}
                self.assertEqual(self.ok("consent", allowed, "on"), {"kind": allowed, "consent": "on"})
                self.fails("no_consent", *writes[refused])
                self.assertFalse(self.store(refused).exists())
                self.assertTrue(self.ok(*writes[allowed])["saved"])

    def test_on_saves_without_asking_and_off_keeps_what_was_saved(self):
        article = self.article()
        self.ok("consent", "practice", "on")
        self.assertEqual(self.ok(*self.add(1)), {"saved": True, "level": "specific"})
        self.assertEqual(self.ok(*self.add(2)), {"saved": True, "level": "direction"})
        self.ok("consent", "practice", "off")
        self.fails("no_consent", *self.add(3))
        self.assertEqual([e["paragraph"] for e in self.saved("practice")["entries"]], [1, 2])
        self.assertEqual(
            self.ok("practice", "level", "--type", "missing-comparison"),
            {"type": "missing-comparison", "level": "direction", "records": "ok", "consent": "off"},
        )
        self.ok("consent", "style", "on")
        self.ok(*self.observe(article))
        self.ok("consent", "style", "off")
        self.fails("no_consent", *self.observe(article, "active-voice"))
        shown = self.ok("style", "show")
        self.assertEqual((shown["records"], shown["consent"]), ("ok", "off"))
        self.assertEqual(
            shown["observations"],
            [{"article": article, "kind": "shorter-intro", "note": "Cut the intro to two sentences"}],
        )

    def test_once_saves_one_item_and_keeps_the_consent(self):
        for consent in (None, "off"):
            with self.subTest(consent=consent):
                self.use_home(f"home-{consent}")
                article = self.article()
                if consent:
                    self.ok("consent", "practice", consent)
                    self.ok("consent", "style", consent)
                self.assertTrue(self.ok(*self.add(1, once=True))["saved"])
                self.assertTrue(self.ok(*self.observe(article, once=True))["saved"])
                self.fails("no_consent", *self.add(2))
                self.fails("no_consent", *self.observe(article, "active-voice"))
                for kind, items in (("practice", "entries"), ("style", "observations")):
                    saved = self.saved(kind)
                    self.assertEqual(saved["consent"], consent)
                    self.assertEqual(len(saved[items]), 1)

    def test_files_are_private(self):
        self.ok("consent", "style", "on")
        self.ok("consent", "practice", "on")
        self.ok(*self.add())
        self.assertEqual(sorted(p.name for p in self.home.iterdir()), ["practice.json", "style.json"])
        for kind in ("style", "practice"):
            self.assertEqual(stat.S_IMODE(self.store(kind).stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(self.home.stat().st_mode), 0o700)


class UnreadableTest(HistoryTest):
    def test_unreadable_files_are_reported_and_left_as_is(self):
        article = self.article()
        entries = [
            {"type": "wordy", "manuscript": "chat", "paragraph": paragraph, "hint": "open", "result": "fixed"}
            for paragraph in (1, 2)
        ]
        valid = {
            "style": {"format": 1, "consent": "on", "rules": [], "observations": [], "updated": ""},
            "practice": {"format": 1, "consent": "on", "entries": entries, "updated": ""},
        }
        observation = {"article": article, "kind": "shorter-intro", "note": "Cut the intro"}
        broken = {
            "style": (
                (b"{broken", "corrupt_record"),
                (b"\xff\xfe{}", "corrupt_record"),
                ({**valid["style"], "rules": {}}, "corrupt_record"),
                ({**valid["style"], "observations": [{**observation, "extra": 1}]}, "corrupt_record"),
                ({**valid["style"], "consent": "yes"}, "corrupt_record"),
                ({**valid["style"], "observations": [{**observation, "kind": "Shorter Intro"}]}, "corrupt_record"),
                ({**valid["style"], "format": 2}, "unsupported_format"),
            ),
            "practice": (
                (b"{broken", "corrupt_record"),
                (b"[]", "corrupt_record"),
                ({**valid["practice"], "path": "/blog/post.md"}, "corrupt_record"),
                ({**valid["practice"], "entries": [{**entries[0], "note": "x"}]}, "corrupt_record"),
                ({**valid["practice"], "entries": [{**entries[0], "paragraph": True}]}, "corrupt_record"),
                ({**valid["practice"], "entries": [{**entries[0], "hint": "maybe"}]}, "corrupt_record"),
                ({**valid["practice"], "format": 2}, "unsupported_format"),
            ),
        }
        reads = {"style": ("style", "show"), "practice": ("practice", "level", "--type", "wordy")}
        writes = {
            "style": (
                ("consent", "style", "on"), ("consent", "style", "off"),
                self.observe(article), self.observe(article, once=True),
                ("style", "rule", "--text", "Lead with the result", "--scope", "blog posts"),
            ),
            "practice": (
                ("consent", "practice", "on"), ("consent", "practice", "off"), self.add(), self.add(once=True),
            ),
        }
        self.store("practice").write_text(json.dumps(valid["practice"]), encoding="utf-8")
        self.assertEqual(self.level("wordy"), "open")
        for kind, cases in broken.items():
            for content, code in cases:
                data = content if isinstance(content, bytes) else json.dumps(content).encode("utf-8")
                with self.subTest(kind=kind, data=data):
                    self.store(kind).write_bytes(data)
                    report = self.ok(*reads[kind])
                    self.assertEqual((report["records"], report["consent"]), ("unreadable", None))
                    self.assertIn("left as is", report["message"])
                    self.assertEqual(report.get("level", "specific"), "specific")
                    self.assertEqual(report.get("rules", []) + report.get("observations", []), [])
                    for write in writes[kind]:
                        self.fails(code, *write)
                        self.assertEqual(self.store(kind).read_bytes(), data)


class LevelTest(HistoryTest):
    def test_first_hint_level(self):
        cases = (
            ("no entries", [], "specific"),
            ("one paragraph fixed under open", [(1, "open")], "specific"),
            ("two paragraphs fixed under direction", [(1, "direction"), (2, "direction")], "direction"),
            ("two paragraphs fixed under open", [(1, "open"), (2, "open")], "open"),
            ("one direction and one open", [(1, "direction"), (2, "open")], "direction"),
            ("the same paragraph twice", [(1, "open"), (1, "open")], "specific"),
            ("one paragraph number in two manuscripts", [(1, "open", "fixed", "a.md"), (1, "open", "fixed", "b.md")],
             "open"),
            ("unsupported or stuck", [(1, "open", "unsupported"), (2, "open", "stuck")], "specific"),
            ("fixed after a specific hint", [(1, "specific"), (2, "specific")], "specific"),
        )
        for index, (name, entries, expected) in enumerate(cases):
            with self.subTest(name):
                self.use_home(f"case-{index}")
                self.ok("consent", "practice", "on")
                levels = [self.ok(*self.add(*entry))["level"] for entry in entries]
                self.assertEqual(self.level(), expected)
                self.assertEqual(levels[-1:], [expected][:len(levels)])

    def test_other_types_do_not_count(self):
        self.ok("consent", "practice", "on")
        self.ok(*self.add(1, "open", problem="wordy"))
        self.ok(*self.add(2, "open", problem="wordy"))
        self.assertEqual(self.level("wordy"), "open")
        self.assertEqual(self.level(), "specific")

    def test_entry_order_does_not_matter(self):
        entries = [
            {"type": "missing-comparison", "manuscript": "chat", "paragraph": paragraph, "hint": "open", "result": result}
            for paragraph, result in ((1, "fixed"), (2, "stuck"), (3, "fixed"))
        ]
        self.home.mkdir()
        for order in itertools.permutations(entries):
            store = {"format": 1, "consent": "on", "entries": list(order), "updated": ""}
            self.store("practice").write_text(json.dumps(store), encoding="utf-8")
            self.assertEqual(self.level(), "open", order)


class PracticeEntryTest(HistoryTest):
    def test_one_entry_per_type_manuscript_and_paragraph(self):
        self.ok("consent", "practice", "on")
        (self.root / "link").symlink_to(self.blog)
        post = self.blog / "post.md"
        self.ok(*self.add(1, "open", "stuck", str(post)))
        self.ok(*self.add(1, "open", "fixed", "post.md"), cwd=self.blog)
        self.ok(*self.add(1, "open", "fixed", str(self.root / "link/post.md")))
        self.ok(*self.add(1, "open", "fixed", str(self.blog / "other.md")))
        self.ok(*self.add(1, "open", "fixed"))
        self.ok(*self.add(1, "open", "fixed", str(post), problem="wordy"))

        def key(path):
            return hashlib.sha256(str(path).encode("utf-8")).hexdigest()[:12]

        entries = self.saved("practice")["entries"]
        for entry in entries:
            self.assertEqual(set(entry), {"type", "manuscript", "paragraph", "hint", "result"})
        self.assertCountEqual(
            [(e["type"], e["manuscript"], e["paragraph"], e["result"]) for e in entries],
            [
                ("missing-comparison", key(post), 1, "fixed"),
                ("missing-comparison", key(self.blog / "other.md"), 1, "fixed"),
                ("missing-comparison", "chat", 1, "fixed"),
                ("wordy", key(post), 1, "fixed"),
            ],
        )
        self.assertRegex(key(post), r"\A[0-9a-f]{12}\Z")
        text = self.store("practice").read_text(encoding="utf-8")
        for fragment in ("post.md", "other.md", "blog", str(self.root)):
            self.assertNotIn(fragment, text)
        self.assertFalse(post.exists())

    def test_parallel_saves_keep_every_entry(self):
        self.ok("consent", "practice", "on")
        with ThreadPoolExecutor(8) as pool:
            attempts = list(pool.map(lambda paragraph: self.run_cli(*self.add(paragraph)), range(1, 9)))
        self.assertEqual([result.returncode for result in attempts], [0] * 8)
        self.assertEqual(sorted(e["paragraph"] for e in self.saved("practice")["entries"]), list(range(1, 9)))

    def test_bad_values_are_refused(self):
        article = self.article()
        self.ok("consent", "style", "on")
        self.ok("consent", "practice", "on")
        rule = ("style", "rule", "--text", "Lead with the result", "--scope")
        for write in (
            self.add(0),
            self.add(manuscript=" "),
            self.observe(article, "Shorter Intro"),
            self.observe(article, "shorter--intro"),
            self.observe(article, note="two\nlines"),
            self.observe(article, note=" "),
            self.observe(article, note="x" * 301),
            rule + ("",),
            rule + ("blog posts", "--kind", "Blog"),
        ):
            with self.subTest(write=write):
                self.fails("invalid_value", *write)
        self.assertEqual(self.saved("style")["observations"] + self.saved("style")["rules"], [])
        self.assertEqual(self.saved("practice")["entries"], [])
        self.assertTrue(self.ok(*self.observe(article, note="x" * 300))["saved"])


class StyleTest(HistoryTest):
    def test_observe_needs_an_existing_article(self):
        self.ok("consent", "style", "on")
        self.fails("not_found", *self.observe("20261221-abcdef"))
        self.fails("invalid_id", *self.observe("../../etc"))
        self.assertEqual(self.saved("style")["observations"], [])

    def test_a_kind_seen_in_two_articles_repeats_until_a_rule_settles_it(self):
        first, second, third = self.article("A"), self.article("B"), self.article("C")
        self.ok("consent", "style", "on")
        self.assertEqual(self.ok(*self.observe(first)), {"saved": True, "repeated": []})
        self.assertEqual(self.ok(*self.observe(first, note="Open with the result"))["repeated"], [])
        self.assertEqual(self.ok(*self.observe(second))["repeated"], ["shorter-intro"])
        self.assertEqual(self.ok(*self.observe(second, "active-voice"))["repeated"], ["shorter-intro"])
        self.assertEqual(self.ok(*self.observe(third, "active-voice"))["repeated"], ["active-voice"])
        shown = self.ok("style", "show")
        self.assertEqual(shown["repeated"], ["active-voice", "shorter-intro"])
        self.assertEqual(
            [o["note"] for o in shown["observations"] if (o["article"], o["kind"]) == (first, "shorter-intro")],
            ["Open with the result"],
        )
        self.assertEqual(self.ok("style", "show", "--article", first)["repeated"], ["shorter-intro"])
        self.assertEqual(self.ok("style", "show", "--article", third)["repeated"], ["active-voice"])
        self.assertEqual(
            self.ok("style", "rule", "--text", "Keep the intro to two sentences", "--scope", "blog posts",
                    "--kind", "shorter-intro"),
            {"saved": True, "rules": 1},
        )
        self.assertEqual(self.ok("style", "show")["repeated"], ["active-voice"])
        self.assertEqual(self.ok("style", "show", "--article", first)["repeated"], [])

    def test_a_rule_needs_no_consent_and_is_stored_once(self):
        rule = ("style", "rule", "--text", "Lead with the result", "--scope")
        self.assertEqual(self.ok(*rule, "blog posts"), {"saved": True, "rules": 1})
        self.assertEqual(self.ok(*rule, "blog posts"), {"saved": True, "rules": 1})
        self.assertEqual(self.ok(*rule, "release notes"), {"saved": True, "rules": 2})
        shown = self.ok("style", "show")
        self.assertEqual(shown["consent"], None)
        self.assertCountEqual(shown["rules"], [
            {"text": "Lead with the result", "scope": "blog posts", "kind": ""},
            {"text": "Lead with the result", "scope": "release notes", "kind": ""},
        ])


class ReinstallTest(HistoryTest):
    def test_a_reinstalled_copy_reads_the_same_records(self):
        article = self.article()
        self.ok("consent", "style", "on")
        self.ok("consent", "practice", "on")
        self.ok(*self.observe(article))
        self.ok("style", "rule", "--text", "Lead with the result", "--scope", "blog posts")
        self.ok(*self.add(1, "open"))
        self.ok(*self.add(2, "open"))
        before = {kind: self.store(kind).read_bytes() for kind in ("style", "practice")}
        copy = self.root / "reinstalled/record.py"
        copy.parent.mkdir()
        shutil.copy(SCRIPT, copy)
        for read in (("practice", "level", "--type", "missing-comparison"), ("style", "show")):
            result = subprocess.run(
                [sys.executable, "-I", str(copy), *read], cwd=self.blog, env=self.env, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            reinstalled = json.loads(result.stdout)
            self.assertEqual(reinstalled, self.ok(*read))
            self.assertEqual(reinstalled["records"], "ok")
        self.assertEqual(self.level(), "open")
        self.assertEqual({kind: self.store(kind).read_bytes() for kind in ("style", "practice")}, before)


if __name__ == "__main__":
    unittest.main()
