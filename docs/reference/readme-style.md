# Plugin README style

Write READMEs from the user's perspective so a tired engineer understands on the first read.

## Section order

1. **Why you need it** (or **Why**). Name the pain of not having the plugin first. Cite outside articles only to explain the problem, never as proof that the plugin works.
2. **Quick start**. Show install and the first useful command in a few lines.
3. **Commands** or **Skills**. List commands and options in a reference table. Describe behavior in short prose or tables rather than a bullet-only Features list.
4. **Configuration** and **Limits**. Document user-facing config keys, prerequisites, and known limits.

## Content and prose rules

- Keep internal implementation details out of the README. Omit internal script paths, hook filenames, handler names, and hash algorithms unless the user must configure or invoke them.
- Use sentence-case headings (`Quick start`, not `Quick Start`). Keep one H1 per file and do not skip heading levels.
- Write short sentences in active voice, one idea per sentence.
- Do not use long dashes, curly quotes, semicolons, decorative emojis, or arrows in prose.
- Use a colon only before a list or an example, never mid-sentence as a connector.
- Use plain everyday words. Avoid AI filler and abstract buzzwords (`delve`, `leverage`, `utilize`, `harness`, `surface`, `scaffolding`, `primitive`, `simply`, `easily`, `etc.`).

## Verification

Run `node scripts/check-readmes.mjs` after editing a README. The script catches formatting, punctuation, banned words, and broken links. Always reread the prose directly as well, because passing the script does not prove the writing is clear or natural.
