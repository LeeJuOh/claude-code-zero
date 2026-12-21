"""Replay a writing case with an explicit skill, without it, or with no invocation.

Each run uses real model quota. Keep the private output folder outside the plugin.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

from run import command

PLUGIN = Path(__file__).resolve().parents[2] / "plugins/writing"
DATA = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf8"))
CASES = {case["id"]: case for case in DATA["cases"]}
PREFIX = {"codex": "$", "claude": "/writing:", "agy": "/"}
CONVERSATION = {"claude": "session_id", "codex": "thread_id", "agy": "conversation_id"}


def prepare(work, files, installed=True):
    if installed:
        shutil.copytree(PLUGIN, work / ".agents")
    for name, content in files.items():
        (work / name).write_text(content, encoding="utf8")


def cli(tool, work, installed, auto=False, subagents=False):
    args = command(tool, "help", work)
    if tool == "codex":
        args[2:2] = ["-c", f'projects.{json.dumps(str(work))}.trust_level="trusted"']
        if subagents:
            args[args.index("--no-subagents")] = "--subagents"
    else:
        args.remove("--disable-slash-commands")
        if tool == "agy":
            args[1:1] = ["--no-server"]
            args[args.index("accept-edits")] = "auto"
        else:
            args.remove("--safe-mode")
            if auto:
                args[args.index("acceptEdits")] = "auto"
            args[args.index("Read,Glob,Grep,Edit,Write")] += ",Bash,Agent" if subagents else ",Bash"
            args[1:1] = ["--setting-sources", "", "--allowedTools", "Bash(python3 *)"]
            if installed:
                args[1:1] = ["--plugin-dir", str(work / ".agents")]
    return args


def kept(tool, args, resume):
    """Save the conversation so a later run can continue it, and continue `resume` when given."""
    if tool == "claude":
        args.remove("--no-session-persistence")
        if resume:
            args[1:1] = ["--resume", resume]
    if tool == "codex":
        args.remove("--ephemeral")
        if resume:
            # The thread keeps its subagent choice, and codex refuses the flag on a resumed run.
            # `resume` rejects -s and --add-dir after it, so they stay before it.
            args[:] = [arg for arg in args if arg not in ("--subagents", "--no-subagents")]
            args += ["resume", resume]
    if tool == "agy" and resume:
        args[1:1] = ["--conversation", resume]


def conversation(tool, transcript):
    for line in transcript.read_text(encoding="utf8").splitlines():
        found = json.loads(line).get(CONVERSATION[tool])
        if found:
            return found
    return None


def snapshot(path):
    return {
        str(p.relative_to(path)): p.read_bytes().decode("utf8", errors="replace")
        for p in path.rglob("*") if p.is_file() and not p.is_symlink()
    }


def response(tool, transcript):
    answer = ""
    problems = []
    denials = []
    for line in transcript.read_text(encoding="utf8").splitlines():
        event = json.loads(line)
        if tool == "codex" and event.get("type") == "item.completed":
            item = event["item"]
            if item["type"] == "agent_message" and item.get("phase") != "commentary":
                answer = item["text"]
        if tool == "claude" and event.get("type") == "result":
            answer = event.get("result", "")
            denials = event.get("permission_denials") or []
            if event.get("is_error"):
                problems.append("error result")
        if tool == "agy" and event.get("event") == "result":
            result = event["result"]
            answer = result.get("response", "")
            denials = result.get("denied_actions") or []
            if result.get("status") != "SUCCESS":
                problems.append(f"status {result.get('status')}")
    if not answer.strip():
        problems.append("empty answer")
    return answer, problems, denials


def contains(value, text):
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        return any(contains(item, text) for item in value)
    return isinstance(value, str) and text in value


def follow(proc, events, work, author_edit, timeout):
    """Wait for the CLI, and make the author edit the first time an event contains its text."""
    deadline = time.monotonic() + timeout
    buffer = b""
    edited = False
    if author_edit:
        # Antigravity reports a finished read as a line and byte count, without the text.
        data = (work / author_edit["file"]).read_bytes()
        marks = author_edit["seen"], f"{len(data.splitlines())} lines, {len(data)} bytes"
    while True:
        status = proc.poll()
        *lines, buffer = (buffer + events.read()).split(b"\n")
        for line in lines:
            if author_edit and any(contains(json.loads(line), mark) for mark in marks):
                path = work / author_edit["file"]
                old, new = author_edit["replace"]
                text = path.read_text(encoding="utf8")
                edited = old in text
                if edited:
                    path.write_text(text.replace(old, new, 1), encoding="utf8")
                author_edit = None
        if status is not None:
            return status, edited
        if time.monotonic() > deadline:
            proc.kill()
            proc.wait()
            return "timeout", edited
        time.sleep(0.05)


def execute(tool, work, home, folder, prompt, installed=True, auto=False, subagents=False,
            author_edit=None, timeout=240, keep=False, resume=None):
    """Run one turn. keep saves the conversation and records its id; resume continues an id."""
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    args = cli(tool, work, installed, auto, subagents)
    home.mkdir(mode=0o700, exist_ok=True)
    if tool == "agy":
        args[1:1] = ["--add-dir", str(home)]
        if timeout != 240:
            args[args.index("180s")] = f"{timeout - 60}s"
    if tool == "codex":
        args += ["--add-dir", str(home)]
    if keep or resume:
        kept(tool, args, resume)
    before = snapshot(work)
    records = snapshot(home)
    events = folder / "events.jsonl"
    with events.open("wb") as out, events.open("rb") as stream, (folder / "stderr").open("wb") as err:
        proc = subprocess.Popen(
            args + [prompt], cwd=work, env=dict(os.environ, WRITING_HOME=str(home)),
            stdin=subprocess.DEVNULL, stdout=out, stderr=err,
        )
        try:
            status, edited = follow(proc, stream, work, author_edit, timeout)
        except BaseException:
            proc.kill()
            raise
    after = snapshot(work)
    for name in list(before):
        if name.startswith(".agents/") and before[name] == after.get(name):
            del before[name], after[name]
    record = {
        "cwd": str(work), "args": args, "prompt": prompt, "exit": status,
        "inputs": before, "files": after, "previous": records, "records": snapshot(home),
        "author_edit": edited,
    }
    if status == 0:
        answer, problems, denials = response(tool, events)
        record["denials"] = denials
        if keep or resume:
            record["conversation"] = conversation(tool, events)
    (folder / "record.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    if status:
        raise RuntimeError(f"{tool} exited with {status}. See {folder}")
    (folder / "answer.md").write_text(answer, encoding="utf8")
    if denials:
        print(f"{tool}: permission denials recorded ({len(denials)}). See {folder}", file=sys.stderr)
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
        options = {key: case[key] for key in ("subagents", "author_edit", "timeout") if key in case}
        return execute(tool, work, home, folder, prompt, installed, auto=case.get("auto", case_id == "draft"), **options)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tool", choices=PREFIX)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("arm", choices=["control", "explicit", "ordinary"])
    parser.add_argument("folder", type=Path)
    ns = parser.parse_args()
    trial(ns.tool, ns.case, ns.arm, ns.folder)
