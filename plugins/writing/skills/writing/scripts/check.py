"""Flag literal changes for review. A quiet result cannot certify meaning."""
import argparse
import json
import os
import re
import sys
import tempfile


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
    found, start = [], text.find(passage)
    while start >= 0:
        found.append((start, start + len(passage)))
        start = text.find(passage, start + 1)
    return found


def place(text, before, after, held):
    if before == after:
        return text, "same"
    newline = "\r\n" if "\r\n" in text else "\n"
    before, after = (s.replace("\r\n", "\n").replace("\n", newline) for s in (before, after))
    done = spans(text, after)
    left = [(s, e) for s, e in spans(text, before) if not any(a <= s and e <= b for a, b in done)]
    if len(left) != 1:
        return text, "already" if done and not left else "changed"
    if held:
        return text, "flagged"
    start, end = left[0]
    return text[:start] + after + text[end:], "saved"


def write_atomic(path, data, mode):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".tmp-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise


def save(path, pairs, flags, approved):
    target = os.path.realpath(os.path.expanduser(path))
    try:
        with open(target, "rb") as f:
            before, data = os.fstat(f.fileno()), f.read()
        text = data.decode("utf-8")
    except FileNotFoundError:
        fail("manuscript_missing", f"{path} does not exist")
    except UnicodeDecodeError:
        fail("manuscript_unreadable", f"{path} is not UTF-8 text; it was left as is")
    except OSError as error:
        fail("manuscript_unreadable", f"cannot read {path}: {error.strerror}")
    results = []
    for number, ((original, revision), flag) in enumerate(zip(pairs, flags), start=1):
        text, result = place(text, original, revision, bool(flag) and number not in approved)
        results.append(result)
    if "saved" in results:
        current = os.stat(target)
        if (current.st_ino, current.st_mtime_ns, current.st_size) != (before.st_ino, before.st_mtime_ns, before.st_size):
            fail("manuscript_changed", f"{path} changed while saving; run the same command again")
        write_atomic(target, text.encode("utf-8"), before.st_mode & 0o7777)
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
