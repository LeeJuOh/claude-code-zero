"""Behavior tests for the writing record CLI. Run: python3 -m unittest tests/writing/test_record.py"""
import json
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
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


if __name__ == "__main__":
    unittest.main()
