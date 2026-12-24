#!/usr/bin/env node
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import process from "node:process";

const CLASS = {
	commit: "commit",
	notice: "notice",
	unread: "unread",
	fileStatus: "file-status",
	excluded: "excluded",
	before: "before",
	after: "after",
	list: "decision-list",
	card: "decision",
	grade: "grade",
	gradeReason: "grade-reason",
	source: "source",
	ref: "ref",
	reason: "reason",
	reasonSource: "reason-source",
	noReason: "no-reason",
	question: "question",
	code: "code",
	file: "file",
	line: "line",
	removed: "del",
};
const COPIED_TAGS = new Set(["code", "pre", "q"]);
const INLINE_TAGS = new Set(["a", "abbr", "b", "br", "em", "i", "kbd", "mark", "s", "small", "span", "strong", "sub", "sup", "u", "var"]);
const PROSE_MARKS = [
	[/[–—]/, "long dash"],
	[/[‘’“”]/, "curly quote"],
	[/: \S/, "mid-sentence colon"],
];
const GRADES = ["high", "medium", "low"];
const SOURCES = ["author", "code"];
const COMMIT_HASH = /^[0-9a-f]{7,40}$/i;
const VOID_TAGS = new Set(["area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"]);
const RAW_TEXT_TAGS = new Set(["script", "style"]);
const ENTITIES = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " ", ndash: "–", mdash: "—", lsquo: "‘", rsquo: "’", ldquo: "“", rdquo: "”" };

if (process.argv[2] === "--classes") {
	console.log(Object.values(CLASS).join("\n"));
	process.exit(0);
}
const [bodyFile, pageFile] = process.argv.slice(2);
if (!bodyFile || !pageFile) {
	console.error("Usage: node build-page.mjs <body.html> <page.html>");
	process.exit(2);
}
if (!fs.existsSync(bodyFile)) {
	console.error(`No such file: ${bodyFile}`);
	process.exit(2);
}
const body = fs.readFileSync(bodyFile, "utf8");
const css = fs.readFileSync(new URL("../assets/page.css", import.meta.url), "utf8");

