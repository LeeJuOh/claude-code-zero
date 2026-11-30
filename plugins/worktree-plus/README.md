# worktree-plus

> Set up gitignored local files in each Claude Code worktree and block cleanup when unfinished work remains.

## Why you need it

A separate git worktree lets another session edit a branch while you keep working. Because git only checks out tracked files, local files such as `.env` are missing until you copy them.

Cleaning up a worktree carries the opposite risk. Without a pre-removal check, deleting a worktree can discard uncommitted edits, untracked files, or commits you have not pushed yet. `worktree-plus` automates file setup on create and checks for unfinished work on remove.

## Quick start

Requires `jq` (`brew install jq`).

Install the plugin in Claude Code.

```shell
/plugin install worktree-plus@claude-code-zero
```

Start a new Claude Code session after install. On first session start, the plugin registers its worktree hooks in your `settings.json` (local or global, matching where you enabled the plugin) and prints a short summary.

Use any Claude Code worktree entry point.

```shell
claude -w                # start in a new worktree
claude -w my-feature     # start in a named worktree
```

You can also ask Claude mid-session to create a worktree (`EnterWorktree`), or run subagents with `isolation: "worktree"`. Every entry point uses the same hooks.

## What it adds

| Capability | Behavior |
| --- | --- |
| Branch base | Starts from `HEAD` by default, configurable with `worktreeplus.baseBranch`. |
| Worktree path | Configurable with `worktreeplus.dirBase` (default `.claude/worktrees`). |
| Remote tracking | Supports `--guess-remote` and respects `worktree.guessRemote`. |
| Branch prefix | Configurable with `worktreeplus.branchPrefix` (default `worktree-`). |
| Gitignored files | Copies paths listed in `.worktreeinclude` and symlinks paths listed in `.worktreelink`. |
| Re-entry | Reuses an existing worktree when you reopen the same branch. |
| Audit log | Writes `.worktree.log` inside each worktree with creation details, copy or link results, and block reasons. |
| Cleanup guard | Blocks removal if uncommitted changes, untracked files, or unpushed commits exist. |
| Setup skill | `/worktree-setup` (slash only) views or updates settings and builds `.worktreeinclude` and `.worktreelink`. |

## Gitignored files

Run `/worktree-setup` instead of writing config files by hand. It scans what your repository ignores, suggests which paths to copy and which to symlink, and merges approved entries into existing files without overwriting your comments.

Do not add `node_modules/`, `.venv/`, or any per-branch dependency directory to `.worktreelink`. A symlink shares one directory across every worktree, so installing a package in one branch mutates every other branch. Copy those directories with `.worktreeinclude` or reinstall per worktree. Do not list git-tracked directories in either file, because git already checks them out.

Both files take one literal path per line, relative to the repository root. Glob patterns such as `.env*` are read as literal filenames, and `#` starts a comment only at the start of a line.

List files to copy independently per worktree in `.worktreeinclude`.

```text
.env
config/secrets.yaml
notes/local-todo.md
```

List large, branch-independent directories to share via symlink in `.worktreelink`, such as downloaded models, media assets, content-addressed caches, or read-only reference repositories.

```text
models/
assets/media/
references/
```

## Removal safety

When Claude Code removes a worktree through the hook, `worktree-plus` blocks removal if any of these conditions hold:

- Staged or unstaged changes exist.
- Untracked files exist.
- Commits have not been pushed to the branch's upstream.

For a branch with no upstream, cleanup removes only the worktree directory and keeps the branch. If `git worktree remove` fails, the directory stays untouched.

## Configuration

All settings live in git config. Use `--local` for one repository (default) or `--global` for all repositories.

### Plugin settings

| Key | Default | Example |
| --- | --- | --- |
| `worktreeplus.baseBranch` | `HEAD` | `git config worktreeplus.baseBranch develop` |
| `worktreeplus.branchPrefix` | `worktree-` | `git config worktreeplus.branchPrefix "feat-"` |
| `worktreeplus.dirBase` | `.claude/worktrees` | `git config worktreeplus.dirBase ".worktrees"` |

### Git native setting

| Key | `worktree-plus` default | Git default |
| --- | --- | --- |
| [`worktree.guessRemote`](https://git-scm.com/docs/git-worktree#_configuration) | `true` (auto-track matching remote branches) | `false` |

Run this command to inspect active settings.

```shell
git config --get-regexp '^worktreeplus\.|^worktree\.guessRemote'
```

Keep these config rules in mind:

- `branchPrefix` is literal, so include your own separator (`feat-` produces `feat-name`, while `feat` produces `featname`).
- `dirBase` accepts a path relative to the repository root or an absolute path. It does not expand `~`, so write `$HOME` explicitly if needed.
- A `--global` absolute `dirBase` creates one subfolder per repository (`<dirBase>/<repo>/<name>`) to avoid collisions. A `--local` path is used as written. Worktrees created before 3.2.0 directly under a global `dirBase` still reopen by branch.
- Changing `dirBase` does not move existing worktrees. Finish or remove active worktrees before changing it.

## Why hooks are added to `settings.json`

`claude -w` creates the worktree before Claude Code loads plugins, so plugin-level `hooks.json` fires too late. Registering the `WorktreeCreate` and `WorktreeRemove` hooks in `settings.json` lets them run early enough to cover every worktree command, including `claude -w`.

## License

MIT
