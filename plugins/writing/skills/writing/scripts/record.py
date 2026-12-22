#!/usr/bin/env python3
"""Private writing records shared by Claude Code, Codex, and Antigravity.

Each article lives at $WRITING_HOME/articles/<id>/record.json. WRITING_HOME
defaults to ~/.local/share/claude-code-zero/writing. Every article write takes
the revision the caller last read, so a stale session cannot overwrite newer
work. Only `adopt` touches the manuscript: it appends the pending draft once.

style.json and practice.json in WRITING_HOME keep the author's style and
practice history. Each file holds its own consent, and an automatic save needs
it to be on. practice.json keeps a hash of the manuscript path, never the path.
"""
import argparse
import contextlib
import datetime
import fcntl
import hashlib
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

TYPES = ("missing-comparison", "unsupported-claim", "missing-reason", "undefined-term",
         "missing-step", "vague-reference", "buried-point", "wordy")
LEVELS = ("specific", "direction", "open")
RESULTS = ("fixed", "unsupported", "stuck")
SWITCH = ("on", "off")
LINE_LIMIT = 300
SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


def member(choices):
    return (lambda value: value in choices), "one of " + ", ".join(choices)


def matching(pattern, description):
    return (lambda value: isinstance(value, str) and pattern.fullmatch(value) is not None), description


LINE = (
    lambda value: isinstance(value, str) and bool(value.strip()) and value.splitlines() == [value]
    and len(value) <= LINE_LIMIT,
    f"one non-empty line of at most {LINE_LIMIT} characters",
)
KIND = matching(SLUG, "lowercase letters or digits joined by single hyphens")
HEADER = {
    "consent": (lambda value: value is None or value in SWITCH, "null, on or off"),
    "updated": (lambda value: isinstance(value, str), "a string"),
}
STORES = {
    "style": {
        "rules": {
            "text": LINE, "scope": LINE,
            "kind": matching(re.compile(f"({SLUG.pattern})?"), "empty or " + KIND[1]),
        },
        "observations": {"article": matching(ID_PATTERN, "an article id"), "kind": KIND, "note": LINE},
    },
    "practice": {
        "entries": {
            "type": member(TYPES),
            "manuscript": matching(re.compile(r"[0-9a-f]{12}|chat"), "12 hex digits or chat"),
            "paragraph": (lambda value: type(value) is int and value >= 1, "an integer of 1 or more"),
            "hint": member(LEVELS),
            "result": member(RESULTS),
        },
    },
}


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


def unreadable(label, why):
    return RecordError("corrupt_record", f"{label}: {why}; the file was left as is")


def parse_versioned(data, label, name):
    try:
        record = json.loads(data.decode("utf-8"))
    except ValueError:
        raise unreadable(label, f"{name} is not valid UTF-8 JSON") from None
    if not isinstance(record, dict):
        raise unreadable(label, f"{name} is not an object")
    fmt = record.get("format")
    if type(fmt) is int and fmt > FORMAT:
        raise RecordError(
            "unsupported_format",
            f"{label}: record format {fmt} is newer than this script reads ({FORMAT}); "
            "update the plugin. The file was left as is",
        )
    if type(fmt) is not int or fmt != FORMAT:
        raise unreadable(label, f"unknown format {fmt!r}")
    return record


def parse_record(data, article_id):
    record = parse_versioned(data, article_id, "record.json")
    revision = record.get("revision")
    if record.get("id") != article_id or type(revision) is not int or revision < 1:
        raise unreadable(article_id, "id or revision is wrong")
    notes = record.get("notes")
    if not isinstance(notes, list) or not all(isinstance(n, str) for n in notes):
        raise unreadable(article_id, "notes is not a list of strings")
    if not all(isinstance(record.get(f), str) for f in TEXT_FIELDS):
        raise unreadable(article_id, "a text field is missing or not a string")
    return record


def broken_field(item, fields):
    for field, (check, description) in fields.items():
        if not check(item[field]):
            return f"{field} must be {description}"
    return None


