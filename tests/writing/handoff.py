"""Exercise one proposal across fresh conversations in the three real CLIs."""
import argparse
import json
from pathlib import Path
import tempfile

from compare import DATA, PREFIX, execute, prepare


def current(record):
    files = [v for k, v in record["records"].items() if k.endswith("/record.json")]
    assert len(files) == 1, "Expected one shared article"
    return json.loads(files[0])


def handoff(folder):
    with tempfile.TemporaryDirectory(prefix="clippings-") as temp:
        work = Path(temp).resolve() / "blog"
        work.mkdir()
        home = work.parent / "private"
        draft = "# 정렬 문제\n\n오래된 클립이 새 클립보다 위에 보였다.\n"
        prepare(work, {"memo.md": DATA["materials"]["memo"], "draft.md": draft})

        def turn(tool, stage, request, skill="writing"):
            prompt = PREFIX[tool] + skill + " " + request
            run = execute(tool, work, home, folder / f"{tool}-{stage}", prompt)
            if stage != "adopt":
                assert run["files"] == run["inputs"], stage
            else:
                assert set(run["files"]) == set(run["inputs"])
                assert run["files"]["memo.md"] == run["inputs"]["memo.md"]
            if stage in ("advice", "pause"):
                assert run["previous"] == run["records"], stage
            return current(run)

        first = turn("claude", "proposal",
                     "memo.md를 보고 draft.md의 해결 방법 절만 같이 쓰자. 두 문장으로 제안해 줘.")
        assert first["pending"].strip()
        revised = turn("agy", "revise",
                       "draft.md에서 같이 쓰던 해결 방법 절의 제안을 한 문장으로 줄여 줘.")
        assert first["id"] == revised["id"] and first["revision"] < revised["revision"]
        assert revised["pending"].strip() and first["pending"] != revised["pending"]
        turn("codex", "advice", "draft.md 글은 이제 뭘 하면 좋을까?", "writing-help")
        turn("claude", "pause", "draft.md 작업은 여기서 멈추자.")
        draft += "\n내가 오늘 직접 덧붙인 문장이다.\n"
        path = work / "draft.md"
        path.write_text(draft, encoding="utf8")
        accepted = turn("codex", "adopt", "draft.md 맨 끝에 지난번에 한 문장으로 줄인 제안 그대로 넣어 줘.")
        assert accepted["id"] == revised["id"] and not accepted["pending"]
        saved = path.read_text(encoding="utf8")
        assert saved.startswith(draft)
        assert saved[len(draft):].strip() == revised["pending"].strip()
        turn("claude", "repeat", "draft.md에 그 한 문장 제안 그대로 넣어 줘.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    handoff(parser.parse_args().folder)
