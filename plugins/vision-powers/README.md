# vision-powers

> Turn a git diff, plugin, or Markdown document into an annotated report with diagrams.

## Why you need it

A raw diff shows changed lines without showing the callers and data flows around them. Reading twelve changed files in order still leaves you guessing what the change actually does.

`diff-visual` introduces the surrounding system first, draws the relationships, and walks through the changed code before you judge the patch. Geoffrey Litt's [explain-diff](https://gist.github.com/geoffreylitt/a29df1b5f9865506e8952488eac3d524) illustrates this pattern. Choose an HTML report when you want to explore diagrams interactively, or Markdown when the explanation belongs in a PR or chat. For examples of annotated HTML beside code, see Thariq Shihipar's [The unreasonable effectiveness of HTML](https://thariqs.github.io/html-effectiveness/).

## Quick start

Install the plugin in Claude Code.

```shell
/plugin install vision-powers@claude-code-zero
```

Run any skill in plain words, or invoke `/fact-check` by slash command.

```text
visualize diff HEAD
visualize diff #142 --lang ko
analyze ./plugins/my-plugin --mode security
doc-visual ./docs/spec.md --format md
/fact-check
list reports
```

## Skills

| Skill | Invocation | What it does |
| --- | --- | --- |
| `diff-visual` | Auto or slash | Explain a commit, branch, or PR with system background, diagrams, a code walkthrough, and a five-question quiz. |
| `plugin-visual` | Auto or slash | Audit a Claude Code plugin (local path, installed plugin name, or GitHub URL) for security, environment fit, skill quality, and architecture. |
| `doc-visual` | Auto or slash | Turn any Markdown document (spec, RFC, ADR, research note) into an HTML or Markdown report with Mermaid diagrams per section. |
| `fact-check` | Slash only (`/fact-check`) | Check claims in a report or document against the codebase and git history, fix inaccuracies in place, and republish if the target is a published Artifact. |
| `report-manager` | Auto or slash | List, open, delete, search, and refine saved reports, including republishing updates to the same Artifact link. |

## What `diff-visual` includes

Run `diff-visual` right after an agent finishes a change (before you push) or before you review a teammate's PR.

```text
visualize diff HEAD                    # review your agent's work before pushing
visualize diff #142                    # understand a PR before judging it
visualize diff main...feature-auth     # compare two branches
visualize diff HEAD --format md        # Markdown for PRs or chat, with quiz answers folded
visualize diff HEAD --lang ko          # prose and quiz in Korean, code and paths untouched
```

Each `diff-visual` report has four sections.

| Section | Content |
| --- | --- |
| **Background** | The subsystem the change lands in (folded once you know it) and the exact code the change touches. |
| **Intuition** | The core idea in one paragraph, one small worked example, and before-and-after diagrams carrying real data. Every box names a verified symbol in the tree, and deleted elements remain as dotted ghosts. |
| **Code** | The change walked in logical reading order rather than alphabetical file order. Scripts extract every snippet directly from git instead of retyping it. The full diff sits folded at the bottom. |
| **Quiz** | Five questions that test whether you followed the change, with explanations for each option. |

`diff-visual` gives no verdict and does not block a push. When it spots a new dependency cycle, it marks the diagram without judging whether the change is good. Review judgment stays with you or a code-review tool.

## Output channels and options

Every report skill accepts `--format html` (default) or `--format md`, and `--lang <ISO code>` (such as `ko`, `ja`, or `es`). Without `--lang`, the output matches your message language.

| Format and account | Delivery channel | Rendering |
| --- | --- | --- |
| `html` on a capable account (default) | claude.ai Artifact link | Claude built-in Artifact renderer |
| `html` with `--local`, or non-capable session | Local file in `${CLAUDE_PLUGIN_DATA}/reports/` | Local HTML with Mermaid zoom, pan, fullscreen, and PNG export |
| `md` | Chat reply plus saved copy in `${CLAUDE_PLUGIN_DATA}/reports/` | Markdown with Mermaid code fences |

Keep these delivery rules in mind:

- **Choosing local HTML.** Pass `--local` (or ask to keep it local) when you need Mermaid zoom, pan, PNG export, or chart types that Artifacts convert to tables. To make local files your default, tell Claude to set `artifact` to `false` in config. You can still publish one run with `--artifact`.
- **Sharing limits.** On Pro and Max accounts, claude.ai Artifact links are private to you. On Team and Enterprise accounts, sharing stays inside your organization. Send the local `.html` file (`--local`) when sharing outside your organization.
- **Markdown and Artifacts.** Because claude.ai Artifacts do not render Mermaid diagrams inside Markdown, `--format md` stays in chat by default. Pass `--artifact` to publish the raw Markdown with fenced code blocks anyway.
- **Non-capable sessions.** API-key, CI, and restricted org sessions fall back to local HTML automatically with a one-line notice.

### Plugin analysis options

`plugin-visual` accepts local paths, installed plugin names, GitHub repository URLs, and GitHub `/tree/<branch>/<subpath>` URLs.

```text
analyze ./plugins/my-plugin
analyze ./plugins/my-plugin --local
analyze claude-code-zero/my-plugin
analyze https://github.com/org/repo/tree/main/plugins/x
analyze ./plugins/my-plugin --mode security
analyze ./plugins/my-plugin --mode overview
```

Available modes are `--mode analyze` (default, full report), `--mode security` (security audit only), and `--mode overview` (short summary). Each mode confirms your audience and focus before generating the report.

### Visual self-audit and refinement

When local Chrome or Chromium is installed (`CHROME_BIN` overrides discovery), report skills render local HTML reports to PNG, inspect layout density, hierarchy, Mermaid rendering, and overflow, and fix issues up to twice before delivery. Without Chrome, the audit skips with a warning and still delivers the report.

To revise part of an existing report without regenerating the whole file, ask to refine specific sections (for example, `refine section 3 of the last report` or `/report-manager refine`).

## License

MIT
