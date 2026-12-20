"""Replay a writing case with an explicit skill, without it, or with no invocation.

Each run uses real model quota. Keep the private output folder outside the plugin.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from run import command

PLUGIN = Path(__file__).resolve().parents[2] / "plugins/writing"
DATA = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf8"))
CASES = {case["id"]: case for case in DATA["cases"]}
PREFIX = {"codex": "$", "claude": "/writing:", "agy": "/"}


def prepare(work, files, installed=True):
    if installed:
        shutil.copytree(PLUGIN, work / ".agents")
    for name, content in files.items():
        (work / name).write_text(content, encoding="utf8")


def cli(tool, work, installed, auto=False):
    args = command(tool, "help", work)
    if tool == "codex":
        args[2:2] = ["-c", f'projects.{json.dumps(str(work))}.trust_level="trusted"']
    else:
        args.remove("--disable-slash-commands")
        if tool == "agy":
            args[1:1] = ["--no-server"]
            args[args.index("accept-edits")] = "auto"
        else:
            args.remove("--safe-mode")
            if auto:
                args[args.index("acceptEdits")] = "auto"
            args[args.index("Read,Glob,Grep,Edit,Write")] += ",Bash"
            args[1:1] = ["--setting-sources", "", "--allowedTools", "Bash(python3 *)"]
            if installed:
                args[1:1] = ["--plugin-dir", str(work / ".agents")]
    return args


def snapshot(path):
    return {
        str(p.relative_to(path)): p.read_bytes().decode("utf8", errors="replace")
        for p in path.rglob("*") if p.is_file() and not p.is_symlink()
    }


def response(tool, transcript):
    answer = ""
    problems = []
    for line in transcript.read_text(encoding="utf8").splitlines():
        event = json.loads(line)
        if tool == "codex" and event.get("type") == "item.completed":
            item = event["item"]
            if item["type"] == "agent_message" and item.get("phase") != "commentary":
                answer = item["text"]
        if tool == "claude" and event.get("type") == "result":
            answer = event.get("result", "")
            if event.get("is_error") or event.get("permission_denials"):
                problems.append("error or permission denial")
        if tool == "agy" and event.get("event") == "result":
            result = event["result"]
            answer = result.get("response", "")
            if result.get("status") != "SUCCESS" or result.get("denied_actions"):
                problems.append("error or permission denial")
    if not answer.strip():
        problems.append("empty answer")
    return answer, problems


def execute(tool, work, home, folder, prompt, installed=True, auto=False):
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    args = cli(tool, work, installed, auto)
    home.mkdir(mode=0o700, exist_ok=True)
    if tool == "agy":
        args[1:1] = ["--add-dir", str(home)]
    if tool == "codex":
        args += ["--add-dir", str(home)]
    before = snapshot(work)
    records = snapshot(home)
    with (folder / "events.jsonl").open("wb") as out, (folder / "stderr").open("wb") as err:
        try:
            status = subprocess.run(
                args + [prompt], cwd=work, env=dict(os.environ, WRITING_HOME=str(home)),
                stdin=subprocess.DEVNULL, stdout=out, stderr=err, timeout=240,
            ).returncode
        except subprocess.TimeoutExpired:
            status = "timeout"
    after = snapshot(work)
    for name in list(before):
        if name.startswith(".agents/") and before[name] == after.get(name):
            del before[name], after[name]
    record = {
        "cwd": str(work), "args": args, "prompt": prompt, "exit": status,
        "inputs": before, "files": after, "previous": records, "records": snapshot(home),
    }
    (folder / "record.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    if status:
        raise RuntimeError(f"{tool} exited with {status}. See {folder}")
    answer, problems = response(tool, folder / "events.jsonl")
    (folder / "answer.md").write_text(answer, encoding="utf8")
    if problems:
        raise RuntimeError(f"{tool}: {', '.join(problems)}. See {folder}")
    return record


def trial(tool, case_id, arm, folder):
    case = CASES[case_id]
    prompt = case["prompt"]
    if arm == "explicit":
        skill = "writing-help" if case_id == "help" else "writing"
        prompt = PREFIX[tool] + skill + " " + prompt
    with tempfile.TemporaryDirectory(prefix="clippings-") as temp:
        work = Path(temp).resolve() / "blog"
        work.mkdir()
        home = work.parent / "private"
        files = {name: DATA["materials"][key] for name, key in case["files"].items()}
        installed = arm != "control"
        prepare(work, files, installed)
        return execute(tool, work, home, folder, prompt, installed, auto=case_id == "draft")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tool", choices=PREFIX)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("arm", choices=["control", "explicit", "ordinary"])
    parser.add_argument("folder", type=Path)
    ns = parser.parse_args()
    trial(ns.tool, ns.case, ns.arm, ns.folder)
