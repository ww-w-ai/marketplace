# ww-w-ai Marketplace

> **ww-w-ai** — worldwide-wow AI. Wowing the world with AI.

Claude Code, Codex and Antigravity plugin marketplace by [ww-w-ai](https://github.com/ww-w-ai).

## Claude Code

```bash
claude plugin marketplace add ww-w-ai/marketplace
```

## Codex

```bash
codex plugin marketplace add ww-w-ai/marketplace
codex plugin add ai-native-cowork@ww-w-ai
```

## Antigravity

Install the Antigravity CLI and Python 3.9+. Clone this catalog to a new directory.
Replace `/absolute/path/to/marketplace` with your chosen destination.

```sh
git clone https://github.com/ww-w-ai/marketplace.git /absolute/path/to/marketplace
python3 /absolute/path/to/marketplace/scripts/install-antigravity.py all
agy plugin list
```

Replace `all` with one package name for a single install. The installer checks each GitHub
release ZIP against the [catalog](.antigravity-plugin/marketplace.json), validates it with
`agy plugin validate --strict`, then installs the extracted directory.
For manual installation extract a release ZIP and run `agy plugin install /absolute/path/to/extracted-directory`.

| Package | Skills | Scope |
|---|---:|---|
| super-video-agent | 1 | Production guide, local render scripts and media checks. Perceptual review depends on host tools. |
| interior-studio | 1 | Local Python viewer builder. A separate image tool is required for photoreal edits. |
| super-token-saver | 4 | Claude Code and Codex usage and handoff data. No Antigravity transcript parsing or Claude hooks. |
| ai-native-cowork | 6 | Skill workflows without Claude-only agents or hooks. Check runtime requirements for session analytics. |

This catalog is maintained by ww-w-ai. It does not require a listing in Google's official marketplace.

## Available Plugins

| Plugin | Description |
|--------|-------------|
| [super-token-saver](https://github.com/ww-w-ai/super-token-saver) | Claude Code keeps cutting you off? Not anymore. Spend less, code longer, and see exactly where your tokens go — zero config. |
| [dari-standards](https://github.com/ww-w-ai/dari-standards) | CC standards framework. Discovery skill with research methodology rules, and validators for CC configuration, documentation, and git practices. |
| [dari-devtools](https://github.com/ww-w-ai/dari-devtools) | Plan-based autonomous PDCA execution orchestrator with validators for Clean Architecture, behavior-driven tests, and OWASP security. |
| [devmd](https://github.com/ww-w-ai/devmd) | 25 markdown spec files that define your entire software project. Scan codebases, verify against source, generate specs. |
| [ai-native-cowork](https://github.com/ww-w-ai/ai-native-cowork) | One collaboration harness for Claude Code and Codex: reviewed sprints, PDCA, session insights, AI-aware commits, and documentation workflows. |
| [super-video-agent](https://github.com/ww-w-ai/super-video-agent) | Turn a PDF, essay, card news or topic into a narrated short where every frame is drawn in code. Voice first, read-out rules for any language, one-scene re-renders. Claude Code and Codex. |
| [ww-w-slide-gen](https://github.com/ww-w-ai/ww-w-slide-gen) | Build presentations as editable HTML slides: one claim per slide, brand tokens, generated art with editable text on top, one self-contained deck.html. Claude Code and Codex. |
| [interior-studio](https://github.com/ww-w-ai/interior-studio) | Turn a floor plan and room photos into a furnished 3D home you can walk through, then change it by talking: numbered surfaces, real product finishes, product links to furniture, one-click photoreal renders. Claude Code and Codex. |

## Releasing

Maintainers: follow [RELEASE.md](RELEASE.md). A release is done only when `scripts/release.py check <plugin> <source-repo> --local` prints `RELEASED`.

## Install a Plugin

```bash
claude plugin install cc-token-saver@ww-w-ai
claude plugin install dari-standards@ww-w-ai
claude plugin install dari-devtools@ww-w-ai
claude plugin install devmd@ww-w-ai
claude plugin install ai-native-cowork@ww-w-ai
claude plugin install super-video-agent@ww-w-ai
claude plugin install ww-w-slide-gen@ww-w-ai
claude plugin install interior-studio@ww-w-ai
```
