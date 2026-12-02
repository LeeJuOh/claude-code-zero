import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";

const section = (skill) => {
	const file = new URL(`../../plugins/pr-for-humans/skills/${skill}/SKILL.md`, import.meta.url);
	const lines = fs.readFileSync(file, "utf8").split("\n");
	const start = lines.indexOf("## Writing rules");
	assert.notEqual(start, -1, `${skill} has no "## Writing rules" section`);
	const length = lines.slice(start + 1).findIndex((line) => line.startsWith("## "));
	return lines.slice(start, length === -1 ? undefined : start + 1 + length).join("\n").trim();
};

test("open-pr and explain-pr carry the same writing rules", () => {
	assert.equal(section("explain-pr"), section("open-pr"));
});
