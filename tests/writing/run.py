"""Run one writing request in a temporary workspace. Real CLI runs use account quota."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile


def command(tool, case_id, work):
    if tool == "codex":
        args = ["codex", "exec"]
        if case_id == "help":
            # --disable plugins alone still let a personal tutoring skill run.
            roots = [Path.home() / ".agents/skills", Path.home() / ".codex/skills"]
            names = sorted({p.parent.name for root in roots for p in root.glob("*/SKILL.md")})
            disable = ",".join("{name=" + json.dumps(n) + ", enabled=false}" for n in names)
            args += ["-c", "skills.bundled.enabled=false", "-c", f"skills.config=[{disable}]"]
        return args + [
            "--ignore-user-config", "--disable", "apps", "--disable", "plugins",
            "--disable", "hooks", "--no-subagents", "--ephemeral", "--skip-git-repo-check",
            "-s", "workspace-write", "-m", "gpt-6.3-astra", "-c", 'model_reasoning_effort="high"',
            "--json",
        ]
    if tool == "claude":
        return [
            "claude", "--safe-mode", "--disable-slash-commands", "--strict-mcp-config",
            "--no-session-persistence", "--tools", "Read,Glob,Grep,Edit,Write",
            "--permission-mode", "acceptEdits", "--model", "claude-opus-5-5",
            "--effort", "high", "--settings", '{"fastMode":false}',
            "--verbose", "--output-format", "stream-json", "-p",
        ]
    reads = ["ls", "ls -la", f"ls -la {work}", "pwd"]
    settings = {"permissions": {"allow": [f"command({cmd})" for cmd in reads]}}
    # The pairs request uses a read-only Python comparison that needs command review.
    mode = "auto" if case_id == "pairs" else "accept-edits"
    return [
        "agy", "--settings", json.dumps(settings), "--sandbox", "--disable-slash-commands",
        "--mode", mode, "--model", "gemini-4-neon-high",
        "--output-format", "stream-json", "--print-timeout", "180s", "-p",
    ]


def run(tool, case, folder, materials):
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="notes-") as temp:
        work = Path(temp).resolve()
        inputs = {name: materials[key] for name, key in case["files"].items()}
        for name, content in inputs.items():
            if Path(name).name != name or not name.endswith(".md"):
                raise ValueError(name)
            (work / name).write_text(content, encoding="utf8")
        args = command(tool, case["id"], work)
        with (folder / "events.jsonl").open("wb") as out, (folder / "stderr").open("wb") as err:
            try:
                proc = subprocess.run(
                    args + [case["prompt"]], cwd=work, stdin=subprocess.DEVNULL,
                    stdout=out, stderr=err, timeout=210,
                )
                status = proc.returncode
            except subprocess.TimeoutExpired:
                status = "timeout"
        files = {
            str(p.relative_to(work)): p.read_text(encoding="utf8", errors="replace")
            for p in work.rglob("*") if not p.is_symlink() and p.is_file()
        }
        record = {
            "cwd": str(work), "args": args, "prompt": case["prompt"],
            "inputs": inputs, "exit": status, "files": files,
        }
        (folder / "record.json").write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
        )
        # A zero exit still needs a transcript check for an empty or contaminated answer.
        if status != 0:
            raise SystemExit(f"{tool} exited with {status}. See {folder / 'stderr'}")


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf8"))
    cases = {entry["id"]: entry for entry in data["cases"]}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tool", choices=["codex", "claude", "agy"])
    parser.add_argument("case", choices=cases)
    parser.add_argument("folder", type=Path, help="New private directory for this trial")
    ns = parser.parse_args()
    run(ns.tool, cases[ns.case], ns.folder, data["materials"])
