# Writing

## Why you need it

A fix can show what changed without explaining why you chose it. Writing asks for that decision and waits. You can work on a section together without putting unfinished text in your manuscript.

## Quick start

Use Python 3.9 or later on macOS or Linux. Load the local plugin from the repository root in Claude Code.

```sh
claude --plugin-dir ./plugins/writing
```

Start with your notes. Send the suggested request when you want to proceed.

```text
/writing:writing-help I want to write a post about the incident in notes.md. Where should I start?
/writing:writing Use notes.md to outline the cause and fix for developers. Stop at the outline.
```

## Skills

Use the two skills together. Keep both directories under the same `skills/` folder. For a local Codex or Antigravity workspace, copy both into `.agents/skills/`.

| Tool | Get advice | Start or resume work |
| --- | --- | --- |
| Claude Code plugin | `/writing:writing-help` | `/writing:writing` |
| Codex | `$writing-help` | `$writing` |
| Antigravity | `/writing-help` | `/writing` |

Advice gives you one next step, a reason and a request to copy. It leaves your files alone. With no article specified, it explains how to start.

Ask for material, a direction, an outline or a draft. A complete draft appears in chat unless you request a file. To co-write, name the section. Review and refine the proposal in chat, then say which version to insert. If you have no destination yet, the skill asks where to save it at that point.

A review explains problems and suggests a direction. Ask for wording if you want a replacement. Polishing a named file saves sentence edits inside the requested passage and leaves accurate, natural text alone. If you change a sentence while the skill works on it, your version stays. Asking for the same polish again leaves the file as it is.

Say the article is finished, or ask for a review of the whole article, and a fresh reader that has not seen your conversation reads the manuscript. You see its one-sentence reading first, then the findings checked against your sources. Ask for fixes in the same request and a second fresh reader reads the revised text once. If your tool cannot start a reader, the skill checks the text itself and tells you so.

## Configuration

The three tools share private article records under `~/.local/share/claude-code-zero/writing/articles/`. To choose another location, set `WRITING_HOME` to the same absolute parent directory in each tool before starting it. Changing the setting does not move old records. Allow access to this directory if your tool asks.

Records can include paths, notes, confirmed decisions, outlines, pending drafts and next steps. Your manuscript stays where you edit it. To skip a record, say so in your request. Simple questions and one-off reviews and corrections leave no record.

## Limits

Keep private records out of published directories. If two articles match, identify the one you want. Confirm the new location after moving a manuscript. Literal checks flag changes to numbers, units, identifiers and conditions. A flagged polish edit reaches your file only after you approve it. You still need to check that each value refers to the right event.