function parse(html) {
	const root = { tag: "#root", attrs: {}, children: [], parent: null };
	const comment = /<!--[\s\S]*?(?:-->|$)|<![^>]*>/y;
	const closeTag = /<\/([a-zA-Z][^\s>/]*)[^>]*>/y;
	const openTag = /<([a-zA-Z][^\s>/]*)((?:[^>"']|"[^"]*"|'[^']*')*)>/y;
	const attribute = /([^\s"'<>/=]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g;
	let node = root;
	const elements = [];
	let at = 0;
	const match = (pattern) => {
		pattern.lastIndex = at;
		return pattern.exec(html);
	};
	while (at < html.length) {
		const next = html.indexOf("<", at);
		if (next === -1) {
			node.children.push(html.slice(at));
			break;
		}
		if (next > at) node.children.push(html.slice(at, next));
		at = next;
		let found;
		if ((found = match(comment))) {
			at = comment.lastIndex;
		} else if ((found = match(closeTag))) {
			at = closeTag.lastIndex;
			const tag = found[1].toLowerCase();
			let open = node;
			while (open !== root && open.tag !== tag) open = open.parent;
			if (open !== root) {
				open.end = at;
				node = open.parent;
			}
		} else if ((found = match(openTag))) {
			at = openTag.lastIndex;
			const tag = found[1].toLowerCase();
			const attrs = {};
			const element = { tag, attrs, children: [], parent: node, start: found.index };
			for (const [, name, double, single, bare] of found[2].matchAll(attribute)) {
				const key = name.toLowerCase();
				if (Object.hasOwn(attrs, key)) element.duplicate = key;
				else attrs[key] = double ?? single ?? bare ?? "";
			}
			elements.push(element);
			if (tag !== "template") node.children.push(element);
			if (RAW_TEXT_TAGS.has(tag)) {
				const end = html.toLowerCase().indexOf(`</${tag}`, at);
				at = end === -1 ? html.length : end;
			} else if (!VOID_TAGS.has(tag)) {
				node = element;
			}
		} else {
			node.children.push("<");
			at += 1;
		}
	}
	return { root, elements };
}

const elementsIn = (node, test, found = []) => {
	for (const child of node.children) {
		if (typeof child === "string") continue;
		if (test(child)) found.push(child);
		elementsIn(child, test, found);
	}
	return found;
};
const hasClass = (name) => (element) => (element.attrs.class ?? "").split(/\s+/).includes(name);
const withClass = (node, name) => elementsIn(node, hasClass(name));
const rawText = (node) => node.children.map((child) => (typeof child === "string" ? child : rawText(child))).join("");
const decode = (text) =>
	text.replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (entity, name) => {
		if (name[0] !== "#") return ENTITIES[name.toLowerCase()] ?? entity;
		const code = name[1].toLowerCase() === "x" ? parseInt(name.slice(2), 16) : parseInt(name.slice(1), 10);
		return String.fromCodePoint(code);
	});
const textOf = (node) => decode(rawText(node));
const filled = (node, name) => withClass(node, name).find((element) => textOf(element).trim());
const pointsAtRecord = (element) =>
	elementsIn(element, (child) => child.tag === "a" && (child.attrs.href ?? "").trim()).length > 0 || Boolean(filled(element, CLASS.ref));
const sibling = (element, step) => {
	const siblings = element.parent.children;
	for (let at = siblings.indexOf(element) + step; at >= 0 && at < siblings.length; at += step) {
		if (typeof siblings[at] !== "string") return siblings[at];
		if (siblings[at].trim()) return null;
	}
	return null;
};

const { root, elements } = parse(body);
const problems = [];
const notes = [];
const fail = (kind, message) => problems.push(`${bodyFile}: [${kind}] ${message}`);

const templates = elements.filter(hasClass(CLASS.fileStatus));
const template = templates[0];
if (templates.length > 1) fail("files", `combine all file records in one <template class="${CLASS.fileStatus}">`);
if (template && (template.tag !== "template" || !template.end)) {
	fail("files", `use <template class="${CLASS.fileStatus}"> with a closing </template>`);
}

const cards = withClass(root, CLASS.card);
const list = withClass(root, CLASS.list)[0];
const label = (card) => (card.attrs.id ? `decision #${card.attrs.id}` : `decision ${cards.indexOf(card) + 1}`);

const commit = withClass(root, CLASS.commit)[0];
const head = commit?.attrs["data-head"] ?? "";
const validHead = COMMIT_HASH.test(head);
const firstDecision = Math.min(...[list, ...cards].filter(Boolean).map((element) => element.start));
const atTop = (element, name) => {
	if (element.start > firstDecision) fail("top", `class "${name}" comes after the decisions, move it to the top`);
};
if (!commit) fail("top", `no head commit, add an element with class "${CLASS.commit}" and data-head`);
else if (!validHead) fail("top", `class "${CLASS.commit}" needs data-head with the head commit hash`);
else atTop(commit, CLASS.commit);
for (const name of [CLASS.before, CLASS.after]) {
	const element = filled(root, name);
	if (!element) fail("top", `no text in class "${name}"`);
	else atTop(element, name);
}

const cardIds = new Set();
if (cards.length && !list) {
	fail("list", `no decision list, add an element with class "${CLASS.list}" above the cards`);
} else if (list) {
	const listed = new Map();
	for (const item of elementsIn(list, (element) => element.tag === "li")) {
		const link = elementsIn(item, (element) => element.tag === "a" && (element.attrs.href ?? "").startsWith("#"))[0];
		const id = link && decode(link.attrs.href.slice(1));
		if (!link) fail("list", `a list entry has no link to its card: "${textOf(item).trim()}"`);
		else if (listed.has(id)) fail("list", `the list has ${link.attrs.href} twice`);
		else listed.set(id, item);
	}
	for (const card of cards) {
		const id = decode(card.attrs.id ?? "");
		if (!id) fail("list", `${label(card)} has no id`);
		else if (cardIds.has(id)) fail("list", `two cards have the id "${id}"`);
		else if (!listed.has(id)) fail("list", `${label(card)} is not in the decision list`);
		else if (listed.get(id).attrs["data-grade"] !== card.attrs["data-grade"]) {
			fail("list", `the list gives #${id} the grade "${listed.get(id).attrs["data-grade"]}" and its card "${card.attrs["data-grade"]}"`);
		}
		cardIds.add(id);
	}
	for (const id of listed.keys()) {
		if (!cardIds.has(id)) fail("list", `the list links to #${id}, and no card has that id`);
	}
}

const statuses = new Map();
function recordFile(code, unread) {
	const file = textOf(code);
	if (!file || !code.end || code.children.some((child) => typeof child !== "string")) {
		fail("files", `put one plain path inside each <code>...</code>, got ${JSON.stringify(file)}`);
		return;
	}
	const name = JSON.stringify(file);
	const links = code.attrs["data-cards"];
	const states = [];
	if (unread) states.push("unread");
	if (hasClass(CLASS.excluded)(code)) states.push("excluded");
	if (links !== undefined) states.push("covered");
	if (code.duplicate) fail("files", `${name} repeats attribute "${code.duplicate}"`);
	if (hasClass(CLASS.unread)(code)) fail("files", `put ${name} in the unread notice, with class "unread" on the notice only`);
	if (!states.length) fail("files", `${name} needs data-cards or class "${CLASS.excluded}"`);
	if (states.length > 1) fail("files", `${name} has conflicting statuses (${states.join(", ")})`);
	if (statuses.has(file)) {
		fail("files", `${name} is recorded twice (${statuses.get(file)} and ${states.join(", ")}), give it one status`);
	} else {
		statuses.set(file, states[0]);
	}
	if (links === undefined) return;
	const ids = decode(links).split(/\s+/).filter(Boolean);
	if (!ids.length) fail("files", `${name} needs at least one decision ID in data-cards`);
	for (const id of ids) {
		if (!cardIds.has(id)) fail("files", `${name} links to #${id}, and no decision card has that id`);
	}
}
for (const child of template?.children ?? []) {
	if (typeof child === "string" && !child.trim()) continue;
	if (child.tag !== "code") fail("files", `put only <code> file records inside class "${CLASS.fileStatus}"`);
	else recordFile(child, false);
}
for (const notice of withClass(root, CLASS.unread)) {
	if (notice.tag !== "p" || !hasClass(CLASS.notice)(notice)) {
		fail("files", `list unread paths in <p class="${CLASS.notice} ${CLASS.unread}"> at the top`);
		continue;
	}
	atTop(notice, CLASS.unread);
	const paths = elementsIn(notice, (element) => element.tag === "code");
	if (!paths.length) fail("files", "an unread notice needs a <code> path for each unread file");
	for (const code of paths) recordFile(code, true);
}

for (const card of cards) {
	if (!GRADES.includes(card.attrs["data-grade"])) fail("grade", `${label(card)} needs data-grade "high", "medium", or "low"`);
	if (!filled(card, CLASS.grade)) fail("grade", `${label(card)} has no grade label, class "${CLASS.grade}"`);
	if (!filled(card, CLASS.gradeReason)) fail("grade", `${label(card)} has no grade reason, class "${CLASS.gradeReason}"`);

	const source = withClass(card, CLASS.source)[0];
	if (!source || !SOURCES.includes(source.attrs["data-source"])) {
		fail("source", `${label(card)} needs a class "${CLASS.source}" line with data-source "author" or "code"`);
	} else if (source.attrs["data-source"] === "author" && !pointsAtRecord(source)) {
		fail("source", `${label(card)} has data-source "author" and points at no record, add a link, or class "${CLASS.ref}" with the commit or the file and line`);
	}
	for (const quote of withClass(card, CLASS.reason).filter((element) => textOf(element).trim())) {
		const next = sibling(quote, 1);
		if (!next || !hasClass(CLASS.reasonSource)(next) || hasClass(CLASS.source)(next) || !pointsAtRecord(next)) {
			fail("source", `${label(card)} quotes ${JSON.stringify(textOf(quote).trim().slice(0, 40))} with no source of its own, put class "${CLASS.reasonSource}" with a link, or class "${CLASS.ref}" with the commit or the file and line, right after that quote and before any translation`);
		}
	}
	for (const quoteSource of withClass(card, CLASS.reasonSource)) {
		const previous = sibling(quoteSource, -1);
		if (!previous || !hasClass(CLASS.reason)(previous)) {
			fail("source", `${label(card)} has a class "${CLASS.reasonSource}" line that does not come right after a quoted reason, give each quote one source line`);
		}
	}

	const reason = filled(card, CLASS.reason);
	const noReason = withClass(card, CLASS.noReason)[0];
	const question = withClass(card, CLASS.question)[0];
	if (reason && noReason) fail("reason", `${label(card)} has both a reason and class "${CLASS.noReason}"`);
	else if (!reason && !noReason) fail("reason", `${label(card)} has neither a reason, class "${CLASS.reason}", nor class "${CLASS.noReason}"`);
	else if (noReason && !filled(card, CLASS.question)) fail("reason", `${label(card)} has no reason on record and no question, class "${CLASS.question}"`);
	else if (reason && question) fail("reason", `${label(card)} has a reason, so remove its question`);
}

for (const element of elements) {
	if (("data-cards" in element.attrs || hasClass(CLASS.excluded)(element)) && (element.tag !== "code" || element.parent !== template)) {
		fail("files", `put data-cards and class "${CLASS.excluded}" only on <code> records in class "${CLASS.fileStatus}"`);
	}
	if (element.tag === "style") fail("style", "<style> element, this script adds the styles");
	if ("style" in element.attrs) fail("style", `style attribute on <${element.tag}>`);
}

if (/<meta(?=[\s/>]|$)/i.test(body)) fail("meta", "<meta in the body, remove it, or write &lt;meta to show it as text");

const isCopied = (element) => COPIED_TAGS.has(element.tag) || hasClass(CLASS.reason)(element) || hasClass(CLASS.code)(element);
const ownWords = (node) =>
	node.children
		.map((child) => {
			if (typeof child === "string") return child.replace(/\s+/g, " ");
			if (isCopied(child)) return " ";
			return INLINE_TAGS.has(child.tag) ? ownWords(child) : `\n${ownWords(child)}\n`;
		})
		.join("");
for (const block of decode(ownWords(root)).split("\n")) {
	for (const [mark, name] of PROSE_MARKS) {
		const at = block.search(mark);
		if (at === -1) continue;
		const near = block.slice(Math.max(0, at - 30), at + 30).trim();
		fail("prose", `${name} near ${JSON.stringify(near)}, rewrite the sentence, or put code in <code> and an exact quote in <q>`);
	}
}

const shown = { head: [], base: [] };
for (const block of withClass(root, CLASS.code)) {
	const file = withClass(block, CLASS.file).map((element) => textOf(element).trim())[0];
	if (!file) {
		fail("code", `a code block has no file name, class "${CLASS.file}"`);
		continue;
	}
	for (const line of withClass(block, CLASS.line)) {
		const number = Number(line.attrs["data-line"]);
		const text = textOf(line).trimEnd();
		if (!Number.isInteger(number) || number < 1) fail("code", `a line of ${file} has no data-line number: ${JSON.stringify(text)}`);
		else shown[hasClass(CLASS.removed)(line) ? "base" : "head"].push({ file, number, text });
	}
}

const git = (...args) => {
	try {
		return execFileSync("git", args, { stdio: ["ignore", "pipe", "ignore"], maxBuffer: 1 << 28 });
	} catch {
		return null;
	}
};
const count = (lines) => `${lines.length} code line${lines.length === 1 ? "" : "s"}`;
const hashes = { head, base: commit?.attrs["data-base"] ?? "" };
const inRepo = git("rev-parse", "--git-dir") !== null;
const commits = {};
if (validHead && !inRepo) fail("files", "cannot list changed files, run this script in the Git repository for the change");
for (const side of ["head", "base"]) {
	const lines = shown[side];
	const hash = hashes[side];
	if (!COMMIT_HASH.test(hash)) {
		if (side === "base" && validHead) fail("files", `class "${CLASS.commit}" needs data-base with the base commit hash`);
		if (side === "base" && lines.length) notes.push(`${count(lines)} not compared, removed lines need data-base on class "${CLASS.commit}"`);
		continue;
	}
	if (!inRepo) {
		if (lines.length) notes.push(`${count(lines)} not compared, this folder is not a git repository`);
		continue;
	}
	const id = git("rev-parse", "--verify", `${hash}^{commit}`)?.toString().trim();
	if (!id?.startsWith(hash.toLowerCase())) {
		if (validHead) fail("files", `cannot resolve data-${side} ${hash} to a commit, check the hash and fetch the commit`);
		if (lines.length) notes.push(`${count(lines)} not compared, commit ${hash} is not in this repository`);
		continue;
	}
	commits[side] = id;
	const files = new Map();
	for (const { file, number, text } of lines) {
		if (!files.has(file)) {
			const content = git("show", `${id}:${file}`);
			files.set(file, content?.toString().split(/\r?\n/));
			if (content === null) fail("code", `${file} is not in commit ${hash}`);
		}
		const content = files.get(file);
		if (!content) continue;
		const actual = content[number - 1];
		if (actual === undefined) fail("code", `${file} has no line ${number} in commit ${hash}`);
		else if (actual.trimEnd() !== text) fail("code", `${file}:${number} in commit ${hash} is ${JSON.stringify(actual)}, the page shows ${JSON.stringify(text)}`);
	}
}

function checkFiles(base, head) {
	const diff = git("diff", "--name-only", "-z", "--find-renames", "--no-relative", "--no-ext-diff", "--ignore-submodules=none", base, head, "--");
	if (diff === null) return fail("files", `git diff failed for ${base} and ${head}, check both commits and fetch missing objects`);
	let paths;
	try {
		paths = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(diff);
	} catch {
		return fail("files", "cannot compare all changed files because a Git path is not valid UTF-8");
	}
	const changed = new Set(paths.split("\0").filter(Boolean));
	for (const file of changed) {
		if (!statuses.has(file)) fail("files", `missing status for ${JSON.stringify(file)}, mark it covered, excluded or unread`);
	}
	for (const file of statuses.keys()) {
		if (!changed.has(file)) fail("files", `${JSON.stringify(file)} is not in the Git diff, remove its file status`);
	}
	if (changed.size && [...changed].every((file) => statuses.get(file) === "unread")) {
		fail("files", "all changed files are unread, retry reading the files before building the page");
	}
}
if (commits.base && commits.head) checkFiles(commits.base, commits.head);

for (const note of notes) console.log(`${bodyFile}: note, ${note}`);
for (const problem of problems) console.log(problem);
if (problems.length) {
	console.log(`${problems.length} problem(s) in ${bodyFile}, no page written`);
	process.exit(1);
}

const escapeText = (text) => text.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
const heading = elementsIn(root, (element) => element.tag === "h1")[0];
const title = (heading ? textOf(heading).trim() : "PR explanation").replace(/[&<>]/g, (char) => `&#${char.charCodeAt(0)};`);

function renderFileStatus() {
	if (!template) return body;
	const page = body.slice(0, template.start) + body.slice(template.end);
	const items = [];
	for (const [file, status] of statuses) {
		if (status === "excluded") items.push(`<li><code>${escapeText(file)}</code></li>`);
	}
	if (!items.length) return page;

	const label = decode(template.attrs["data-excluded-label"] ?? "").trim() || "Files read and excluded";
	const list = `<details class="notice">
  <summary>${escapeText(label)} (${items.length})</summary>
  <ul>${items.join("")}</ul>
</details>`;
	const warning = withClass(root, CLASS.unread).at(-1);
	const position = warning?.end ?? heading?.start ?? commit.end ?? 0;
	const offset = position > template.start ? position - (template.end - template.start) : position;
	return page.slice(0, offset) + "\n" + list + "\n" + page.slice(offset);
}
const pageBody = renderFileStatus();
fs.mkdirSync(path.dirname(path.resolve(pageFile)), { recursive: true });
fs.writeFileSync(
	pageFile,
	`<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
<style>
${css.trim()}
</style>
</head>
<body>
${pageBody.trim()}
</body>
</html>
`,
);
console.log(`wrote ${pageFile}`);
