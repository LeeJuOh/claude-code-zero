# skill-creator-pro

> Create a skill, check when agents select it, and compare results with and without it.

## Why you need it

A skill can load for the right request and still give weak instructions. It can also work well when invoked by name yet never trigger from its description. Those two problems need separate tests.

`skill-creator-pro` tests description triggers against sample prompts, then runs the same tasks with and without the skill so you can compare actual outputs side by side. It builds on [Anthropic's skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) and helps you decide when a hook fits better, when to retire a skill, and what to check before publishing.

## Quick start

Requires Python 3 for the evaluation scripts, benchmark viewer, and description optimizer.

Install the plugin in Claude Code.

```shell
/plugin install skill-creator-pro@claude-code-zero
```

Run either skill depending on whether you want interactive iteration or autonomous optimization.

```text
/skill-creator-pro I want to make a skill for X
/skill-creator-pro improve this skill @path/to/skill
/skill-creator-pro:auto-optimize @path/to/skill
```

## Commands

| Command | Invocation | What it does |
| --- | --- | --- |
| `/skill-creator-pro` | Auto or slash | Draft or improve a skill with human-in-the-loop coaching, parallel baseline-vs-skill evaluation, and description-trigger optimization. |
| `/skill-creator-pro:auto-optimize` | Slash only | Autonomously iterate on an existing skill's output quality against binary evaluations. |

## Two workflows

### `/skill-creator-pro` (interactive)

Use `/skill-creator-pro` when the skill is new, the requirements are unclear, or you want to steer every edit. It captures your intent, drafts the skill, runs your test prompts in parallel with and without the skill, and opens an HTML benchmark viewer showing side-by-side outputs and run-to-run variance. It waits for your feedback before editing. A separate description optimizer tunes the frontmatter so the skill triggers on matching requests and stays quiet on unrelated ones.

### `/skill-creator-pro:auto-optimize` (autonomous)

Use `/skill-creator-pro:auto-optimize` once a skill already works reasonably well and you have binary evaluations ready to push output quality higher. It runs the skill repeatedly in fresh subagents that never see the evaluation criteria, scores each output, inspects failures, and revises the prompt automatically while tracking scores on a live dashboard.

This workflow optimizes output quality, not trigger accuracy. It is modeled on Karpathy's [autoresearch](https://github.com/karpathy/autoresearch) loop. Because it edits the skill in place and spends many model calls, Claude never launches it on its own.

## License

MIT. The `skill-creator-pro` skill derives from Anthropic's `skill-creator` (Apache-2.0, see [LICENSE.txt](skills/skill-creator-pro/LICENSE.txt)).
