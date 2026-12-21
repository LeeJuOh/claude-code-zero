import json
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "plugins/writing"
SKILLS = PLUGIN / "skills"
CHECK = SKILLS / "writing/scripts/check.py"


class WritingSkills(unittest.TestCase):
    def test_bundle(self):
        catalog = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        manifest = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text())
        entries = [p for p in catalog["plugins"] if p["name"] == manifest["name"]]
        self.assertEqual(len(entries), 1)
        self.assertEqual(ROOT / entries[0]["source"], PLUGIN)
        self.assertEqual(entries[0]["description"], manifest["description"])
        self.assertIn("version", entries[0])
        self.assertNotIn("version", manifest)

    def test_shared_references(self):
        def targets(path):
            links = re.findall(r"\]\(([^)]+)\)", path.read_text())
            return {(path.parent / link).resolve() for link in links}

        shared = []
        for name in ("writing", "writing-help"):
            entry = SKILLS / name / "SKILL.md"
            header = entry.read_text().split("---", 2)[1]
            self.assertIn(f"name: {name}\n", header)
            self.assertRegex(header, r"\ndescription: \S")
            self.assertIn("disable-model-invocation: true", header)
            policy = (entry.parent / "agents/openai.yaml").read_text()
            self.assertIn("allow_implicit_invocation: false", policy)
            shared.append(targets(entry))
        common = {p.name for p in shared[0] & shared[1]}
        self.assertTrue({"tasks.md", "principles.md"} <= common)
        for path in SKILLS.rglob("*.md"):
            for target in targets(path):
                self.assertTrue(target.is_file() and PLUGIN in target.parents, target)

    def test_multiple_edits_keep_pair_order(self):
        script = SKILLS / "writing/scripts/check.py"
        args = ["5ms", "5ms", "2s", "2ms", "`x`", "`y`"]
        output = subprocess.check_output([sys.executable, script, *args])
        first, second, third = map(json.loads, output.splitlines())
        self.assertEqual(first, {})
        self.assertEqual(second["literals"], {"before": ["2s"], "after": ["2ms"]})
        self.assertEqual(third["literals"], {"before": ["`x`"], "after": ["`y`"]})

    def test_literal_changes(self):
        data = json.loads(Path(__file__).with_name("cases.json").read_text())
        pairs = data["materials"]["pairs"].strip().split("\n\n")
        self.assertEqual(len(pairs), 9)
        for i, pair in enumerate(pairs, start=1):
            with self.subTest(pair=i):
                args = [line.split(" | ")[1] for line in pair.splitlines()]
                script = SKILLS / "writing/scripts/check.py"
                result = json.loads(subprocess.check_output([sys.executable, script, *args]))
                if i in (1, 2):
                    self.assertFalse(result)
                elif i in (5, 6, 9):
                    self.assertIn("literals", result)
                    if i == 6:
                        self.assertEqual(result["literals"]["before"], ["500ms", "200ms"])
                        self.assertEqual(result["literals"]["after"], ["200ms", "500ms"])
                else:
                    self.assertIn("qualifiers", result)