def parse_store(kind, data, path):
    store = parse_versioned(data, path, "the file")
    lists = STORES[kind]
    keys = ("format", *HEADER, *lists)
    if set(store) != set(keys):
        raise unreadable(path, "the keys must be exactly " + ", ".join(keys))
    why = broken_field(store, HEADER)
    if why:
        raise unreadable(path, why)
    for name, fields in lists.items():
        if not isinstance(store[name], list):
            raise unreadable(path, f"{name} must be a list")
        for index, item in enumerate(store[name]):
            if not isinstance(item, dict) or set(item) != set(fields):
                raise unreadable(path, f"{name}[{index}] must have exactly the keys " + ", ".join(fields))
            why = broken_field(item, fields)
            if why:
                raise unreadable(path, f"{name}[{index}].{why}")
    return store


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


def write_record(path, record):
    record["updated"] = now()
    data = (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    write_atomic(path, data, 0o600)


def save(record):
    write_record(os.path.join(article_dir(record["id"]), "record.json"), record)


def ensure_private_dir(path):
    if os.path.isdir(path):
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        os.mkdir(path, 0o700)
    except FileExistsError:
        pass


def store_path(kind):
    return os.path.join(home(), kind + ".json")


def empty_store(kind):
    return {"format": FORMAT, "consent": None, **{name: [] for name in STORES[kind]}, "updated": ""}


def read_store(kind):
    path = store_path(kind)
    try:
        with open(path, "rb") as f:
            data = f.read()
    except FileNotFoundError:
        return None
    except OSError as error:
        raise RecordError("storage", f"cannot read {path}: {error.strerror}; the file was left as is") from None
    return parse_store(kind, data, path)


def inspect_store(kind):
    try:
        store = read_store(kind)
    except RecordError as error:
        return empty_store(kind), {"records": "unreadable", "consent": None, "message": error.payload["message"]}
    if store is None:
        return empty_store(kind), {"records": "none", "consent": None}
    return store, {"records": "ok", "consent": store["consent"]}


def no_consent(kind):
    return RecordError(
        "no_consent",
        f"{kind} records save only with the author's consent; run `consent {kind} on` after they agree, "
        "or pass --once to save this one item",
    )


@contextlib.contextmanager
def changing(kind, consent_needed):
    """Yield the store under an exclusive lock on WRITING_HOME, then save it.

    Nothing is written when the file is unreadable, when consent is needed and is
    not on, or when the caller raises.
    """
    root = home()
    if consent_needed and not os.path.isdir(root):
        raise no_consent(kind)
    ensure_private_dir(root)
    folder = os.open(root, os.O_RDONLY)
    try:
        fcntl.flock(folder, fcntl.LOCK_EX)
        store = read_store(kind) or empty_store(kind)
        if consent_needed and store["consent"] != "on":
            raise no_consent(kind)
        yield store
        write_record(store_path(kind), store)
    finally:
        os.close(folder)


def validated(fields, **item):
    why = broken_field(item, fields)
    if why:
        raise RecordError("invalid_value", "--" + why)
    return {field: item[field] for field in fields}


def put(items, item, key):
    items[:] = [other for other in items if any(other[field] != item[field] for field in key)] + [item]


def manuscript_key(path):
    if path is None:
        return "chat"
    if not path.strip():
        raise RecordError("invalid_value", "--manuscript cannot be empty")
    return hashlib.sha256(os.fsencode(os.path.realpath(absolute(path)))).hexdigest()[:12]


def first_hint(problem, entries):
    """The most open level under which two distinct paragraphs of this type were fixed."""
    fixed = [(e["manuscript"], e["paragraph"], LEVELS.index(e["hint"]))
             for e in entries if e["type"] == problem and e["result"] == "fixed"]
    for rank in range(len(LEVELS) - 1, 0, -1):
        if len({(manuscript, paragraph) for manuscript, paragraph, hint in fixed if hint >= rank}) >= 2:
            return LEVELS[rank]
    return LEVELS[0]


def repeated(store, article=None):
    """Kinds observed in two distinct articles that no rule covers yet."""
    articles = {}
    for observation in store["observations"]:
        articles.setdefault(observation["kind"], set()).add(observation["article"])
    ruled = {rule["kind"] for rule in store["rules"]}
    return sorted(kind for kind, seen in articles.items()
                  if len(seen) >= 2 and kind not in ruled and (article is None or article in seen))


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


def cmd_consent(args):
    with changing(args.kind, consent_needed=False) as store:
        store["consent"] = args.value
    return {"kind": args.kind, "consent": args.value}


def cmd_style_show(args):
    store, status = inspect_store("style")
    return {**status, "rules": store["rules"], "observations": store["observations"],
            "repeated": repeated(store, args.article)}


def cmd_style_observe(args):
    load(args.article)
    observation = validated(STORES["style"]["observations"], article=args.article, kind=args.kind, note=args.note)
    with changing("style", consent_needed=not args.once) as store:
        put(store["observations"], observation, ("article", "kind"))
    return {"saved": True, "repeated": repeated(store, args.article)}


def cmd_style_rule(args):
    rule = validated(STORES["style"]["rules"], text=args.text, scope=args.scope, kind=args.kind)
    with changing("style", consent_needed=False) as store:
        put(store["rules"], rule, ("text", "scope"))
    return {"saved": True, "rules": len(store["rules"])}


def cmd_practice_level(args):
    store, status = inspect_store("practice")
    return {"type": args.type, "level": first_hint(args.type, store["entries"]), **status}


def cmd_practice_add(args):
    entry = validated(STORES["practice"]["entries"], type=args.type, manuscript=manuscript_key(args.manuscript),
                      paragraph=args.paragraph, hint=args.hint, result=args.result)
    with changing("practice", consent_needed=not args.once) as store:
        put(store["entries"], entry, ("type", "manuscript", "paragraph"))
    return {"saved": True, "level": first_hint(args.type, store["entries"])}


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

    consent = commands.add_parser("consent", help="record whether style or practice records save automatically")
    consent.add_argument("kind", choices=tuple(STORES))
    consent.add_argument("value", choices=SWITCH)
    consent.set_defaults(run=cmd_consent)
    once_help = "save this one item without consent; the consent stays as it is"

    style = commands.add_parser("style", help="style observations and confirmed rules")
    style_commands = style.add_subparsers(dest="action", required=True)
    style_show = style_commands.add_parser("show", help="print style records and kinds seen in two articles")
    style_show.add_argument("--article", help="list only repeated kinds this article was observed with")
    style_show.set_defaults(run=cmd_style_show)
    observe = style_commands.add_parser("observe", help="save one style observation for an article")
    observe.add_argument("--article", required=True)
    observe.add_argument("--kind", required=True)
    observe.add_argument("--note", required=True)
    observe.add_argument("--once", action="store_true", help=once_help)
    observe.set_defaults(run=cmd_style_observe)
    rule = style_commands.add_parser("rule", help="save a rule the author confirmed")
    rule.add_argument("--text", required=True)
    rule.add_argument("--scope", required=True)
    rule.add_argument("--kind", default="", help="the observed kind this rule settles")
    rule.set_defaults(run=cmd_style_rule)

    practice = commands.add_parser("practice", help="practice results and the first hint level")
    practice_commands = practice.add_subparsers(dest="action", required=True)
    level = practice_commands.add_parser("level", help="print the first hint level for a problem type")
    level.add_argument("--type", required=True, choices=TYPES)
    level.set_defaults(run=cmd_practice_level)
    add = practice_commands.add_parser("add", help="save one practice result")
    add.add_argument("--type", required=True, choices=TYPES)
    add.add_argument("--paragraph", required=True, type=int)
    add.add_argument("--hint", required=True, choices=LEVELS)
    add.add_argument("--result", required=True, choices=RESULTS)
    add.add_argument("--manuscript", help="manuscript path; only a hash of it is kept, chat when omitted")
    add.add_argument("--once", action="store_true", help=once_help)
    add.set_defaults(run=cmd_practice_add)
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
