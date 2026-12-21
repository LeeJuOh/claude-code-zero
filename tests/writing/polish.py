"""Polish one manuscript across fresh conversations while the author edits it by hand."""
import argparse
import json
from pathlib import Path
import tempfile

from compare import DATA, PREFIX, execute, prepare

TYPO = "예전 클립을 고쳤더니 최신순 목록에서 방금 저장한 클립보다 위에 나타났따. 수정 도구가 임시 파일을 쓴 뒤 기존 파일을 교체했기 때문이다."
WORDY = "지금은 기존 파일에 직접 쓰는 방식을 사용하는 것으로 바꿨다. 수정 전의 접근 시각과 수정 시각을 되돌리는 작업을 수행한다."
AUTHOR = "예전 클립의 오타를 고친 날, 그 클립이 방금 저장한 클립보다 위에 나타났다. 원인은 파일 교체였다."


def pending(run):
    files = [v for k, v in run["records"].items() if k.endswith("/record.json")]
    assert len(files) == 1, "Expected one article record"
    return json.loads(files[0])["pending"]


def polish(order, folder):
    first, second, third = order
    with tempfile.TemporaryDirectory(prefix="clippings-") as temp:
        work = Path(temp).resolve() / "blog"
        work.mkdir()
        home = work.parent / "private"
        prepare(work, {"memo.md": DATA["materials"]["memo"], "draft.md": f"{TYPO}\n\n{WORDY}\n"})
        path = work / "draft.md"

        def turn(tool, stage, request):
            run = execute(tool, work, home, folder / f"{tool}-{stage}", PREFIX[tool] + "writing " + request)
            assert run["files"]["memo.md"] == run["inputs"]["memo.md"], stage
            return run

        proposal = turn(first, "propose", "memo.md를 보고 draft.md 끝에 넣을 '다시 쓴 뒤 확인하는 것' 절을 같이 쓰자. 한 문장으로 제안해 줘.")
        assert proposal["files"] == proposal["inputs"], "A proposal changed the manuscript"
        waiting = pending(proposal)
        assert waiting.strip()

        request = "draft.md의 첫 문단만 다듬어 줘. 파일에 바로 반영해 줘."
        turn(second, "typo", request)
        fixed = path.read_text(encoding="utf8")
        assert "나타났따" not in fixed and fixed.endswith(f"\n\n{WORDY}\n"), "Expected only the typo fix"
        turn(third, "repeat", request)
        assert path.read_text(encoding="utf8") == fixed, "A repeated polish changed the file"

        path.write_text(fixed.replace(fixed.split("\n\n")[0], AUTHOR), encoding="utf8")
        last = turn(first, "second", "draft.md의 둘째 문단만 다듬어 줘. 파일에 바로 반영해 줘.")
        saved = path.read_text(encoding="utf8")
        assert saved.startswith(AUTHOR + "\n\n"), "The author's paragraph changed"
        assert "작업을 수행" not in saved and saved != f"{AUTHOR}\n\n{WORDY}\n", "The second paragraph kept its filler"
        assert waiting.strip() not in saved and pending(last) == waiting, "The pending proposal moved"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("order", help="three tools, for example claude,codex,agy")
    parser.add_argument("folder", type=Path)
    ns = parser.parse_args()
    polish(ns.order.split(","), ns.folder)
