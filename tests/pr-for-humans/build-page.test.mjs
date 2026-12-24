import { after, test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const skill = fileURLToPath(new URL("../../plugins/pr-for-humans/skills/explain-pr/", import.meta.url));
const script = path.join(skill, "scripts/build-page.mjs");
const skeleton = fs.readFileSync(path.join(skill, "assets/skeleton.html"), "utf8");
const css = fs.readFileSync(path.join(skill, "assets/page.css"), "utf8");

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "build-page-"));
let count = 0;
after(() => fs.rmSync(dir, { recursive: true, force: true }));

const repo = fs.mkdtempSync(path.join(dir, "repo-"));
const git = (...args) =>
	execFileSync("git", args, {
		cwd: repo,
		encoding: "utf8",
		env: {
			...process.env,
			GIT_CONFIG_GLOBAL: os.devNull,
			GIT_CONFIG_NOSYSTEM: "1",
			GIT_AUTHOR_NAME: "t",
			GIT_AUTHOR_EMAIL: "t@example.com",
			GIT_COMMITTER_NAME: "t",
			GIT_COMMITTER_EMAIL: "t@example.com",
		},
	}).trim();
const commitFiles = (files) => {
	for (const [file, content] of Object.entries(files)) {
		const target = path.join(repo, file);
		fs.mkdirSync(path.dirname(target), { recursive: true });
		if (content === null) fs.unlinkSync(target);
		else fs.writeFileSync(target, content);
	}
	git("add", "-A");
	git("commit", "-q", "-m", "change");
	return git("rev-parse", "HEAD");
};
const commitFile = (content) => commitFiles({ "src/query.ts": content });
git("init", "-q");
commitFiles({
	"web/page.html": '\n\n<style>.a { color: red; }</style>\n<div style="color: red">\n',
	"web/meta.html": '\n\n<meta http-equiv="refresh" content="0;url=/next">\n',
	"src/price.ts": "\n\n// fix(price): use banker’s rounding — lines 3–5\n",
});
const repoBase = commitFile("export function load(filter) {\n\treturn db.find(filter);\n}\n");
const repoHead = commitFile(
	"export function load(filter) {\n\tconst n = db.count(filter);\n\tif (n > MAX && filter) throw new TooMany(n);\n\treturn db.find(filter);\n}\n",
);

const build = (body, cwd = repo) => {
	const id = count++;
	const input = path.join(dir, `body-${id}.html`);
	const output = path.join(dir, `out-${id}`, "page.html");
	fs.writeFileSync(input, body);
	const run = spawnSync(process.execPath, [script, input, output], { cwd, encoding: "utf8" });
	const problems = run.stdout.split("\n").filter((line) => /: \[[a-z]+\] /.test(line));
	return { ...run, output, problems };
};
const passes = (body, cwd) => {
	const run = build(body, cwd);
	assert.equal(run.status, 0, run.stdout + run.stderr);
	assert.ok(fs.existsSync(run.output), "the page was not written");
	return run;
};
const failsOnce = (body, kind, cwd) => {
	const run = build(body, cwd);
	assert.equal(run.status, 1, run.stdout + run.stderr);
	assert.equal(run.problems.length, 1, run.stdout);
	assert.ok(run.problems[0].includes(`[${kind}]`), run.stdout);
	assert.ok(!fs.existsSync(run.output), "a failed check must not write the page");
	return run;
};

const commitNotice = (head = repoHead, base = repoHead) =>
	`<p class="notice commit" data-head="${head}" data-base="${base}">Head commit</p>`;
const FROM_COMMIT = '<p class="reason-source">From <span class="ref">commit 3fa9c1e</span></p>';
const FIRST = '<blockquote class="reason">One request must not hold the worker.</blockquote>';
const REASON = FIRST + FROM_COMMIT;
const card = ({
	id = "order-cap",
	grade = "medium",
	label = '<span class="grade">Medium</span>',
	gradeReason = '<p class="grade-reason">Other callers get a new error.</p>',
	source = '<p class="source" data-source="author">Found in <span class="ref">commit 3fa9c1e</span></p>',
	reason = REASON,
	code = "",
} = {}) => `
<details class="decision" id="${id}" data-grade="${grade}" open>
<summary>${label} <h3>Stops an export at 10,000 orders</h3></summary>
${gradeReason}
${source}
<p class="behavior">Before, every match came back. Now the request fails above the cap.</p>
${reason}
${code}
</details>`;
const entry = ({ id = "order-cap", grade = "medium" } = {}) =>
	`<li data-grade="${grade}"><span class="grade">Medium</span> <a href="#${id}">Stops an export at 10,000 orders</a></li>`;
