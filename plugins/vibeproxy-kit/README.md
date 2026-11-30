# vibeproxy-kit

> Configure VibeProxy `cc-*` shell aliases on macOS without overwriting your manual edits.

Requires macOS, `/Applications/VibeProxy.app`, and `zsh`.

## Why you need it

VibeProxy lets you route Claude Code through Codex, GitHub Copilot, Antigravity, Gemini, Qwen, and Z.AI GLM backends over a local proxy. Managing that setup by hand means editing `~/.cli-proxy-api/config.yaml` per backend, keeping `~/.zshrc` aliases consistent, and troubleshooting silent model routing when two backends expose the same model name.

`vibeproxy-kit` discovers which backends are active, probes each backend in isolation so every model maps to the right provider, and updates only its managed config and shell blocks. Both files are backed up before every write and rolled back together if validation fails.

> [!WARNING]
> This plugin automates local alias and config management for routing Claude Code through VibeProxy/CLIProxyAPIPlus-backed providers.
> Depending on the provider and account type, this usage pattern may violate Terms of Service and may lead to account restrictions, suspension, or permanent bans.
> You are solely responsible for how you use this setup. Review the upstream provider and proxy documentation before enabling it.
> This plugin does not make unofficial provider routing safe, compliant, or supported.
> For upstream warnings and public reports involving Antigravity/Gemini routing, see [VibeProxy's warning](https://github.com/automazeio/vibeproxy/blob/main/FACTORY_SETUP.md), [Antigravity Account Banned](https://github.com/1rgs/claude-code-proxy/issues/95), and [Accounts getting banned due to TOS violation](https://github.com/badrisnarayanan/antigravity-claude-proxy/issues/277).

## Quick start

### Prerequisites

- macOS with [VibeProxy.app](https://github.com/automazeio/vibeproxy) installed in `/Applications`
- Active subscriptions authenticated in VibeProxy for every backend you want to expose
- Python 3 (installs `ruamel.yaml` automatically on first run if missing)
- `zsh` with `~/.zshrc`

### Install and configure

1. Install the plugin in Claude Code.

```shell
/plugin install vibeproxy-kit@claude-code-zero
```

2. Launch VibeProxy, open **Settings** from the menu bar, and authenticate every backend you subscribe to. For Gemini, GUI OAuth is broken ([issue #286](https://github.com/automazeio/vibeproxy/issues/286)), so log in with the CLI instead.

```shell
/Applications/VibeProxy.app/Contents/Resources/cli-proxy-api-plus -login --config /Applications/VibeProxy.app/Contents/Resources/config.yaml
```

3. Run `/setup-aliases` (slash only) in Claude Code.

The skill inspects your VibeProxy installation, offers to migrate existing manual `cc-*` aliases on first run, lets you choose backends, models, and reasoning effort levels, and validates each alias against the running proxy.

## Commands

| Command | What it does |
| --- | --- |
| `/setup-aliases` | Discover active backends, choose models and effort levels, update managed blocks in `~/.cli-proxy-api/config.yaml` and `~/.zshrc`, and validate aliases against `/v1/models`. |
| `cc-list` | Shell helper regenerated on every apply. Prints all configured aliases grouped by backend, including shortcuts. |

### Operating modes

Every `/setup-aliases` run asks for one of three modes.

- **Keep.** Leave the managed block unchanged and re-validate against `/v1/models`.
- **Merge update.** Add or remove backends and models in place, reusing cached probe catalogs up to 30 days old.
- **Reset and reconfigure.** Remove the managed block and start over. Use this mode to uninstall.

## Behavior and configuration

### One backend probed at a time

VibeProxy merges all enabled backends into a single `/v1/models` list, so a shared model name such as `gpt-5.4` hides which provider handles it. During probing, the skill enables one backend at a time to attribute every model accurately.

### Reasoning effort and server overrides

Models such as `gpt-5.4` and `claude-opus-4.6` accept parenthesized effort suffixes like `gpt-5.4(high)`. VibeProxy parses the suffix at request time rather than treating it as a separate model.

For Codex and Copilot effort aliases, the skill also writes a matching `payload.override` entry in `~/.cli-proxy-api/config.yaml`. Callers that bypass the shell (such as IDEs or direct API scripts) still receive the configured effort instead of falling back to the proxy's `medium` default. Other backends use the shell suffix only.

### Shortcut aliases

Every canonical alias receives a shortcut in the form `cc-{backend}-{model}-{effort}` using two-letter backend codes (`cx` for Codex, `cp` for Copilot, `ag` for Antigravity, `gm` for Gemini, `qw` for Qwen, `za` for Z.AI) and version-free model names (such as `opus`, `gpt`, `gemini-pro`). For example, `cc-cx-med` maps to `cc-codex-gpt54-med`, and `cc-cp-opus-high` maps to `cc-copilot-opus46-high`.

### Isolated routing, port 8318, and validation

- **No upstream name collisions.** Aliases are written with `fork: false`, removing raw upstream names from VibeProxy's registry (including GitHub Copilot's auto-injected Claude aliases) so only your explicit `cc-*` aliases route requests.
- **Direct proxy port.** This plugin targets port `8318` (CLIProxyAPIPlus) directly instead of port `8317` (ThinkingProxy), because Claude Code sends its own thinking parameters.
- **Restart before validation.** VibeProxy merges `~/.cli-proxy-api/config.yaml` into `~/.cli-proxy-api/merged-config.yaml` only on launch, so `/setup-aliases` restarts VibeProxy before sending a real chat-completions check for each alias.

## How it treats your files

The plugin edits only two files, backs up both before writing, and rolls back both if validation fails.

- `~/.cli-proxy-api/config.yaml` keeps all unrelated keys, comments, and formatting intact, modifying only the `oauth-model-alias` entries tracked in its state file.
- `~/.zshrc` modifies only its marker-delimited managed block and leaves manual aliases outside the block untouched unless you choose to migrate them.

## License

MIT
