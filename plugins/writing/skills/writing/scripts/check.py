"""Flag literal changes for review. A quiet result cannot certify meaning."""
import argparse
import json
import os
import re
import sys


LITERALS = re.compile(
    r"```.*?```|`[^`\n]+`"
    r"|[A-Za-z_][A-Za-z0-9]*_[A-Za-z0-9_]+"
    r"|[+-]?\d+(?:[.,]\d+)*(?:[ \t]?(?:%|°[CF]|[A-Za-zµμ]+(?:/[A-Za-z]+)?|밀리초|초|분|시간|일|개|건|회|배))?",
    re.DOTALL,
)
QUALIFIERS = re.compile(
    r"만(?=\s|$|[.,]|은|을|이|도)|않|없|해야|야 한다|수\s*있"
    r"|\b(?:only|unless|not|never|may|might|can|must|should)\b", re.I,
)


def changes(before, after):
    flags = {}
    for name, pattern in (("literals", LITERALS), ("qualifiers", QUALIFIERS)):
        original = pattern.findall(before)
        revised = pattern.findall(after)
        if original != revised:
            flags[name] = {"before": original, "after": revised}
    return flags


def fail(code, message):
    print(json.dumps({"error": code, "message": message}, ensure_ascii=False), file=sys.stderr)
    sys.exit(1)


def spans(text, passage):
    passage = passage.replace("\r\n", "\n")
    found = {}
    for newline in ("\r\n", "\n") if "\r\n" in text else ("\n",):
        spelled = passage.replace("\n", newline)
        start = text.find(spelled) if spelled else -1
        while start >= 0:
            if newline == "\r\n" or spelled[:1] != "\n" or text[start - 1:start] != "\r":
                found.setdefault((start, start + len(spelled)), newline)
            start = text.find(spelled, start + 1)
    return found


def place(text, before, after, rerun=True):
    if before == after:
        return "same", None
    done = spans(text, after)
    found = spans(text, before)
    outside = [(s, e) for s, e in found if not any(a <= s and e <= b for a, b in done)]
    if len(outside) == len(found) == 1:
        start, end = outside[0]
        revision = after.replace("\r\n", "\n").replace("\n", found[start, end])
        if rerun and place(text[:start] + revision + text[end:], before, after, False)[0] == "saved":
            return "changed", None
        return "saved", (start, end, revision)
    return "already" if done and not outside else "changed", None


def save(path, pairs, flags, approved):
    target = os.path.realpath(os.path.expanduser(path))
    try:
        with open(target, "rb") as f:
            data = f.read()
        text = data.decode("utf-8")
    except FileNotFoundError:
        fail("manuscript_missing", f"{path} does not exist")
    except UnicodeDecodeError:
        fail("manuscript_unreadable", f"{path} is not UTF-8 text; it was left as is")
    except OSError as error:
        fail("manuscript_unreadable", f"cannot read {path}: {error.strerror}")
    placed = [place(text, original, revision) for original, revision in pairs]
    spots = [spot for _, spot in placed if spot]
    results, edits = [], []
    for number, ((result, spot), flag) in enumerate(zip(placed, flags), start=1):
        if spot and sum(start < spot[1] and spot[0] < end for start, end, _ in spots) > 1:
            result = "changed"
        elif spot and flag and number not in approved:
            result = "flagged"
        elif spot:
            edits.append(spot)
        results.append(result)
    for start, end, revision in sorted(edits, reverse=True):
        text = text[:start] + revision + text[end:]
    if edits:
        with open(target, "r+b") as f:
            if f.read() != data:
                fail("manuscript_changed", f"{path} changed while saving; run the same command again")
            f.seek(0)
            f.write(text.encode("utf-8"))
            f.truncate()
            f.flush()
            os.fsync(f.fileno())
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", metavar="PATH", help="Apply each pair to this manuscript and report its result")
    parser.add_argument("--approve", metavar="N", type=int, action="append", default=[],
                        help="Save flagged pair N (1-based); repeat for more pairs")
    parser.add_argument("texts", nargs="+", metavar="TEXT", help="Alternating original and revised passages")
    args = parser.parse_args()
    if len(args.texts) % 2:
        parser.error("Each original needs a revision.")
    pairs = list(zip(args.texts[::2], args.texts[1::2]))
    flags = [changes(before, after) for before, after in pairs]
    if args.save:
        try:
            results = save(args.save, pairs, flags, args.approve)
        except OSError as error:
            fail("storage", str(error))
        flags = [{**flag, "result": result} for flag, result in zip(flags, results)]
    for flag in flags:
        print(json.dumps(flag, ensure_ascii=False))
