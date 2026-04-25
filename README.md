# qrush

> Qvantel runtime CLI — one Docker image, one `qrush` command, drops Qvantel skills, agents, and MCP servers into Claude Code or GitHub Copilot.

Variation **02g · VΛ Mark** from the design bundle. Status: **Sprint 1 (v0.1.0)**.

```
$ qrush
                                                                            
╲       ╱      Λ            ██████╗ ██████╗ ██╗   ██╗███████╗██╗  ██╗
 ╲     ╱      ╱ ╲          ██╔═══██╗██╔══██╗██║   ██║██╔════╝██║  ██║
  ╲   ╱      ╱   ╲         ██║   ██║██████╔╝██║   ██║███████╗███████║
   ╲ ╱      ╱     ╲        ██║   ██║██╔══██╗██║   ██║╚════██║██╔══██║
    V      ╱       ╲       ╚██████╔╝██║  ██║╚██████╔╝███████║██║  ██║
                            ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝
                       A   Q V A N T E L   R U N T I M E
                       Qvantel Agent Runtime · v0.1.0

                       model    azure · gpt-4o standard
                       skills   6 baked into image
                       agents   4 stateless · stateful · specialist
                       mcp      3 registered

  /skills  push skills to project        /agents  list and add agents
  /mcp     manage MCP servers            /help    full command reference
```

## Install

```bash
docker pull ghcr.io/qvpratham/qrush:0.1.0
docker run --rm ghcr.io/qvpratham/qrush:0.1.0 setup
exec $SHELL                       # pick up the new wrapper function
qrush --version                   # qrush 0.1.0
```

`qrush setup` writes a delimited block (`# >>> qrush >>>` ... `# <<< qrush <<<`) into `~/.bashrc`, `~/.zshrc`, or `~/.config/fish/config.fish`. Re-running replaces it in place.

## What you get in v0.1.0

**6 skills** — `code-review`, `pr-description`, `ticket-review`, `adr-writing`, `commit-message`, `api-design`.
**4 agents** — `ticket-reviewer`, `code-reviewer`, `standup`, `release-notes`.
**3 MCP servers** — `filesystem`, `git`, `fetch` (open-source).

Every surface dispatches identically through both interactive (`/skills list`) and scriptable (`qrush skills list`) entry points.

## Common flows

```bash
# Browse the catalogue
qrush skills list                          # 6 entries with descriptions
qrush agents list                          # 4 entries
qrush mcp list                             # 3 servers + their commands

# Read before installing
qrush skills open code-review              # renders the markdown body

# Install into the active project (default: project + claude)
qrush skills add code-review               # → ./.claude/skills/code-review/SKILL.md
qrush agents add ticket-reviewer           # → ./.claude/agents/ticket-reviewer.md

# Install globally for Copilot
qrush skills add code-review --scope global --harness copilot
# → ~/.qvantel/copilot/instructions/code-review.instructions.md
# (Copilot global needs one manual setting — qrush prints the snippet.)

# Wire up an MCP server
qrush mcp serve filesystem                 # merges into ./.mcp.json without
                                           # touching pre-existing entries

# Fully interactive: launch the splash + REPL
qrush
> /skills add code-review
> /mcp serve git
> /exit
```

`qrush <something>` skips the splash and returns the result of the subcommand. Bare `qrush` opens the splash and the prompt-toolkit REPL.

## Where files land (sprint doc §9)

| Kind   | Scope   | Harness  | Path                                                          |
| ------ | ------- | -------- | ------------------------------------------------------------- |
| skill  | project | claude   | `<cwd>/.claude/skills/<name>/SKILL.md`                        |
| skill  | project | copilot  | `<cwd>/.github/instructions/<name>.instructions.md`           |
| skill  | global  | claude   | `~/.claude/skills/<name>/SKILL.md`                            |
| skill  | global  | copilot  | `~/.qvantel/copilot/instructions/<name>.instructions.md` *    |
| agent  | project | claude   | `<cwd>/.claude/agents/<name>.md`                              |
| agent  | project | copilot  | `<cwd>/.github/instructions/agent-<name>.instructions.md`     |
| agent  | global  | claude   | `~/.claude/agents/<name>.md`                                  |
| agent  | global  | copilot  | `~/.qvantel/copilot/instructions/agent-<name>.instructions.md` * |
| mcp    | project | claude   | `<cwd>/.mcp.json` (merged into `mcpServers`)                  |
| mcp    | project | copilot  | `<cwd>/.vscode/mcp.json` (merged into `servers`)              |
| mcp    | global  | claude   | `~/.claude.json` (merged into `mcpServers`)                   |
| mcp    | global  | copilot  | `~/.qvantel/copilot/mcp.json` *                               |

\* Copilot global writes also print a one-line snippet to wire the file into VS Code's `github.copilot.chat.codeGeneration.instructions`. The clean fix lives in Sprint 2.

## Smoke test (acceptance criteria, sprint doc §11)

```bash
docker pull ghcr.io/qvpratham/qrush:0.1.0
docker run --rm ghcr.io/qvpratham/qrush:0.1.0 --version          # qrush 0.1.0
docker run --rm ghcr.io/qvpratham/qrush:0.1.0 setup              # appends shell fn
exec $SHELL

qrush                                                            # splash renders
# in REPL:
/skills list                                                     # 6 skills
/skills open code-review                                         # body renders
/skills add code-review                                          # picker → write
/agents list                                                     # 4 agents
/mcp list                                                        # 3 servers
/mcp serve filesystem                                            # picker → merge
/exit

ls ~/.claude/skills/code-review/SKILL.md                         # exists on host
cat ~/.claude.json | jq '.mcpServers | keys'                     # filesystem present
```

Re-running `qrush` after exit shows the same skills + MCP entries — volume mounts persist across runs.

## Local development

```bash
uv sync                                    # install runtime + dev deps
uv run qrush --version                     # qrush 0.1.0
uv run python -m qrush.ui.splash           # preview the splash
uv run pytest -q                           # 106 tests, ~1s
uv run ruff check . && uv run pyright      # quality floor
```

Editing `content/skills/*.md` updates the splash count on the next run — no code change required.

## Troubleshooting

- **`qrush` hangs immediately** — Docker daemon isn't running. Start Docker Desktop.
- **`Permission denied: ~/.claude/...`** — the wrapper's `-v $HOME/.claude:/host-claude` mount couldn't access it. Confirm `~/.claude/` exists and is owned by you.
- **VS Code doesn't see a globally-installed Copilot skill** — the global Copilot path is documented but manual in v0.1.0; check the snippet `qrush` printed on install.
- **Splash glyphs render as `?`** — your terminal codepage isn't UTF-8. Inside Git Bash on Windows, `chcp 65001` flips the console; the Linux container is always UTF-8.

## What's next (Sprint 2 preview)

Versioned skills + lockfile, archetype detection (suggest skills based on `pyproject.toml` / `package.json` / `pom.xml` etc. in the workspace), and a clean fix for Copilot global scope. None of those break Sprint 1's surfaces.
