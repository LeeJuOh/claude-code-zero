#!/usr/bin/env node
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import process from "node:process";

const CLASS = {
	commit: "commit",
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
	const root = { tag: "#root", attrs: {}, children: [], parent: null, order: -1 };
	const comment = /<!--[\s\S]*?(?:-->|$)|<![^>]*>/y;
	const closeTag = /<\/([a-zA-Z][^\s>/]*)[^>]*>/y;
	const openTag = /<([a-zA-Z][^\s>/]*)((?:[^>"']|"[^"]*"|'[^']*')*)>/y;
	const attribute = /([^\s"'<>/=]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g;
	let node = root;
	let order = 0;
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
			if (open !== root) node = open.parent;
		} else if ((found = match(openTag))) {
			at = openTag.lastIndex;
			const tag = found[1].toLowerCase();
			const attrs = {};
			for (const [, name, double, single, bare] of found[2].matchAll(attribute)) {
				attrs[name.toLowerCase()] = double ?? single ?? bare ?? "";
			}
			const element = { tag, attrs, children: [], parent: node, order: order++ };
			node.children.push(element);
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
	return root;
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

const root = parse(body);
const problems = [];
const notes = [];
const fail = (kind, message) => problems.push(`${bodyFile}: [${kind}] ${message}`);

const cards = withClass(root, CLASS.card);
const list = withClass(root, CLASS.list)[0];
const label = (card) => (card.attrs.id ? `decision #${card.attrs.id}` : `decision ${cards.indexOf(card) + 1}`);

const commit = withClass(root, CLASS.commit)[0];
const head = commit?.attrs["data-head"] ?? "";
const firstDecision = Math.min(...[list, ...cards].filter(Boolean).map((element) => element.order));
const atTop = (element, name) => {
	if (element.order > firstDecision) fail("top", `class "${name}" comes after the decisions, move it to the top`);
};
if (!commit) fail("top", `no head commit, add an element with class "${CLASS.commit}" and data-head`);
else if (!COMMIT_HASH.test(head)) fail("top", `class "${CLASS.commit}" needs data-head with the head commit hash`);
else atTop(commit, CLASS.commit);
for (const name of [CLASS.before, CLASS.after]) {
	const element = filled(root, name);
	if (!element) fail("top", `no text in class "${name}"`);
	else atTop(element, name);
}

if (cards.length && !list) {
	fail("list", `no decision list, add an element with class "${CLASS.list}" above the cards`);
} else if (list) {
	const listed = new Map();
	for (const item of elementsIn(list, (element) => element.tag === "li")) {
		const link = elementsIn(item, (element) => element.tag === "a" && (element.attrs.href ?? "").startsWith("#"))[0];
		if (!link) fail("list", `a list entry has no link to its card: "${textOf(item).trim()}"`);
		else if (listed.has(link.attrs.href.slice(1))) fail("list", `the list has ${link.attrs.href} twice`);
		else listed.set(link.attrs.href.slice(1), item);
	}
	const ids = new Set();
	for (const card of cards) {
		const id = card.attrs.id;
		if (!id) fail("list", `${label(card)} has no id`);
		else if (ids.has(id)) fail("list", `two cards have the id "${id}"`);
		else if (!listed.has(id)) fail("list", `${label(card)} is not in the decision list`);
		else if (listed.get(id).attrs["data-grade"] !== card.attrs["data-grade"]) {
			fail("list", `the list gives #${id} the grade "${listed.get(id).attrs["data-grade"]}" and its card "${card.attrs["data-grade"]}"`);
		}
		ids.add(id);
	}
	for (const id of listed.keys()) {
		if (!ids.has(id)) fail("list", `the list links to #${id}, and no card has that id`);
	}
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

for (const element of elementsIn(root, () => true)) {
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

const git = (...args) => execFileSync("git", args, { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"], maxBuffer: 1 << 28 });
const succeeds = (...args) => {
	try {
		git(...args);
		return true;
	} catch {
		return false;
	}
};
const count = (lines) => `${lines.length} code line${lines.length === 1 ? "" : "s"}`;
const hashes = { head, base: commit?.attrs["data-base"] ?? "" };
for (const side of ["head", "base"]) {
	const lines = shown[side];
	const hash = hashes[side];
	if (!lines.length) continue;
	if (!COMMIT_HASH.test(hash)) {
		if (side === "base") notes.push(`${count(lines)} not compared, removed lines need data-base on class "${CLASS.commit}"`);
		continue;
	}
	if (!succeeds("rev-parse", "--git-dir")) {
		notes.push(`${count(lines)} not compared, this folder is not a git repository`);
		continue;
	}
	if (!succeeds("cat-file", "-e", `${hash}^{commit}`)) {
		notes.push(`${count(lines)} not compared, commit ${hash} is not in this repository`);
		continue;
	}
	const files = new Map();
	for (const { file, number, text } of lines) {
		if (!files.has(file)) {
			try {
				files.set(file, git("show", `${hash}:${file}`).split(/\r?\n/));
			} catch {
				files.set(file, null);
				fail("code", `${file} is not in commit ${hash}`);
			}
		}
		const content = files.get(file);
		if (!content) continue;
		const actual = content[number - 1];
		if (actual === undefined) fail("code", `${file} has no line ${number} in commit ${hash}`);
		else if (actual.trimEnd() !== text) fail("code", `${file}:${number} in commit ${hash} is ${JSON.stringify(actual)}, the page shows ${JSON.stringify(text)}`);
	}
}

for (const note of notes) console.log(`${bodyFile}: note, ${note}`);
for (const problem of problems) console.log(problem);
if (problems.length) {
	console.log(`${problems.length} problem(s) in ${bodyFile}, no page written`);
	process.exit(1);
}

const heading = elementsIn(root, (element) => element.tag === "h1")[0];
const title = (heading ? textOf(heading).trim() : "PR explanation").replace(/[&<>]/g, (char) => `&#${char.charCodeAt(0)};`);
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
${body.trim()}
</body>
</html>
`,
);
console.log(`wrote ${pageFile}`);
