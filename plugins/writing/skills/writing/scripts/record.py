#!/usr/bin/env python3
"""Per-article writing records shared by Claude Code, Codex, and Antigravity.

Each article lives at $WRITING_HOME/articles/<id>/record.json. WRITING_HOME
defaults to ~/.local/share/claude-code-zero/writing. Every write takes the
revision the caller last read, so a stale session cannot overwrite newer work.
Only `adopt` touches the manuscript: it appends the pending draft once.
"""
import argparse
import datetime
import fcntl
import json
import os
import re
import secrets
import sys
import tempfile

FORMAT = 1
TEXT_FIELDS = ("title", "goal", "source", "manuscript", "outline", "pending", "next")
PATH_FIELDS = ("source", "manuscript")
SUMMARY_FIELDS = ("id", "title", "goal", "manuscript", "source", "revision")
ID_PATTERN = re.compile(r"[0-9]{8}-[0-9a-f]{6}")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")


class RecordError(Exception):
    def __init__(self, code, message, **extra):
        super().__init__(message)
        self.payload = {"error": code, "message": message, **extra}


def home():
    configured = os.environ.get("WRITING_HOME") or "~/.local/share/claude-code-zero/writing"
    expanded = os.path.expanduser(configured)
    if not os.path.isabs(expanded):
        raise RecordError("invalid_value", "WRITING_HOME must be an absolute path")
    return expanded


def articles_dir():
    return os.path.join(home(), "articles")


def article_dir(article_id):
    if not ID_PATTERN.fullmatch(article_id):
        raise RecordError("invalid_id", f"not an article id: {article_id!r}")
    return os.path.join(articles_dir(), article_id)


def absolute(path):
    return os.path.abspath(os.path.expanduser(path))


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def parse_record(data, article_id):
    def corrupt(why):
        return RecordError("corrupt_record", f"{article_id}: {why}; the file was left as is")

    try:
        record = json.loads(data.decode("utf-8"))
    except ValueError:
        raise corrupt("record.json is not valid UTF-8 JSON") from None
    if not isinstance(record, dict):
        raise corrupt("record.json is not an object")
    fmt = record.get("format")
    if type(fmt) is int and fmt > FORMAT:
        raise RecordError(
            "unsupported_format",
            f"{article_id}: record format {fmt} is newer than this script reads ({FORMAT}); "
            "update the plugin. The file was left as is",
        )
    if type(fmt) is not int or fmt != FORMAT:
        raise corrupt(f"unknown format {fmt!r}")
    revision = record.get("revision")
    if record.get("id") != article_id or type(revision) is not int or revision < 1:
        raise corrupt("id or revision is wrong")
    notes = record.get("notes")
    if not isinstance(notes, list) or not all(isinstance(n, str) for n in notes):
        raise corrupt("notes is not a list of strings")
    if not all(isinstance(record.get(f), str) for f in TEXT_FIELDS):
        raise corrupt("a text field is missing or not a string")
    return record


def load(article_id):
    path = os.path.join(article_dir(article_id), "record.json")
    try:
        with open(path, "rb") as f:
            return parse_record(f.read(), article_id)
    except FileNotFoundError:
        raise RecordError("not_found", f"no article {article_id}") from None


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


