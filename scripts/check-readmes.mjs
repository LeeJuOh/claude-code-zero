#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";

const AI_WORDS =
  /\b(additionally|crucial|delve|enhance|foster|landscape|pivotal|showcase|testament|underscore|vibrant|utilize|leverage|substrate|wedge|vector|nexus|primitive|primitives|harness|scaffolding|paradigm|ratchet|flywheel|serves as|stands as|boasts|simply|easily|quickly|in order to|etc\.)\b/gi;

const EMOJI_RE = /[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu;

function stripInlineCode(line) {
  return line.replace(/`[^`]*`/g, "");
}

function stripUrlsAndLinks(line) {
  return line
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, "$1")
    .replace(/https?:\/\/\S+/g, "");
}

function checkFile(filePath) {
  const absPath = path.resolve(filePath);
  const dir = path.dirname(absPath);
  const lines = fs.readFileSync(absPath, "utf8").split(/\r?\n/);
  const issues = [];

  let inFence = false;
  let fenceChar = "";
  let fenceLen = 0;
  let h1Count = 0;
  let prevHeadingLevel = 0;

  for (let i = 0; i < lines.length; i++) {
    const lineNo = i + 1;
    const raw = lines[i];
    const fenceMatch = raw.match(/^\s*(`{3,}|~{3,})/);

    if (fenceMatch) {
      const marker = fenceMatch[1];
      if (!inFence) {
        inFence = true;
        fenceChar = marker[0];
        fenceLen = marker.length;
      } else if (marker[0] === fenceChar && marker.length >= fenceLen) {
        inFence = false;
      }
      continue;
    }

    if (inFence) continue;

    // Check relative links before stripping links
    for (const m of raw.matchAll(/\[[^\]]+\]\(([^)]+)\)/g)) {
      const target = m[1].split("#")[0].trim();
      if (!target || /^(https?:|mailto:)/i.test(target)) continue;
      const resolved = path.resolve(dir, target);
      if (!fs.existsSync(resolved)) {
        issues.push(`${filePath}:${lineNo}: broken relative link (${target})`);
      }
    }

    // Heading checks
    const headingMatch = raw.match(/^(#{1,6})\s+(.+)$/);
    if (headingMatch) {
      const level = headingMatch[1].length;
      const text = headingMatch[2].trim();
      if (level === 1) h1Count++;
      if (prevHeadingLevel > 0 && level > prevHeadingLevel + 1) {
        issues.push(`${filePath}:${lineNo}: skipped heading level (H${prevHeadingLevel} to H${level})`);
      }
      prevHeadingLevel = level;

      if (/\bQuick Start\b/.test(text)) {
        issues.push(`${filePath}:${lineNo}: use sentence case heading ("Quick start")`);
      }
    }

    const prose = stripUrlsAndLinks(stripInlineCode(raw));

    // Skip blockquote GitHub alert syntax like > [!WARNING]
    if (/^\s*>\s*\[![A-Z]+\]\s*$/.test(raw)) continue;

    if (/[—–]/.test(prose)) {
      issues.push(`${filePath}:${lineNo}: long dash in prose`);
    }
    if (/[“”‘’]/.test(prose)) {
      issues.push(`${filePath}:${lineNo}: curly quote in prose`);
    }
    if (/;/.test(prose)) {
      issues.push(`${filePath}:${lineNo}: semicolon in prose`);
    }
    if (/[→←]|<-|->/.test(prose)) {
      issues.push(`${filePath}:${lineNo}: arrow in prose`);
    }
    if (EMOJI_RE.test(prose)) {
      issues.push(`${filePath}:${lineNo}: decorative emoji in prose`);
    }
    if (/\*\*[^*]+:\*\*|\*\*[^*]+\*\*:/.test(prose)) {
      issues.push(`${filePath}:${lineNo}: bold label with colon`);
    }
    // Mid-sentence colon: colon followed by space and lowercase word (outside headings and link labels)
    const noBadge = prose.replace(/!\[[^\]]*\]/g, "");
    if (!headingMatch && /:\s+[a-z]/.test(noBadge)) {
      issues.push(`${filePath}:${lineNo}: mid-sentence colon`);
    }
    for (const m of prose.matchAll(AI_WORDS)) {
      issues.push(`${filePath}:${lineNo}: banned word (${m[0]})`);
    }
  }

  if (h1Count !== 1) {
    issues.push(`${filePath}:1: expected 1 H1 heading, found ${h1Count}`);
  }

  return issues;
}

function discoverDefaultFiles() {
  const files = [];
  for (const rootFile of ["README.md", "README.ko.md"]) {
    if (fs.existsSync(rootFile)) files.push(rootFile);
  }
  if (fs.existsSync("plugins")) {
    for (const entry of fs.readdirSync("plugins").sort()) {
      const candidate = path.join("plugins", entry, "README.md");
      if (fs.existsSync(candidate)) files.push(candidate);
    }
  }
  return files;
}

const targets = process.argv.slice(2);
const files = targets.length > 0 ? targets : discoverDefaultFiles();

let allIssues = [];
for (const file of files) {
  allIssues = allIssues.concat(checkFile(file));
}

if (allIssues.length > 0) {
  for (const issue of allIssues) console.error(issue);
  console.error(`\nFound ${allIssues.length} issue(s) across ${files.length} file(s).`);
  process.exit(1);
}

console.log(`OK: ${files.length} README file(s) passed.`);
