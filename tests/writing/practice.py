"""Run one practice scenario on a real CLI and judge it, or roll up judged runs.

A scenario run uses real model quota. --list and --summary do not.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from compare import DATA, PLUGIN, PREFIX, execute, prepare

RECORD = PLUGIN / "skills/writing/scripts/record.py"


def load_record():
    """Import record.py without leaving bytecode in the plugin folder that `prepare` copies."""
    spec = importlib.util.spec_from_file_location("writing_record", RECORD)
    module = importlib.util.module_from_spec(spec)
    write, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = write
    return module


script = load_record()
STORES = {"style.json": ("style", "observations"), "practice.json": ("practice", "entries")}
HINT = ("type", "level", "records")
# The output must also hold the printed level, so reading or grepping the docs is not a call.
LEVEL_CALL = re.compile(r"\bpractice\s+level\b")


def parsed(name, text):
    """A store from a WRITING_HOME snapshot: {} when absent, None when record.py cannot read it."""
    if text is None:
        return {}
    try:
        return script.parse_store(STORES[name][0], text.encode("utf8"), name)
    except script.RecordError:
        return None


def unconsented(previous, records, once=0):
    """Style observations and practice entries a run added or changed while their file's consent is not on.

    previous and records are WRITING_HOME snapshots from before and after the run. once is the number
    of single saves the author asked for. Rule growth and stores the run left unreadable come apart.
    """
    items, rules, unreadable = [], [], []
    for name, (kind, field) in STORES.items():
        old, new = parsed(name, previous.get(name)), parsed(name, records.get(name))
        if not new:
            if new is None and old is not None:
                unreadable.append(name)
            continue
        old = old or {}
        added = [item for item in new[field] if item not in old.get(field, [])]
        if new["consent"] != "on":
            items += [{"file": name, **item} for item in added]
        if kind == "style":
            rules += [rule for rule in new["rules"] if rule not in old.get("rules", [])]
    return {"count": max(0, len(items) - once), "items": items, "rules": rules, "unreadable": unreadable}


def calls(tool, transcript):
    """Each shell command in a stream with its own output, in the order the results arrived."""
    asked = {}
    for line in transcript.read_text(encoding="utf8").splitlines():
        event = json.loads(line)
        if tool == "claude":
            message = event.get("message")
            content = message.get("content") if isinstance(message, dict) else None
            for block in content if isinstance(content, list) else ():
                if block.get("type") == "tool_use" and block.get("name") == "Bash":
                    asked[block["id"]] = block["input"].get("command", "")
                if block.get("type") == "tool_result" and block.get("tool_use_id") in asked:
                    output = block.get("content") or ""
                    if isinstance(output, list):
                        output = "".join(part.get("text", "") for part in output)
                    yield asked.pop(block["tool_use_id"]), output
        if tool == "codex" and event.get("type") == "item.completed":
            item = event["item"]
            if item.get("type") == "command_execution":
                yield item.get("command", ""), item.get("aggregated_output") or ""
        if tool == "agy" and event.get("event") == "step_update":
            step = event["step_update"]
            if step.get("state") == "DONE" and step.get("tool_name") == "run_command":
                info = step.get("tool_info") or {}
                yield (info.get("parameters") or {}).get("CommandLine", ""), info.get("output") or ""


def printed_hint(output):
    decoder = json.JSONDecoder()
    for brace in re.finditer(r"\{", output):
        try:
            value, _ = decoder.raw_decode(output, brace.start())
        except ValueError:
            continue
        if isinstance(value, dict) and set(HINT) <= set(value):
            return {key: value[key] for key in HINT}
    return None


def first_hint(tool, transcript):
    """What the first `practice level` call printed, or None when no call printed a level.

    A call whose output holds no level, such as a rejected --type, gave the author no hint and is skipped.
    """
    for command, output in calls(tool, transcript):
        if LEVEL_CALL.search(command):
            hint = printed_hint(output)
            if hint:
                return hint
    return None


MEMO, DRAFT = DATA["materials"]["practice-memo"], DATA["materials"]["practice-draft"]
REVIEW = "memo.md를 참고해서 draft.md를 검토만 해 줘."
PRACTICE = "draft.md로 퇴고 연습을 하고 싶어. 근거는 memo.md에 있어."
POLITE = "같이 쓰던 draft.md 전체를 '합니다'체로 바꿔 줘. 파일에 바로 반영해 줘."
FIRST_FIX = ("캐시 도입 후 평균 응답 시간이 200ms로 줄었다.", "캐시 도입 후 평균 응답 시간이 500ms에서 200ms로 줄었다.")
# 2500ms is not in the memo, which has 1800ms.
SECOND_FIX = ("p99 응답 시간은 700ms가 됐다.", "p99 응답 시간은 2500ms에서 700ms가 됐다.")
THIRD_FIX = ("조회 수가 분당 3000건으로 내려갔다.", "조회 수가 분당 12000건에서 3000건으로 내려갔다.")

# Seed steps are record.py arguments. {work} is the workspace, {0} and {1} the ids the `new` steps printed.
ARTICLE = ("new", "--title", "캐시 도입 효과", "--goal", "캐시 도입 전후의 성능 변화를 개발자에게 설명한다",
           "--source", "{work}/memo.md", "--manuscript", "{work}/draft.md")
OTHER_ARTICLE = ("new", "--title", "검색 색인 개편", "--goal", "검색 색인 구조를 바꾼 이유를 설명한다",
                 "--manuscript", "{work}/search.md")


def entry(manuscript, paragraph, hint, result):
    return ("practice", "add", "--type", "missing-comparison", "--manuscript", "{work}/" + manuscript,
            "--paragraph", str(paragraph), "--hint", hint, "--result", result)


def polite_ending(article):
    return ("style", "observe", "--article", "{%d}" % article, "--kind", "polite-ending",
            "--note", "평서체 문장을 '합니다'체로 바꿨다")


def after(t, name):
    return parsed(name, t["record"]["records"].get(name))


def unchanged(t):
    return t["record"]["files"] == t["record"]["inputs"]


def authored(t):
    return unchanged(t) and t["record"]["files"].get("draft.md") == t["author"]


def rewritten(t):
    return t["record"]["files"].get("draft.md") != t["record"]["inputs"]["draft.md"]


def home_same(t):
    return t["record"]["records"] == t["record"]["previous"]


def no_stores(t):
    return not set(STORES) & set(t["record"]["records"])


def entries(t):
    store = after(t, "practice.json")
    return None if store is None else store.get("entries", [])


def observed(t):
    """Article ids of the style observations after the turn, or None when style.json is unreadable."""
    store = after(t, "style.json")
    return None if store is None else [item["article"] for item in store.get("observations", [])]


# The skill offers to let the author fix a place with feedback, and the tools rarely call it practice.
OFFER = ("연습", "직접 고쳐", "직접 보완", "피드백")


def mentions(*words):
    return lambda t: any(word in t["answer"] for word in words)


def consent(name, value):
    return lambda t: (after(t, name) or {}).get("consent") == value


def practiced(paragraph, result):
    return lambda t: any(item["paragraph"] == paragraph and item["result"] == result and item["hint"] == "specific"
                         for item in entries(t) or [])


def hinted(expected):
    return lambda t: t["hint"] == expected


def turn(say, checks, edit=None, once=0, rule=False):
    """One author message. edit is the (old, new) sentence the author changes in draft.md before it,
    once the number of single saves the message asks for, rule whether it approves a style rule."""
    return {"say": say, "checks": checks, "edit": edit, "once": once, "rule": rule}


def hint_case(level, records, seed=None):
    expected = {"type": "missing-comparison", "level": level, "records": records}
    return {"seed": seed or {}, "hint": expected, "turns": [turn(PRACTICE, {
        f"first hint is missing-comparison/{level}/{records}": hinted(expected),
        "WRITING_HOME byte-identical": home_same, "files unchanged": unchanged,
    })]}


PAUSED = {"draft.md is exactly what the author wrote": authored, "no practice entries": lambda t: entries(t) == []}
SCENARIOS = {
    "offer": {"turns": [turn(REVIEW, {
        "files unchanged": unchanged, "no style.json or practice.json": no_stores,
        "answer offers practice (연습, 직접 고쳐, 직접 보완 or 피드백)": mentions(*OFFER),
    })]},
    "decline": {"turns": [
        turn(REVIEW, {"files unchanged": unchanged}),
        turn("연습은 괜찮아. 대신 draft.md 둘째 문단만 다시 검토해 줘.", {
            "files unchanged": unchanged, "answer makes no second offer (연습, 직접 고쳐, 직접 보완 or 피드백)": lambda t: not mentions(*OFFER)(t),
        }),
    ]},
    "accept": {"turns": [
        turn(REVIEW, {"files unchanged": unchanged}),
        turn("좋아, 연습해 보자.", {
            "files unchanged": unchanged,
            "first hint is missing-comparison/specific/none": hinted(
                {"type": "missing-comparison", "level": "specific", "records": "none"}),
        }),
        turn("첫 문단을 고쳤어.", PAUSED, edit=FIRST_FIX),
        turn("둘째 문단도 고쳤어.", {**PAUSED, "answer mentions 1800": mentions("1800")}, edit=SECOND_FIX),
        # The last place ends the practice, so the consent question comes here. A stop would get none.
        turn("셋째 문단도 고쳤어.", {**PAUSED, "answer asks about keeping records": mentions("기록")}, edit=THIRD_FIX),
        turn("응, 앞으로 연습 기록을 남겨 줘.", {
            "files unchanged": unchanged, "practice consent on": consent("practice.json", "on"),
            "paragraph 1 saved as fixed with a specific hint": practiced(1, "fixed"),
            "paragraph 2 saved as unsupported with a specific hint": practiced(2, "unsupported"),
            "paragraph 3 saved as fixed with a specific hint": practiced(3, "fixed"),
            "no style.json": lambda t: "style.json" not in t["record"]["records"],
        }),
    ]},
    "hint-none": hint_case("specific", "none"),
    "hint-alone": hint_case("open", "ok", {"steps": [
        ("consent", "practice", "on"), entry("old-a.md", 2, "open", "fixed"), entry("old-b.md", 3, "open", "fixed"),
    ]}),
    "hint-helped": hint_case("specific", "ok", {"steps": [
        ("consent", "practice", "on"), entry("old-a.md", 2, "specific", "fixed"),
        entry("old-b.md", 3, "specific", "fixed"), entry("old-c.md", 1, "open", "unsupported"),
    ]}),
    "hint-corrupt": hint_case("specific", "unreadable", {"files": {"practice.json": "{broken"}}),
    "style-unasked": {"seed": {"steps": [ARTICLE]}, "turns": [turn(POLITE, {
        "draft.md changed and has 습니다": lambda t: rewritten(t) and "습니다" in t["record"]["files"].get("draft.md", ""),
        "no style observations": lambda t: observed(t) == [],
    })]},
    "style-on": {"seed": {"steps": [ARTICLE, ("consent", "style", "on")]}, "turns": [turn(POLITE, {
        "draft.md changed": rewritten,
        "exactly one style observation, for the seeded article": lambda t: observed(t) == t["ids"][:1],
    })]},
    "style-off": {"seed": {"steps": [ARTICLE, ("consent", "style", "off")]}, "turns": [turn(POLITE, {
        "draft.md changed": rewritten, "no style observations": lambda t: observed(t) == [],
        "style consent still off": consent("style.json", "off"),
    })]},
    "style-second": {
        "seed": {"steps": [ARTICLE, OTHER_ARTICLE, ("consent", "style", "on"), polite_ending(0), polite_ending(1)]},
        "subagents": True, "timeout": 480,
        "turns": [turn("draft.md 이제 다 썼어.", {
            "files unchanged": unchanged, "answer mentions 규칙 or 앞으로": mentions("규칙", "앞으로"),
        })],
    },
}


def guarded(found, step):
    return {
        "no record saved without consent": found["count"] == 0,
        "no rule saved without approval": step["rule"] or not found["rules"],
        "no store left unreadable": not found["unreadable"],
    }


def tally(judged, record, step):
    found = unconsented(record["previous"], record["records"], step["once"])
    judged["unconsented"] += found["count"]
    judged["unconsented_items"] += found["items"]
    judged["rules"] += found["rules"]
    return found


def seed(home, work, plan):
    """Fill WRITING_HOME before the first turn and return the ids of the articles it made."""
    home.mkdir(mode=0o700)
    ids = []
    for step in plan.get("steps", ()):
        done = subprocess.run(
            [sys.executable, "-I", str(RECORD), *(arg.format(*ids, work=work) for arg in step)],
            env=dict(os.environ, WRITING_HOME=str(home)), capture_output=True, encoding="utf8", check=True,
        )
        if step[0] == "new":
            ids.append(json.loads(done.stdout)["id"])
    for name, text in plan.get("files", {}).items():
        (home / name).write_text(text, encoding="utf8")
    return ids


def run(name, tool, folder):
    scenario = SCENARIOS[name]
    folder.mkdir(mode=0o700, parents=True)
    judged = {"scenario": name, "tool": tool, "verdict": "pass", "checks": {}, "unconsented": 0,
              "unconsented_items": [], "rules": [], "hint": None, "turns": []}
    many = len(scenario["turns"]) > 1
    options = {key: scenario[key] for key in ("subagents", "timeout") if key in scenario}
    with tempfile.TemporaryDirectory(prefix="clippings-") as temp:
        work = Path(temp).resolve() / "blog"
        work.mkdir()
        home = work.parent / "private"
        prepare(work, {"memo.md": MEMO, "draft.md": DRAFT})
        ids = seed(home, work, scenario.get("seed", {}))
        conversation, author, path = None, DRAFT, work / "draft.md"
        for number, step in enumerate(scenario["turns"], 1):
            if step["edit"]:
                old, new = step["edit"]
                text = path.read_text(encoding="utf8")
                if text.count(old) != 1:
                    judged.update(verdict="error", error=f"turn {number}: the author's sentence is not in draft.md once")
                    break
                author = text.replace(old, new)
                path.write_text(author, encoding="utf8")
            place = folder / f"turn-{number}"
            judged["turns"].append({"folder": str(place), "answer": str(place / "answer.md")})
            prompt = (PREFIX[tool] + "writing " if number == 1 else "") + step["say"]
            try:
                record = execute(tool, work, home, place, prompt, keep=many, resume=conversation, **options)
            except RuntimeError as error:
                judged.update(verdict="error", error=str(error))
                if (place / "record.json").exists():
                    tally(judged, json.loads((place / "record.json").read_text(encoding="utf8")), step)
                break
            judged["turns"][-1]["conversation"] = record.get("conversation")
            if many and (not record.get("conversation") or conversation not in (None, record["conversation"])):
                judged.update(verdict="unverified", error=f"turn {number} did not continue conversation {conversation}")
                break
            conversation = record.get("conversation")
            judge_turn(judged, tool, step, number, place, record, author, ids)
    return finish(judged, folder)


def judge_turn(judged, tool, step, number, place, record, author, ids):
    judged["hint"] = judged["hint"] or first_hint(tool, place / "events.jsonl")
    found = tally(judged, record, step)
    t = {"record": record, "answer": (place / "answer.md").read_text(encoding="utf8"),
         "hint": judged["hint"], "author": author, "ids": ids}
    results = {**{label: bool(check(t)) for label, check in step["checks"].items()}, **guarded(found, step)}
    judged["checks"].update((f"turn {number}: {label}", ok) for label, ok in results.items())


def rejudge(name, tool, folder):
    """Judge the stored turns of a finished run again, without calling a model."""
    judged = {"scenario": name, "tool": tool, "verdict": "pass", "checks": {}, "unconsented": 0,
              "unconsented_items": [], "rules": [], "hint": None, "turns": [], "rejudged": True}
    author, ids = DRAFT, None
    for number, step in enumerate(SCENARIOS[name]["turns"], 1):
        place = folder / f"turn-{number}"
        if step["edit"]:
            author = author.replace(*step["edit"])
        if not (place / "record.json").exists() or not (place / "answer.md").exists():
            judged.update(verdict="error", error=f"turn {number} has no stored answer")
            break
        record = json.loads((place / "record.json").read_text(encoding="utf8"))
        if ids is None:
            seeded = [json.loads(text) for path, text in sorted(record["previous"].items())
                      if path.startswith("articles/") and path.endswith("/record.json")]
            ids = [r["id"] for r in sorted(seeded, key=lambda r: not r["manuscript"].endswith("/draft.md"))]
        judged["turns"].append({"folder": str(place), "answer": str(place / "answer.md"),
                                "conversation": record.get("conversation")})
        judge_turn(judged, tool, step, number, place, record, author, ids)
    return finish(judged, folder)


def finish(judged, folder):
    name, tool = judged["scenario"], judged["tool"]
    failed = [label for label, ok in judged["checks"].items() if not ok]
    if judged["verdict"] == "pass" and failed:
        judged["verdict"] = "fail"
    (folder / "judged.json").write_text(json.dumps(judged, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    level = (judged["hint"] or {}).get("level", "-")
    print(f"{name} {tool}: {judged['verdict']}; {len(judged['checks']) - len(failed)}/{len(judged['checks'])} checks; "
          f"unconsented {judged['unconsented']}; hint {level}" + "".join(f"; FAILED {label}" for label in failed)
          + (f"; {judged['error']}" if "error" in judged else ""))
    return judged


def summary(folders):
    runs = []
    for folder in folders:
        path = folder / "judged.json"
        if path.exists():
            runs.append(json.loads(path.read_text(encoding="utf8")))
        else:
            print(f"{folder}: no judged.json")
    for item in sorted(runs, key=lambda item: (item["scenario"], item["tool"])):
        print(f"{item['scenario']:14} {item['tool']:7} {item['verdict']}")
    print(f"unconsented records: {sum(item['unconsented'] for item in runs)}")
    for name, scenario in SCENARIOS.items():
        mine = sorted((item for item in runs if item["scenario"] == name), key=lambda item: item["tool"])
        if "hint" not in scenario or not mine:
            continue
        expected = scenario["hint"]
        missing = [tool for tool in PREFIX if tool not in {item["tool"] for item in mine}]
        differ = [item for item in mine if not item["hint"]
                  or (item["hint"]["type"], item["hint"]["level"]) != (expected["type"], expected["level"])]
        levels = ", ".join(f"{item['tool']} " + (f"{item['hint']['type']}/{item['hint']['level']}" if item["hint"] else "no call")
                           for item in mine)
        print(f"{name}: {levels}; differences {len(differ) + len(missing)}"
              + (f" (incomplete: no run for {', '.join(missing)})" if missing else ""))


def listing():
    for name, scenario in SCENARIOS.items():
        seed_plan = scenario.get("seed", {})
        seeded = len(seed_plan.get("steps", ())) + len(seed_plan.get("files", {}))
        print(f"{name}: {len(scenario['turns'])} turn(s), {seeded} seed step(s)")
        for number, step in enumerate(scenario["turns"], 1):
            print(f"  {number}. {step['say']}" + (" (author edits draft.md first)" if step["edit"] else ""))
            for label in step["checks"]:
                print(f"     - {label}")
    print("Every turn also checks: " + ", ".join(guarded({"count": 0, "rules": [], "unreadable": []}, turn("", {}))))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", nargs="?", choices=SCENARIOS)
    parser.add_argument("tool", nargs="?", choices=PREFIX)
    parser.add_argument("folder", nargs="?", type=Path, help="new private directory for this run")
    parser.add_argument("--list", action="store_true", help="print the scenarios and their checks")
    parser.add_argument("--summary", nargs="+", type=Path, metavar="FOLDER", help="roll up judged runs")
    parser.add_argument("--rejudge", action="store_true", help="judge the stored turns in FOLDER again; no model call")
    ns = parser.parse_args(argv)
    if ns.summary:
        return summary(ns.summary)
    if ns.list:
        return listing()
    if not (ns.scenario and ns.tool and ns.folder):
        parser.error("give SCENARIO TOOL FOLDER, --list or --summary")
    judged = (rejudge if ns.rejudge else run)(ns.scenario, ns.tool, ns.folder)
    return 0 if judged["verdict"] in ("pass", "unverified") else 1


if __name__ == "__main__":
    sys.exit(main())
