import { after, test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const script = fileURLToPath(
	new URL("../../plugins/pr-for-humans/skills/open-pr/scripts/check-body.mjs", import.meta.url),
);
const dir = fs.mkdtempSync(path.join(os.tmpdir(), "check-body-"));
let count = 0;
after(() => fs.rmSync(dir, { recursive: true, force: true }));

const check = (body) => {
	const fixture = path.join(dir, `body-${count++}.md`);
	fs.writeFileSync(fixture, body);
	return spawnSync(process.execPath, [script, fixture], { encoding: "utf8" });
};
const lines = (...rows) => `${rows.join("\n")}\n`;
const body = (...rows) => lines("## Scope", "Covers the whole change.", "## Rollback", ...rows);

const ALL = lines(
	"## Why",
	"Reviewers need a short body.",
	"## What changed",
	"Added a check.",
	"## Scope",
	"One script.",
	"## Tradeoffs",
	"None worth naming.",
	"## Blast Radius",
	"Only this skill.",
	"## Rollback",
	"Revert the commit.",
	"## Verification",
	"Unit tests pass.",
);

test("all seven sections in order pass", () => {
	const result = check(ALL);
	assert.equal(result.status, 0, result.stdout);
	assert.match(result.stdout, /ok/);
});

test("Scope and Rollback alone pass", () => {
	assert.equal(check(body("Revert the commit.")).status, 0);
});

test("a body without Scope fails", () => {
	const result = check(lines("## Rollback", "Revert the commit."));
	assert.notEqual(result.status, 0);
	assert.match(result.stdout, /missing section "## Scope"/);
});

test("swapped sections fail with an order message", () => {
	const result = check(lines("## Rollback", "Revert.", "## Why", "Because."));
	assert.notEqual(result.status, 0);
	assert.match(result.stdout, /:3: section "Why" out of order/);
});

test("a section outside the list fails", () => {
	const result = check(lines("## Summary", "Text.", "## Rollback", "Revert."));
	assert.notEqual(result.status, 0);
	assert.match(result.stdout, /:1: unknown section "Summary"/);
});

test("a body without Rollback fails", () => {
	const result = check(lines("## Why", "Because.", "## Verification", "Tests."));
	assert.notEqual(result.status, 0);
	assert.match(result.stdout, /missing section "## Rollback"/);
});

test("a duplicate section fails", () => {
	const result = check(lines("## Why", "One.", "## Why", "Two.", "## Rollback", "Revert."));
	assert.notEqual(result.status, 0);
	assert.match(result.stdout, /:3: duplicate section "Why"/);
});

for (const text of [
	"Revert it — done.",
	"Lines 1–2 change.",
	"It’s safe.",
	"Say “yes” to it.",
	"Note: revert it.",
	"Do these steps:\n- Revert.",
	"Run `a —\nkey: value` now.",
	"Run `a\n\nb — c` now.",
]) {
	test(`punctuation passes without warnings (${JSON.stringify(text)})`, () => {
		const result = check(body(text));
		assert.equal(result.status, 0, result.stdout);
		assert.match(result.stdout, /^[^\r\n]+ ok\n$/);
		assert.equal(result.stderr, "");
	});
}

test("only a matching fence of sufficient length ends a code block", () => {
	const result = check(lines("## Scope", "~~~~", "~~~", "## Why", "````", "## Summary", "~~~~", "## Rollback"));
	assert.equal(result.status, 0, result.stdout);
});

test("inline triple backticks do not hide the next heading", () => {
	const result = check(lines("## Scope", "```example```", "## Rollback"));
	assert.equal(result.status, 0, result.stdout);
});

test("## Rollback inside a code fence does not count as the section", () => {
	const result = check(lines("## Scope", "Covers it.", "```md", "## Rollback", "```"));
	assert.notEqual(result.status, 0);
	assert.match(result.stdout, /missing section "## Rollback"/);
});

test("a fence indented 4 spaces under a nested bullet is code", () => {
	const result = check(body("- Run the check.", "  - Output.", "    ```", "## Summary", "    ```"));
	assert.equal(result.status, 0, result.stdout);
});

test("backticks in an indented code block after a blank line do not open a fence", () => {
	const result = check(lines("## Scope", "Output below.", "", "    example", "    ```", "## Rollback"));
	assert.equal(result.status, 0, result.stdout);
});

test("backticks indented 4 spaces right after prose open a fence", () => {
	const result = check(lines("## Scope", "Output below.", "    ```", "## Rollback", "    ```"));
	assert.notEqual(result.status, 0);
	assert.match(result.stdout, /missing section "## Rollback"/);
});

test("closing hashes on a heading are not part of the name", () => {
	const result = check(lines("## Scope ##", "Covers it.", "## Rollback ##", "Revert the commit."));
	assert.equal(result.status, 0, result.stdout);
});

for (const text of ["<!-- ## Rollback -->", "<!--", "Keep `<!--` out."]) {
	test(`an HTML comment opener fails (${JSON.stringify(text)})`, () => {
		const result = check(body("Revert the commit.", text));
		assert.notEqual(result.status, 0);
		assert.match(result.stdout, /:5: HTML comment/);
	});
}

test("an HTML comment opener inside a fence fails", () => {
	const result = check(body("```html", "<!-- note -->", "```"));
	assert.notEqual(result.status, 0);
	assert.match(result.stdout, /:5: HTML comment/);
});

const padded = (total) => body(...Array(total - 3).fill("Revert the commit."));

test("a 40-line body passes with no warning", () => {
	const result = check(padded(40));
	assert.equal(result.status, 0, result.stdout);
	assert.doesNotMatch(result.stdout, /warning/);
});

test("a 41-line body passes with a warning on stdout", () => {
	const result = check(padded(41));
	assert.equal(result.status, 0, result.stdout);
	assert.match(result.stdout, /warning, 41 lines, over 40/);
});

test("no argument prints usage on stderr and exits 2", () => {
	const result = spawnSync(process.execPath, [script], { encoding: "utf8" });
	assert.equal(result.status, 2);
	assert.match(result.stderr, /Usage/);
});