def save(record):
    record["updated"] = now()
    data = (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    write_atomic(os.path.join(article_dir(record["id"]), "record.json"), data, 0o600)


def ensure_private_dir(path):
    if os.path.isdir(path):
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        os.mkdir(path, 0o700)
    except FileExistsError:
        pass


def check_revision(record, revision):
    if record["revision"] != revision:
        raise RecordError(
            "stale_revision",
            f"{record['id']} is at revision {record['revision']}, not {revision}; "
            "show it again before writing",
            revision=record["revision"],
        )


def apply_fields(record, args):
    changed = False
    for field in TEXT_FIELDS:
        value = getattr(args, field)
        if value is None:
            continue
        changed = True
        if not value.strip():
            if field == "title":
                raise RecordError("invalid_value", "title cannot be empty")
            record[field] = ""
        elif field in PATH_FIELDS:
            record[field] = absolute(value)
        else:
            record[field] = value
    if args.notes is not None:
        changed = True
        if args.notes.strip():
            record["notes"].append(args.notes)
        else:
            record["notes"] = []
    return changed


def ends_in_open_fence(text):
    opener = None
    for line in text.splitlines():
        match = FENCE.match(line)
        if not match:
            continue
        mark, rest = match.groups()
        if opener is None:
            if not (mark[0] == "`" and "`" in rest):
                opener = mark
        elif mark[0] == opener[0] and len(mark) >= len(opener) and not rest.strip():
            opener = None
    return opener is not None


def addition(text, pending):
    newline = "\r\n" if "\r\n" in text else "\n"
    section = pending.replace("\r\n", "\n").strip("\n").replace("\n", newline)
    if not text or text.endswith(newline * 2):
        separator = ""
    elif text.endswith(newline):
        separator = newline
    else:
        separator = newline * 2
    return (separator + section + newline).encode("utf-8")


def read_manuscript(path):
    try:
        with open(path, "rb") as f:
            return f.read().decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError("manuscript_unreadable", f"{path} is not UTF-8 text; it was left as is") from None
    except OSError as error:
        raise RecordError("manuscript_unreadable", f"cannot read {path}: {error.strerror}") from None


def cmd_list(args):
    summaries = []
    root = articles_dir()
    names = sorted(os.listdir(root)) if os.path.isdir(root) else []
    for name in names:
        if not ID_PATTERN.fullmatch(name) or not os.path.isfile(os.path.join(root, name, "record.json")):
            continue
        try:
            record = load(name)
        except RecordError as error:
            print(json.dumps({"skipped": name, **error.payload}, ensure_ascii=False), file=sys.stderr)
            continue
        summaries.append({field: record[field] for field in SUMMARY_FIELDS})
    return summaries


def cmd_show(args):
    return load(args.id)


def cmd_new(args):
    record = {"format": FORMAT, "id": "", "revision": 1, "created": now(), "updated": ""}
    record.update({field: "" for field in TEXT_FIELDS})
    record["notes"] = []
    apply_fields(record, args)
    if record["manuscript"] and not os.path.lexists(record["manuscript"]):
        record["first_save"] = True
    ensure_private_dir(home())
    ensure_private_dir(articles_dir())
    while True:
        article_id = datetime.date.today().strftime("%Y%m%d") + "-" + secrets.token_hex(3)
        try:
            os.mkdir(article_dir(article_id), 0o700)
            break
        except FileExistsError:
            continue
    record["id"] = article_id
    save(record)
    return {"id": article_id, "revision": 1}


def cmd_update(args):
    record = load(args.id)
    check_revision(record, args.revision)
    if args.manuscript is not None:
        record.pop("first_save", None)
    if not apply_fields(record, args):
        raise RecordError("invalid_value", "give at least one field to update")
    record["revision"] += 1
    save(record)
    return {"id": record["id"], "revision": record["revision"]}


def append_once(path, pending, create):
    target = os.path.realpath(path)
    if os.path.exists(target):
        before = os.stat(target)
        text = read_manuscript(target)
    elif create:
        if not os.path.isdir(os.path.dirname(target)):
            raise RecordError("manuscript_missing", f"the folder for {path} does not exist")
        before, text = None, ""
        mask = os.umask(0)
        os.umask(mask)
        mode = 0o666 & ~mask
    else:
        raise RecordError(
            "manuscript_missing",
            f"{path} does not exist. Confirm a first save with --manuscript PATH or relink a moved file.",
        )
    lines = "\n" + text.replace("\r\n", "\n") + "\n"
    if "\n" + pending.replace("\r\n", "\n").strip("\n") + "\n" in lines:
        return False
    if ends_in_open_fence(text):
        raise RecordError("open_fence", f"{path} ends inside an open code fence; it was left as is")
    if ends_in_open_fence(pending):
        raise RecordError("open_fence", "the pending draft has an unclosed code fence")
    if before:
        with open(target, "r+b") as f:
            current = os.fstat(f.fileno())
            if current.st_ino != before.st_ino or current.st_mtime_ns != before.st_mtime_ns or current.st_size != before.st_size:
                raise RecordError("manuscript_changed", f"{path} changed while adopting; run adopt again")
            f.seek(0, os.SEEK_END)
            f.write(addition(text, pending))
            f.flush()
            os.fsync(f.fileno())
    elif os.path.exists(target):
        raise RecordError("manuscript_changed", f"{path} appeared while adopting; run adopt again")
    else:
        write_atomic(target, addition(text, pending), mode)
    return True


def cmd_adopt(args):
    record = load(args.id)
    check_revision(record, args.revision)
    pending = record["pending"]
    if not pending.strip():
        raise RecordError("no_pending", f"{record['id']} has no pending draft to adopt")
    linked = record["manuscript"]
    given = absolute(args.manuscript) if args.manuscript else ""
    if linked and given and os.path.realpath(linked) != os.path.realpath(given):
        raise RecordError(
            "manuscript_mismatch",
            f"{record['id']} is linked to {linked}; relink it with update --manuscript first",
        )
    path = linked or given
    if not path:
        raise RecordError("manuscript_missing", "no manuscript is linked; pass --manuscript PATH for the first save")
    create = bool(given) and (not linked or record.get("first_save") is True)
    appended = append_once(path, pending, create)
    record.pop("first_save", None)
    record["pending"] = ""
    record["next"] = ""
    record["manuscript"] = path
    record["revision"] += 1
    save(record)
    return {"id": record["id"], "revision": record["revision"], "manuscript": path, "appended": appended}


def parser():
    root = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = root.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="summarize every article").set_defaults(run=cmd_list)
    show = commands.add_parser("show", help="print one full record")
    show.add_argument("id")
    show.set_defaults(run=cmd_show)

    def fields(command, title_required):
        command.add_argument("--title", required=title_required)
        for name in ("goal", "source", "manuscript", "notes", "next", "outline", "pending"):
            command.add_argument("--" + name)
        stream = command.add_mutually_exclusive_group()
        for field in ("pending", "outline"):
            stream.add_argument(f"--{field}-stdin", action="store_const", const=field, dest="stream",
                                help=f"read {field} from stdin")

    new = commands.add_parser("new", help="start a record for a new article")
    fields(new, True)
    new.set_defaults(run=cmd_new)
    update = commands.add_parser("update", help="change the given fields; notes accumulate")
    update.add_argument("id")
    update.add_argument("revision", type=int)
    fields(update, False)
    update.set_defaults(run=cmd_update)
    adopt = commands.add_parser("adopt", help="append the pending draft to the manuscript")
    adopt.add_argument("id")
    adopt.add_argument("revision", type=int)
    adopt.add_argument("--manuscript", help="path for the first save; created if missing")
    adopt.set_defaults(run=cmd_adopt)
    return root


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if getattr(args, "stream", None):
            if getattr(args, args.stream) is not None:
                raise RecordError("invalid_value", f"give {args.stream} only once")
            text = sys.stdin.read()
            if not text.strip():
                raise RecordError("invalid_value", f"expected {args.stream} on stdin")
            setattr(args, args.stream, text)
        if args.command in ("update", "adopt"):
            try:
                directory = os.open(article_dir(args.id), os.O_RDONLY)
            except FileNotFoundError:
                raise RecordError("not_found", f"no article {args.id}") from None
            try:
                fcntl.flock(directory, fcntl.LOCK_EX)
                result = args.run(args)
            finally:
                os.close(directory)
        else:
            result = args.run(args)
    except OSError as error:
        print(json.dumps({"error": "storage", "message": str(error)}), file=sys.stderr)
        return 1
    except RecordError as error:
        print(json.dumps(error.payload, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
