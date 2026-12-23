# Writing

## Why you need it

A fix can show what changed without explaining why you chose it. Writing asks for that decision and waits. You can work on a section together without putting unfinished text in your manuscript. When a problem repeats, you can practise fixing it yourself instead of only reading the fix.

## Quick start

Use Python 3.9 or later on macOS or Linux. Install the plugin in Claude Code.

```text
/plugin marketplace add LeeJuOh/claude-code-zero
/plugin install writing@claude-code-zero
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

For documentation of a tool, such as a usage guide, the skill picks what the reader wants from the document. It leaves out notes that serve another purpose. It tells you what it left out and which kind of document could hold it.

A review explains problems and suggests a direction. Ask for wording if you want a replacement. Polishing a named file saves sentence edits inside the requested passage and leaves accurate, natural text alone. If you change a sentence while the skill works on it, your version stays. Asking for the same polish again leaves the file as it is.

Say the article is finished, or ask for a review of the whole article, and a fresh reader that has not seen your conversation reads the manuscript. You see its one-sentence reading first, then the findings checked against your sources. Ask for fixes in the same request and a second fresh reader reads the revised text once. If your tool cannot start a reader, the skill checks the text itself and tells you so.

### Practice

Practice lets you fix your own text with feedback. When a review finds the same kind of problem in two or more places, the skill offers practice once. Say yes, or ask for it yourself, for example `/writing:writing Let me practise fixing post.md myself.` The skill asks one question about one place and waits while you fix it. It never edits your manuscript during practice. After each fix it tells you whether the problem is solved and points out any added value that your sources do not show. Ask for an example when you are stuck. Examples stay in chat. With practice records kept, once you fix the same kind of problem without a specific hint in two different paragraphs, the next practice of that kind starts with a smaller hint in all three tools.

### Style

Before it drafts, co-writes or polishes, the skill applies the style rules you approved for that kind of article. When you change the style of an article or ask for a style change, the skill notes the change if you keep style notes. If the same change shows up in a second article, the skill asks when you finish that article whether to make it a rule and where the rule applies. A preference you state for future writing, such as short blog intros, becomes a rule at once. Your current request and manuscript come before any rule.

## Configuration

The three tools share private article records under `~/.local/share/claude-code-zero/writing/articles/`. To choose another location, set `WRITING_HOME` to the same absolute parent directory in each tool before starting it. Changing the setting does not move old records. Allow access to this directory if your tool asks.

Records can include paths, notes, confirmed decisions, outlines, pending drafts and next steps. Your manuscript stays where you edit it. To skip a record, say so in your request. Simple questions and one-off reviews and corrections leave no article record.

Two more files sit next to `articles/`. `style.json` keeps your style notes and rules. `practice.json` keeps the problem type, paragraph number, hint and result for each place you practised. It keeps a hash of the manuscript path instead of the path. Neither file holds manuscript sentences or the conversation.

Style notes and practice results each need their own consent. The skill asks once, the first time it has one to save. A yes to one does not turn on the other. Choosing a records location is not consent. A rule you approve or state is saved because you asked for it. To stop either record, say so, and the skill stops saving to it and asking. To save one item without consent, ask for that item. Your consent stays as it was.

## Limits

Keep private records out of published directories. If two articles match, identify the one you want. Confirm the new location after moving a manuscript. A script compares each polish edit with your original. It flags changes to numbers, units, inline code, names with underscores and some words such as `only`, `not` and `must`. A flagged edit reaches your file only after you approve it. The script misses other changes of meaning, such as a dropped `if` clause or `doesn't` turned into `does`. Compare the edited text with your original, and check that each value refers to the right event.

If `style.json` or `practice.json` is damaged or comes from a newer plugin version, the skill tells you once and leaves the file as it is. It saves nothing to that file. Writing continues without style rules, and practice starts with the most specific hint.