const page = ({
	commit = commitNotice(),
	before = '<dd class="before">Staff copy orders by hand.</dd>',
	after: now = '<dd class="after">An endpoint writes a CSV file.</dd>',
	entries = [entry()],
	cards = [card()],
	tail = "",
} = {}) => `
<header>
${commit}
<h1>Add order export API</h1>
<dl class="before-after"><dt>Before</dt>${before}<dt>Now</dt>${now}</dl>
</header>
<nav class="decision-list"><ol>${entries.join("")}</ol></nav>
<section class="area"><h2>Read the orders</h2>${cards.join("")}</section>
${tail}`;
const codeBlock = (file, ...lines) =>
	`<figure class="code"><figcaption class="file">${file}</figcaption><div class="lines">${lines.join("")}</div></figure>`;
const line = (number, text, side = "") =>
	`<code class="line${side ? ` ${side}` : ""}" data-line="${number}">${text}</code>`;


test("a page with every required part exits 0 and writes the body with the fixed styles", () => {
	const body = page();
	const run = passes(body);
	const written = fs.readFileSync(run.output, "utf8");
	assert.ok(written.includes(css.trim()), "page.css is not in the page");
	assert.ok(written.includes(body.trim()), "the body is not in the page");
	assert.match(written, /^<!doctype html>/i);
	assert.match(written, /<title>Add order export API<\/title>/);
});

test("the page carries a content security policy that allows no script, above the body", () => {
	const written = fs.readFileSync(passes(page({ tail: "<script>document.title = 1</script>" })).output, "utf8");
	const policy = written.match(/<meta http-equiv="Content-Security-Policy" content="([^"]*)">/);
	assert.ok(policy, "no content security policy");
	assert.match(policy[1], /default-src 'none'/);
	assert.doesNotMatch(policy[1], /script-src|unsafe-eval|https?:/);
	assert.ok(policy.index < written.indexOf("<body>"));
});