class SaveEdits(unittest.TestCase):
    def manuscript(self, data, mode=0o644):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "post.md"
        path.write_bytes(data)
        path.chmod(mode)
        return path

    def run_check(self, *args):
        return subprocess.run([sys.executable, "-I", CHECK, *args], capture_output=True, text=True)

    def save(self, path, *args):
        result = self.run_check("--save", path, *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return [json.loads(line) for line in result.stdout.splitlines()]

    def results(self, path, *args):
        return [line["result"] for line in self.save(path, *args)]

    def test_each_result(self):
        path = self.manuscript(
            b"Intro stays.\nRetry after 5ms.\nOld wording here.\nTwice.\nTwice.\nNew wording here.\n"
        )
        pairs = [
            "Intro stays.", "Intro stays.",
            "Old wording here.", "Better wording here.",
            "Retry after 5ms.", "Retry after 50ms.",
            "Earlier wording.", "New wording here.",
            "Twice.", "Once.",
            "Not in the file.", "Anything.",
        ]
        lines = self.save(path, *pairs)
        self.assertEqual([line.pop("result") for line in lines],
                         ["same", "saved", "flagged", "already", "changed", "changed"])
        plain = subprocess.check_output([sys.executable, CHECK, *pairs], text=True)
        self.assertEqual(lines, [json.loads(line) for line in plain.splitlines()])
        self.assertEqual(
            path.read_bytes(),
            b"Intro stays.\nRetry after 5ms.\nBetter wording here.\nTwice.\nTwice.\nNew wording here.\n",
        )

    def test_author_edit_is_kept(self):
        path = self.manuscript(b"First, as the author rewrote it.\nSecond draft.\n")
        pairs = ["First draft.", "First polished.", "Second draft.", "Second polished."]
        self.assertEqual(self.results(path, *pairs), ["changed", "saved"])
        self.assertEqual(path.read_bytes(), b"First, as the author rewrote it.\nSecond polished.\n")

    def test_repeat_changes_nothing(self):
        path = self.manuscript(b"Use a lock\nShip it now now.\n")
        pairs = ["Use a lock", "Use a lock.", "Ship it now now.", "Ship it now."]
        self.assertEqual(self.results(path, *pairs), ["saved", "saved"])
        saved = path.read_bytes()
        self.assertEqual(saved, b"Use a lock.\nShip it now.\n")
        self.assertEqual(self.results(path, *pairs), ["already", "already"])
        self.assertEqual(path.read_bytes(), saved)

    def test_line_endings_and_mode_kept(self):
        path = self.manuscript(b"# Title\r\n\r\nFirst line\r\nends here.\r\nLast.\r\n", mode=0o640)
        self.assertEqual(self.results(path, "First line\nends here.", "First line\nnow ends here."), ["saved"])
        self.assertEqual(path.read_bytes(), b"# Title\r\n\r\nFirst line\r\nnow ends here.\r\nLast.\r\n")
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o640)

    def test_save_keeps_the_same_file(self):
        path = self.manuscript(b"Old wording here.\nLast.\n")

        def identity():
            info = path.stat()
            return info.st_ino, getattr(info, "st_birthtime", None)

        before = identity()
        self.assertEqual(self.results(path, "Old wording here.", "New wording."), ["saved"])
        self.assertEqual(path.read_bytes(), b"New wording.\nLast.\n")
        self.assertEqual(identity(), before)

    def test_flagged_pairs_wait_for_approval(self):
        data = json.loads(Path(__file__).with_name("cases.json").read_text())
        for i, pair in enumerate(data["materials"]["pairs"].strip().split("\n\n"), start=1):
            with self.subTest(pair=i):
                original, revision = [line.split(" | ")[1] for line in pair.splitlines()]
                before = f"앞 문장.\n{original}\n뒤 문장.\n".encode()
                after = f"앞 문장.\n{revision}\n뒤 문장.\n".encode()
                path = self.manuscript(before)
                expected = "same" if i == 1 else "saved" if i == 2 else "flagged"
                self.assertEqual(self.results(path, original, revision), [expected])
                self.assertEqual(path.read_bytes(), after if i == 2 else before)
                if i > 2:
                    self.assertEqual(self.results(path, "--approve", "1", original, revision), ["saved"])
                    self.assertEqual(path.read_bytes(), after)

    def test_unreadable_file_is_an_error(self):
        path = self.manuscript(b"\xff\xfe not text\n")
        missing = path.with_name("missing.md")
        for target, code in ((missing, "manuscript_missing"), (path, "manuscript_unreadable")):
            with self.subTest(code=code):
                result = self.run_check("--save", target, "Old.", "New.")
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertEqual(json.loads(result.stderr)["error"], code)
        self.assertFalse(missing.exists())
        self.assertEqual(path.read_bytes(), b"\xff\xfe not text\n")
