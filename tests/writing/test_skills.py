import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "plugins/writing"
SKILLS = PLUGIN / "skills"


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