test("markup in the heading reaches the title only as text", () => {
	const body = page().replace("Add order export API", "Fix &lt;/title&gt;&lt;script&gt; in <code>a &amp; b</code>");
	const written = fs.readFileSync(passes(body).output, "utf8");
	assert.match(written, /<title>Fix &#60;\/title&#62;&#60;script&#62; in a &#38; b<\/title>/);
});

test("a second run overwrites the page it wrote before", () => {
	const input = path.join(dir, "rerun.html");
	const output = path.join(dir, "rerun-page.html");
	for (const title of ["First title", "Second title"]) {
		fs.writeFileSync(input, page().replace("Add order export API", title));
		assert.equal(spawnSync(process.execPath, [script, input, output], { cwd: repo }).status, 0);
	}
	const written = fs.readFileSync(output, "utf8");
	assert.ok(written.includes("Second title") && !written.includes("First title"));
});

test("no arguments prints usage on stderr and exits 2", () => {
	const run = spawnSync(process.execPath, [script], { encoding: "utf8" });
	assert.equal(run.status, 2);
	assert.match(run.stderr, /Usage/);
});

test("a body file that does not exist prints the path on stderr and exits 2", () => {
	const run = spawnSync(process.execPath, [script, path.join(dir, "absent.html"), path.join(dir, "absent-page.html")], {
		encoding: "utf8",
	});
	assert.equal(run.status, 2);
	assert.match(run.stderr, /absent\.html/);
});


test("place 1: a head commit, 'before', and 'now' above the decisions pass", () => {
	passes(page());
});

test("place 1: a page without the head commit fails", () => {
	failsOnce(page({ commit: "" }), "top");
});

test("place 1: a commit notice without a commit hash fails", () => {
	failsOnce(page({ commit: '<p class="notice commit">Head commit</p>' }), "top");
});

test("place 1: a page without the 'before' line fails", () => {
	failsOnce(page({ before: "" }), "top");
});

test("place 1: an empty 'now' line fails", () => {
	failsOnce(page({ after: '<dd class="after"> </dd>' }), "top");
});

test("place 1: a head commit below the decision cards fails", () => {
	failsOnce(page({ commit: "", tail: commitNotice() }), "top");
});


test("place 2: two list entries with two matching cards pass", () => {
	passes(
		page({
			entries: [entry({ id: "history", grade: "high" }), entry()],
			cards: [card(), card({ id: "history", grade: "high" })],
		}),
	);
});

test("place 2: a list entry without a card fails", () => {
	failsOnce(page({ entries: [entry(), entry({ id: "history" })] }), "list");
});

test("place 2: a card missing from the list fails", () => {
	failsOnce(page({ cards: [card(), card({ id: "history" })] }), "list");
});

test("place 2: cards without any decision list fail", () => {
	failsOnce(page().replace(/<nav[\s\S]*?<\/nav>/, ""), "list");
});

test("place 2: a list entry whose grade differs from its card fails", () => {
	failsOnce(page({ entries: [entry({ grade: "high" })] }), "list");
});

test("place 2: a page with no decisions and no list passes", () => {
	passes(page({ cards: [] }).replace(/<nav[\s\S]*?<\/nav>/, ""));
});


test("place 3: cards graded high, medium, and low with a label and a reason pass", () => {
	const grades = ["high", "medium", "low"];
	passes(
		page({
			entries: grades.map((grade) => entry({ id: grade, grade })),
			cards: grades.map((grade) => card({ id: grade, grade })),
		}),
	);
});

test("place 3: a card without a grade reason fails", () => {
	failsOnce(page({ cards: [card({ gradeReason: "" })] }), "grade");
});

test("place 3: a card without a grade label fails", () => {
	failsOnce(page({ cards: [card({ label: "" })] }), "grade");
});

test("place 3: a card whose grade is not high, medium, or low fails", () => {
	failsOnce(page({ entries: [entry({ grade: "urgent" })], cards: [card({ grade: "urgent" })] }), "grade");
});


test("place 4: an author source with a link passes", () => {
	const source = '<p class="source" data-source="author">In the <a href="https://example.com/pull/1">PR body</a></p>';
	passes(page({ cards: [card({ source })] }));
});

test("place 4: an author source with a commit or file reference passes", () => {
	const source = '<p class="source" data-source="author">In <span class="ref">commit 3fa9c1e</span></p>';
	passes(page({ cards: [card({ source })] }));
});

test("place 4: an author source that points nowhere fails", () => {
	const source = '<p class="source" data-source="author">The author wrote it somewhere</p>';
	failsOnce(page({ cards: [card({ source })] }), "source");
});

test("place 4: a card without a source line fails", () => {
	failsOnce(page({ cards: [card({ source: "" })] }), "source");
});

const LINKED_SOURCE = '<p class="source" data-source="author">Found in the <a href="https://example.com/pull/1">PR body</a></p>';
const SECOND = '<blockquote class="reason">Support asked for a hard limit.</blockquote>';
const FROM_ISSUE = '<p class="reason-source">From <a href="https://example.com/issues/7">issue #7</a></p>';
const NO_REASON = '<p class="no-reason">No reason on record.</p>';
const QUESTION = '<p class="question">Why does the migration add this table?</p>';

test("place 4: two quoted reasons, each followed by its own source, pass", () => {
	passes(page({ cards: [card({ source: LINKED_SOURCE, reason: REASON + SECOND + FROM_ISSUE })] }));
});

for (const [name, reason] of Object.entries({
	"the first of two quotes lacks a source": FIRST + SECOND + FROM_ISSUE,
	"the second of two quotes lacks a source": REASON + SECOND,
	"only the decision has a source": FIRST,
	"the quote source has no link or reference": FIRST + '<p class="reason-source">From the PR body</p>',
	"one quote has two source lines": REASON + FROM_ISSUE,
	"a source follows no quote": NO_REASON + QUESTION + FROM_COMMIT,
})) {
	test(`place 4: fails when ${name}`, () => {
		failsOnce(page({ cards: [card({ source: LINKED_SOURCE, reason })] }), "source");
	});
}

test("place 4: a decision source cannot double as a quote source", () => {
	const both = '<p class="source reason-source" data-source="author">Found in the <a href="https://example.com/pull/1">PR body</a></p>';
	for (const line of [LINKED_SOURCE, both]) {
		failsOnce(page({ cards: [card({ source: "", reason: FIRST + line })] }), "source");
	}
});

test("place 4: a translation after a quote's source passes, and one between them fails", () => {
	const translation = "<p>Translated reason.</p>";
	passes(page({ cards: [card({ source: LINKED_SOURCE, reason: REASON + translation + SECOND + FROM_ISSUE })] }));
	const run = build(page({ cards: [card({ source: LINKED_SOURCE, reason: FIRST + translation + FROM_COMMIT })] }));
	assert.equal(run.status, 1, run.stdout);
	assert.ok(run.problems.length > 0 && run.problems.every((problem) => problem.includes("[source]")), run.stdout);
	assert.ok(!fs.existsSync(run.output), "a failed check must not write the page");
});

test("place 4: a decision found in the code needs no link", () => {
	const source = '<p class="source" data-source="code">Found in the code</p>';
	passes(page({ cards: [card({ source, reason: NO_REASON + QUESTION })] }));
});


test("place 5: 'no reason on record' with a question passes", () => {
	passes(page({ cards: [card({ reason: NO_REASON + QUESTION })] }));
});

test("place 5: 'no reason on record' without a question fails", () => {
	failsOnce(page({ cards: [card({ reason: NO_REASON })] }), "reason");
});

test("place 5: a reason with a question fails", () => {
	failsOnce(page({ cards: [card({ reason: REASON + QUESTION })] }), "reason");
});

test("place 5: a card with neither a reason nor 'no reason on record' fails", () => {
	failsOnce(page({ cards: [card({ reason: "" })] }), "reason");
});


const statuses = (...rows) => `<template class="file-status">\n${rows.join("\n")}\n</template>`;
const covered = (file, ids = "order-cap") => `<code data-cards="${ids}">${file}</code>`;
const excluded = (file) => `<code class="excluded">${file}</code>`;
const unread = (...files) => `<p class="notice unread">Files not read: ${files.map((file) => `<code>${file}</code>`).join(", ")}.</p>`;
const queryChange = (head = repoHead, base = repoBase) => commitNotice(head, base) + statuses(covered("src/query.ts"));
const repoPage = (...lines) =>
	page({ commit: queryChange(), cards: [card({ code: codeBlock("src/query.ts", ...lines) })] });

test("place 6: added, unchanged, and removed lines that equal the files pass", () => {
	const run = passes(
		repoPage(
			line(1, "export function load(filter) {"),
			line(2, "\treturn db.find(filter);", "del"),
			line(2, "\tconst n = db.count(filter);", "add"),
			line(3, "\tif (n &gt; MAX &amp;&amp; filter) throw new TooMany(n);", "add"),
			'<code class="gap">// ...</code>',
		),
		repo,
	);
	assert.doesNotMatch(run.stdout, /not compared/);
});

test("place 6: a line that differs from the file at the head commit fails", () => {
	failsOnce(repoPage(line(2, "\tconst n = db.countAll(filter);", "add")), "code", repo);
});

test("place 6: a removed line that differs from the file at the base commit fails", () => {
	failsOnce(repoPage(line(2, "\treturn db.findAll(filter);", "del")), "code", repo);
});

test("place 6: a line number past the end of the file fails", () => {
	failsOnce(repoPage(line(40, "}")), "code", repo);
});

test("place 6: a file that the commit does not have fails", () => {
	const body = page({
		commit: queryChange(),
		cards: [card({ code: codeBlock("src/missing.ts", line(1, "x")) })],
	});
	failsOnce(body, "code", repo);
});

test("place 6: a code line without a line number fails", () => {
	failsOnce(repoPage('<code class="line">export function load(filter) {</code>'), "code", repo);
});

test("place 6: a code block without a file name fails", () => {
	const code = `<figure class="code"><div class="lines">${line(1, "export function load(filter) {")}</div></figure>`;
	failsOnce(page({ commit: queryChange(), cards: [card({ code })] }), "code", repo);
});

test("place 6: a missing commit still reports unchecked lines and blocks the file check", () => {
	const body = page({ commit: commitNotice("1".repeat(40)), cards: [card({ code: codeBlock("src/query.ts", line(1, "anything")) })] });
	const run = failsOnce(body, "files", repo);
	assert.match(run.stdout, /not compared/);
});

test("place 6: outside a git repository the file check fails and reports unchecked lines", () => {
	const body = page({ cards: [card({ code: codeBlock("src/query.ts", line(1, "anything")) })] });
	const run = failsOnce(body, "files", dir);
	assert.match(run.stdout, /not compared/);
});

test("place 6: missing data-base leaves removed lines unchecked and blocks the file check", () => {
	const body = page({
		commit: `<p class="notice commit" data-head="${repoHead}">Head commit</p>`,
		cards: [card({ code: codeBlock("src/query.ts", line(2, "\treturn db.findAll(filter);", "del")) })],
	});
	const run = failsOnce(body, "files", repo);
	assert.match(run.stdout, /not compared/);
});


test("place 7: a <style> element fails", () => {
	failsOnce(page({ tail: "<style>.decision { color: red; }</style>" }), "style");
});

test("place 7: a style attribute fails", () => {
	failsOnce(page({ before: '<dd class="before" style="color: red">Staff copy orders by hand.</dd>' }), "style");
});

test("place 7: escaped <style> and style= text inside shown code passes", () => {
	const code = codeBlock(
		"web/page.html",
		line(3, "&lt;style&gt;.a { color: red; }&lt;/style&gt;"),
		line(4, '&lt;div style="color: red"&gt;'),
	);
	passes(page({ cards: [card({ code })] }));
});


const REFRESH = '<meta http-equiv="refresh" content="0;url=https://example.com/">';

test("place 8: a <meta> tag fails", () => {
	failsOnce(page({ tail: REFRESH }), "meta");
});

test("place 8: a <meta> tag in a form that browsers read and tag parsers skip fails", () => {
	const forms = {
		"upper case": REFRESH.toUpperCase(),
		"slash after the name": REFRESH.replace("<meta ", "<meta/"),
		"after an empty comment": `<!-->${REFRESH}-->`,
		"after a comment closed with --!>": `<!-- note --!>${REFRESH}-->`,
		"inside an SVG script": `<svg><script>${REFRESH}</script></svg>`,
		"after a stray quote in a tag": `<p ">${REFRESH}<i ">text</i></p>`,
		"not closed, at the end of the body": REFRESH.slice(0, -1),
	};
	for (const [name, tail] of Object.entries(forms)) {
		const run = build(page({ tail }));
		assert.equal(run.status, 1, `${name}: ${run.stdout}`);
		assert.ok(run.problems.some((problem) => problem.includes("[meta]")), `${name}: ${run.stdout}`);
		assert.ok(!fs.existsSync(run.output), `${name}: the page was written`);
	}
});

test("place 8: escaped <meta> text inside shown code and a <metadata> element pass", () => {
	const code = codeBlock("web/meta.html", line(3, '&lt;meta http-equiv="refresh" content="0;url=/next"&gt;'));
	passes(page({ cards: [card({ code })], tail: "<svg><metadata>export</metadata></svg>" }));
});


const behavior = (text) => page({ tail: `<section class="area"><h2>Write the file</h2><p>${text}</p></section>` });

test("place 9: a long dash, a curly quote, or a mid-sentence colon in the writer's own sentence fails", () => {
	const marks = {
		"en dash": "Lines 101–105 close the PR.",
		"em dash": "The hook runs once — after the clone.",
		"em dash entity": "The hook runs once &mdash; after the clone.",
		"curly quote": "The hook is “optional” here.",
		"colon": "The hook changed: it runs after the clone.",
		"colon before a line break in the source": "The hook changed:\n\t\tit runs after the clone.",
	};
	for (const [name, text] of Object.entries(marks)) {
		const run = build(behavior(text));
		assert.equal(run.status, 1, `${name}: ${run.stdout}`);
		assert.equal(run.problems.length, 1, `${name}: ${run.stdout}`);
		assert.ok(run.problems[0].includes("[prose]"), `${name}: ${run.stdout}`);
		assert.ok(!fs.existsSync(run.output), `${name}: the page was written`);
	}
});

test("place 9: the same marks inside a quoted reason, <q>, <code>, and shown code pass", () => {
	const copied = "fix(price): use banker’s rounding — lines 3–5";
	const code = codeBlock("src/price.ts", line(3, `// ${copied}`), `<code class="gap">// ${copied}</code>`);
	passes(
		page({
			cards: [card({ reason: `<blockquote class="reason">${copied}</blockquote>${FROM_COMMIT}`, code })],
			tail: `<section class="area"><h2>Write the file</h2><p>The title is <q>${copied}</q> and the flag is <code>${copied}</code>.</p></section>`,
		}),
	);
});

test("place 9: a colon that introduces code or ends a line passes", () => {
	passes(behavior("Files not read: <code>package-lock.json</code>."));
	passes(behavior("The export accepts one format:"));
	passes(behavior('See <a href="https://example.com/a: b">the record</a> at 10:30.'));
});

test("place 6: a named entity in a shown line is compared as its character", () => {
	const dashBase = git("rev-parse", "HEAD");
	const dashHead = commitFile("// a — b\n");
	const run = passes(
		page({ commit: queryChange(dashHead, dashBase), cards: [card({ code: codeBlock("src/query.ts", line(1, "// a &mdash; b")) })] }),
		repo,
	);
	assert.doesNotMatch(run.stdout, /not compared/);
});

test("nonsense sentences, a low-first list, and an open low card still pass", () => {
	const body = page({
		entries: [entry({ id: "b", grade: "low" }), entry({ id: "a", grade: "high" })],
		cards: [
			card({ id: "a", grade: "high", gradeReason: '<p class="grade-reason">zzz</p>' }),
			card({ id: "b", grade: "low", reason: '<blockquote class="reason">qwerty</blockquote>' + FROM_COMMIT }),
		],
	});
	passes(body);
});


const exportBase = commitFiles({ "export.ts": "const formats = [];\n", "config.ts": "const limit = 100;\n" });
const exportHead = commitFiles({ "export.ts": 'const formats = ["csv"];\n', "migration.sql": "CREATE TABLE history (id INT);\n" });
const exportPage = (rows, notice = "", options = {}) =>
	page({ commit: commitNotice(exportHead, exportBase) + notice + statuses(...rows), ...options });

test("place 10: a migration missing from both the list and cards blocks the page", () => {
	const run = failsOnce(exportPage([covered("export.ts")]), "files");
	assert.match(run.stdout, /migration\.sql/);
});

test("place 10: a failed rewrite leaves the last successful page intact", () => {
	const run = passes(exportPage([covered("export.ts"), excluded("migration.sql")]));
	const original = fs.readFileSync(run.output, "utf8");
	const input = path.join(dir, "incomplete.html");
	fs.writeFileSync(input, exportPage([covered("export.ts")]));
	const retry = spawnSync(process.execPath, [script, input, run.output], { cwd: repo, encoding: "utf8" });
	assert.equal(retry.status, 1, retry.stdout);
	assert.match(retry.stdout, /migration\.sql/);
	assert.equal(fs.readFileSync(run.output, "utf8"), original);
});

test("place 10: even an exact code quote cannot replace the file status", () => {
	const body = page({
		commit: commitNotice(repoHead, repoBase),
		cards: [card({ code: codeBlock("src/query.ts", line(2, "\tconst n = db.count(filter);")) })],
	});
	assert.match(failsOnce(body, "files").stdout, /src\/query\.ts/);
});

test("place 10: files can share cards and a file can have several cards", () => {
	const body = exportPage([covered("export.ts", "csv history"), covered("migration.sql", "history")], "", {
		entries: [entry({ id: "csv" }), entry({ id: "history" })],
		cards: [card({ id: "csv" }), card({ id: "history" })],
	});
	const written = fs.readFileSync(passes(body).output, "utf8");
	assert.doesNotMatch(written, /file-status|data-cards|migration\.sql/);
	assert.match(written, /id="history"/);
});

test("place 10: each listed ID must belong to a card", () => {
	const run = failsOnce(exportPage([covered("export.ts", "order-cap missing"), excluded("migration.sql")]), "files");
	assert.match(run.stdout, /export\.ts/);
	assert.match(run.stdout, /missing/);
	passes(exportPage([covered("export.ts", "order&#45;cap"), excluded("migration.sql")]));
});

test("place 10: a card in a template cannot explain a file on the page", () => {
	const body = exportPage([covered("export.ts"), covered("migration.sql", "hidden")], "", {
		tail: `<template>${card({ id: "hidden" })}</template>`,
	});
	assert.match(failsOnce(body, "files").stdout, /hidden/);
});

test("place 10: malformed file records cannot leak into the published body", () => {
	const body = exportPage([covered("export.ts"), excluded("migration.sql")]);
	for (const invalid of [
		body.replace("</template>", ""),
		body.replaceAll("template", "div"),
		body + excluded("utils.ts"),
		body + covered("other.ts"),
	]) {
		const run = build(invalid);
		assert.equal(run.status, 1, run.stdout);
		assert.match(run.stdout, /\[files\]/);
		assert.ok(!fs.existsSync(run.output));
	}
});

test("place 10: reject missing, empty, conflicting or repeated status records", () => {
	for (const record of [
		"<code>export.ts</code>",
		covered("export.ts", "  "),
		'<code class="excluded" data-cards="order-cap">export.ts</code>',
		'<code class="excluded unread">export.ts</code>',
		'<code data-cards="missing" DATA-CARDS="order-cap">export.ts</code>',
		'<code class="unread" class="excluded">export.ts</code>',
		covered("export.ts") + excluded("export.ts"),
		covered("export.ts") + covered("export.ts"),
	]) {
		const run = build(exportPage([record, excluded("migration.sql")]));
		assert.equal(run.status, 1, record);
		assert.match(run.stdout, /\[files\].*export\.ts/);
		assert.ok(!fs.existsSync(run.output));
	}
});

test("place 10: a conflict names the file and both statuses", () => {
	const run = failsOnce(exportPage([covered("export.ts"), excluded("migration.sql")], unread("migration.sql")), "files");
	for (const word of ["migration.sql", "unread", "excluded"]) assert.ok(run.problems[0].includes(word), run.stdout);
});

test("place 10: unchanged code may appear in a card but not in the status list", () => {
	const code = codeBlock("config.ts", line(1, "const limit = 100;"));
	const rows = [covered("export.ts"), excluded("migration.sql")];
	const run = passes(exportPage(rows, "", { cards: [card({ code })] }));
	assert.doesNotMatch(run.stdout, /not compared/);
	assert.match(failsOnce(exportPage([...rows, excluded("config.ts")]), "files").stdout, /config\.ts/);
});

test("place 10: the page keeps a partial unread notice and drops only the temporary template", () => {
	const notice = unread("migration.sql");
	const body = exportPage([covered("export.ts")], notice, { tail: "<p>Later text.</p>" });
	const written = fs.readFileSync(passes(body).output, "utf8");
	assert.ok(written.includes(body.replace(statuses(covered("export.ts")), "").trim()));
	assert.doesNotMatch(written, /data-cards|file-status/);
	assert.ok(written.indexOf(notice) < written.indexOf('<nav class="decision-list">'));
});

test("place 10: unread files must appear once above the decisions", () => {
	failsOnce(exportPage([covered("export.ts")], unread("migration.sql", "migration.sql")), "files");
	const run = build(exportPage([covered("export.ts")], "", { tail: unread("migration.sql") }));
	assert.equal(run.status, 1, run.stdout);
	assert.match(run.stdout, /\[(top|files)\]/);
	assert.ok(!fs.existsSync(run.output));
});

test("place 10: when every change is unread the page cannot be written", () => {
	const body = page({ commit: commitNotice(exportHead, exportBase) + unread("export.ts", "migration.sql"), cards: [], entries: [] })
		.replace(/<nav[\s\S]*?<\/nav>/, "");
	assert.match(failsOnce(body, "files").stdout, /unread|read/i);
});

test("place 10: renames use the new path, deletions the old path, and unrelated additions their own path", () => {
	const base = commitFiles({ "old.ts": "original\n", "deleted.ts": "discard\n" });
	const head = commitFiles({ "old.ts": null, "new.ts": "original\n", "deleted.ts": null, "new & 다른.ts": "different\n" });
	const body = page({ commit: commitNotice(head, base) + statuses(covered("new.ts"), excluded("deleted.ts"), excluded("new &amp; 다른.ts")) });
	passes(body, path.join(repo, "src"));
	assert.match(failsOnce(body.replace(excluded("deleted.ts"), ""), "files").stdout, /deleted\.ts/);
	assert.match(failsOnce(body.replace(excluded("new &amp; 다른.ts"), ""), "files").stdout, /new & 다른\.ts/);
	const run = build(body.replace("new.ts", "old.ts"));
	assert.equal(run.status, 1);
	assert.match(run.stdout, /new\.ts/);
	assert.match(run.stdout, /old\.ts/);
});

test("place 10: the comparison needs two commits even without quoted code", () => {
	const tree = git("rev-parse", `${exportHead}^{tree}`);
	const body = exportPage([covered("export.ts"), excluded("migration.sql")]);
	assert.match(failsOnce(body.replace(exportHead, tree), "files").stdout, /data-head/);
	assert.match(failsOnce(body.replace(exportBase, "HEAD"), "files").stdout, /data-base/);
	passes(body.replace(exportBase, exportBase.slice(0, 10)).replace(exportHead, exportHead.slice(0, 10)));
});

test("place 10: distinct non-UTF-8 paths must not collapse into one file record", () => {
	const blob = git("rev-parse", `${repoHead}:src/query.ts`);
	const entry = Buffer.from(`100644 blob ${blob}\ta`);
	const input = Buffer.concat([entry, Buffer.from([0xfe, 0]), entry, Buffer.from([0xff, 0])]);
	const tree = execFileSync("git", ["mktree", "-z"], { cwd: repo, input }).toString().trim();
	const empty = execFileSync("git", ["mktree"], { cwd: repo, input: "" }).toString().trim();
	const base = git("commit-tree", empty, "-m", "empty");
	const head = git("commit-tree", tree, "-p", base, "-m", "add two files");
	const body = page({ commit: commitNotice(head, base) + statuses(covered("a\uFFFD")) });
	assert.match(failsOnce(body, "files").stdout, /UTF-8/);
});

test("place 10: after the missing commit becomes available the same input passes", () => {
	const clone = path.join(dir, "partial");
	git("init", "-q", clone);
	git("-C", clone, "fetch", "-q", repo, exportBase);
	const body = exportPage([covered("export.ts"), excluded("migration.sql")]);
	const run = failsOnce(body, "files", clone);
	git("-C", clone, "fetch", "-q", repo, exportHead);
	passes(body, clone);
	assert.ok(!fs.existsSync(run.output));
});

test("place 10: a page without decisions keeps its message and folds the excluded paths", () => {
	const base = commitFiles({ "utils.ts": "const x = 0;\n" });
	const head = commitFiles({ "utils.ts": "const count = 0;\n" });
	const message = "I read every changed file and found no decisions to explain.";
	const body = page({ commit: commitNotice(head, base) + statuses(excluded("utils.ts")), cards: [], tail: `<p>${message}</p>` })
		.replace(/<nav[\s\S]*?<\/nav>/, "");
	const written = fs.readFileSync(passes(body).output, "utf8");
	assert.ok(written.includes(message));
	assert.doesNotMatch(written, /<template|<nav|<details class="decision"/);
	assert.match(written, /<details class="notice">\s*<summary>Files read and excluded \(1\)<\/summary>\s*<ul><li><code>utils\.ts<\/code><\/li><\/ul>\s*<\/details>/);
	assert.ok(written.indexOf("<details") < written.indexOf("<h1>"));
});

test("place 10: excluded paths and the translated label are plain text, even before the notices", () => {
	const base = git("rev-parse", "HEAD");
	const head = commitFiles({ "src/<b>& file.ts": "a\n", "demo.ts": "b\n", "raw.bin": "c\n" });
	const rows = statuses(excluded("src/&lt;b&gt;&amp; file.ts"), excluded("demo.ts"))
		.replace('class="file-status"', 'class="file-status" data-excluded-label="읽고 제외한 파일 &lt;i&gt;"');
	const notice = unread("raw.bin");
	const written = fs.readFileSync(passes(rows + page({ commit: commitNotice(head, base) + notice })).output, "utf8");
	assert.match(written, /<summary>읽고 제외한 파일 &lt;i&gt; \(2\)<\/summary>/);
	assert.match(written, /<ul><li><code>src\/&lt;b&gt;&amp; file\.ts<\/code><\/li><li><code>demo\.ts<\/code><\/li><\/ul>/);
	assert.equal(written.split("raw.bin").length, 2);
	assert.ok(written.indexOf(notice) < written.indexOf("<details"));
	assert.ok(written.indexOf("<details") < written.indexOf("<h1>"));
});

test("place 10: without exclusions the page has no file disclosure", () => {
	const written = fs.readFileSync(passes(exportPage([covered("export.ts")], unread("migration.sql"))).output, "utf8");
	assert.doesNotMatch(written, /<details class="notice"|Files read and excluded/);
});


const classesIn = (html) =>
	new Set([...html.matchAll(/\sclass="([^"]*)"/g)].flatMap((match) => match[1].split(/\s+/).filter(Boolean)));

const sampleBase = commitFiles({
	"src/orders/query.ts": "\n".repeat(18) + "  return db.orders.find(filter);\n",
	"src/orders/list.ts": "\n".repeat(7) + "const PAGE_LIMIT = 500;\n",
});
const sampleHead = commitFiles({
	"src/orders/query.ts": "\n".repeat(13) + "export async function loadOrders(filter: OrderFilter) {" + "\n".repeat(5) +
		"  const count = await db.orders.count(filter);\n  if (count > MAX_EXPORT_ROWS) throw new TooManyOrders(count);\n  return db.orders.find(filter);\n}\n",
	"src/orders/export.ts": "\n".repeat(30) + 'const FORMATS = ["csv"] as const;\n',
	"migrations/0042_export_history.sql": "CREATE TABLE export_history (" + "\n".repeat(6) + ");\n",
	"src/orders/utils.ts": "const count = 0;\n",
	"package-lock.json": "{}\n",
});
const sample = skeleton.replace(/data-head="\w+"/, `data-head="${sampleHead}"`).replace(/data-base="\w+"/, `data-base="${sampleBase}"`);

test("the skeleton keeps the unread warning above the folded list and drops internal records", () => {
	const run = passes(sample);
	assert.equal(run.problems.length, 0, run.stdout);
	assert.doesNotMatch(run.stdout, /not compared/);
	const written = fs.readFileSync(run.output, "utf8");
	assert.match(written, /<p class="notice unread">Files not read: <code>package-lock.json<\/code>/);
	assert.match(written, /package-lock\.json<\/code>\.<\/p>\s*<details class="notice">\s*<summary>Files read and excluded \(1\)<\/summary>\s*<ul><li><code>src\/orders\/utils\.ts<\/code><\/li><\/ul>/);
	assert.doesNotMatch(written, /file-status|data-cards|class="excluded"/);
});

test("every class the skeleton renders has a rule in page.css", () => {
	const rendered = fs.readFileSync(passes(sample).output, "utf8");
	const missing = [...classesIn(rendered)].filter(
		(name) => !new RegExp(`\\.${name}(?![\\w-])`).test(css),
	);
	assert.deepEqual(missing, []);
});

test("every class the check looks for is in the skeleton", () => {
	const run = spawnSync(process.execPath, [script, "--classes"], { encoding: "utf8" });
	assert.equal(run.status, 0, run.stderr);
	const checked = run.stdout.split("\n").filter(Boolean);
	assert.ok(checked.length > 0, "the script lists no classes");
	const inSkeleton = classesIn(skeleton);
	assert.deepEqual(
		checked.filter((name) => !inSkeleton.has(name)),
		[],
	);
});
