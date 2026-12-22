"""Send the recommended request verbatim in a fresh conversation."""
import argparse
import json
from pathlib import Path
import re
import tempfile

from compare import DATA, PREFIX, execute, prepare


def recommend(tool, folder):
    with tempfile.TemporaryDirectory(prefix="clippings-") as temp:
        work = Path(temp).resolve() / "blog"
        work.mkdir()
        home = work.parent / "private"
        prepare(work, {"memo.md": DATA["materials"]["memo"]})
        start = PREFIX[tool] + "writing-help " + (
            "memo.md의 정렬 문제 원인과 해결 방법을 파일 수정 도구를 만드는 개발자에게 "
            "설명하는 글을 직접 쓸 거야. 글감과 방향은 정했고 아직 구성이 없어. 다음에 뭘 하지?"
        )
        advice = folder / f"{tool}-advice"
        result = execute(tool, work, home, advice, start)
        assert result["inputs"] == result["files"] and not result["records"]
        answer = (advice / "answer.md").read_text(encoding="utf8")
        commands = re.findall("^" + re.escape(PREFIX[tool]) + r"writing .+$", answer, re.MULTILINE)
        assert len(commands) == 1, answer
        result = execute(tool, work, home, folder / f"{tool}-outline", commands[0])
        assert result["inputs"] == result["files"]
        records = list(result["records"].values())
        assert len(records) == 1
        state = json.loads(records[0])
        assert state["outline"] and not state["pending"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tool", choices=PREFIX)
    parser.add_argument("folder", type=Path)
    ns = parser.parse_args()
    recommend(ns.tool, ns.folder)
