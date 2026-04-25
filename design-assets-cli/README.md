# Handoff: Qrush — 02 Banner Splash (variation 02g, VΛ mark)

## Overview
This bundle is the design handoff for the **qrush CLI startup splash** — the screen rendered when a user runs `qrush` in their terminal. It is the chosen direction (variation **02g**) from a six-option exploration: a VΛ chevron mark to the left of the `qrush` wordmark, with a key/value runtime status block, a slash-command quick reference, and a composer footer.

## About the Design Files
The files in this bundle (`Qrush Banner Logo Variations.html` + the `cli/` and `app-banner-logos.jsx` sources) are **design references created in HTML** — interactive prototypes showing the intended look, type, color, and layout. They are **not** production code to copy directly.

The task is to **recreate variation 02g in the target codebase's existing environment** (the qrush CLI itself — likely a Node/TypeScript terminal app using something like Ink, blessed, or hand-rolled ANSI). The HTML mocks render the splash inside a faux macOS terminal frame for presentation; in the real app, only the inner content (logo + table + commands + composer) renders, drawn into the user's actual terminal.

## Fidelity
**High-fidelity.** Colors, typography (mono-family), spacing, and layout are intended to be matched closely. The VΛ glyph is exact: rounded caps, equal stroke weight, no crossbar on the A.

## Screens / Views

### qrush splash (02g · VΛ mark)
- **Name**: `qrush` startup splash
- **Purpose**: First screen the user sees after running `qrush`. Confirms which runtime, model, skills, agents, and MCP servers are loaded; surfaces the top slash commands; drops them into the composer.
- **Layout** (760×500 design canvas, but real terminal will reflow to viewport):
  - Top: `$ qrush` echo line, dim, mono, ~11px equivalent.
  - Two-column header row, ~28px gap:
    - **Left col (~110px wide)**: VΛ mark, SVG/ANSI rendering, blue stroke 11px wide, rounded caps.
    - **Right col (flex)**: wordmark `qrush` (mono, 26px, 700 weight, +1 letter-spacing) + uppercase tagline `A QVANTEL RUNTIME` (mono, 10.5px, +2 letter-spacing, faint) + key/value table.
  - Key/value table (`grid-template-columns: 70px 1fr`, 3px row gap, mono, 11.5px):
    - `model` → `azure · gpt-4o standard`
    - `skills` → `5 baked into image`
    - `agents` → `3 stateless · stateful · specialist`
    - `mcp` → `2 active atlassian, playwright` (value in green)
  - 22px gap, then a 2-column slash-command grid (`/skills`, `/agents`, `/mcp`, `/help`) — command in accent blue, description in dim text.
  - Composer footer: 1px border, 8px radius, prompt `›` in accent blue, placeholder `Type a command, ask a question, or paste a Jira link`, blinking cursor; status row beneath with cwd, top-level commands, green dot, and `azure · gpt-4o · standard`.

### VΛ Mark (the brand element)
- Rounded **V** + chevron **Λ** (no crossbar on the A), drawn as two polylines with identical stroke weight and rounded line caps/joins.
- Equal vertical extent; equal width (~50px each at the 110×70 mark size); ~10px gap between the two glyphs.
- SVG points (at 110×70 viewBox): V = `10,12 30,58 50,12`; Λ = `60,58 80,12 100,58`. Stroke 11, linecap & linejoin both `round`.
- In ANSI/terminal contexts, render with Unicode `V` + `Λ` (U+039B) in the same blue, or with box-drawing diagonals for higher resolution.

## Interactions & Behavior
- **Mount**: render once at startup; do not animate the logo.
- **Cursor**: composer cursor blinks at 1s steps(2) (50% on / 50% off).
- **Composer**: focus on mount; Enter submits; `/<Tab>` cycles slash commands.
- **MCP status row**: live; if a server drops, recolor `2 active` → yellow with the count, and update the trailing list.
- **Resize**: collapse the right-column grid to 1-col under ~80 cols; drop the tagline under ~60 cols; keep the VΛ mark visible until <40 cols, then hide it.

## State Management
- `runtime`: { version, model, skills[], agents[], mcp: { active, total, names[] } } — read once at boot.
- `cwd`: from `process.cwd()`.
- `inputBuffer`: composer text, with cursor position.
- `commandHistory`: persisted across runs (`.qvantel/qrush/history`).

## Design Tokens

```
bg:        #0d0f12     (terminal background — dark)
border:    rgba(255,255,255,0.06)
text:      #dfe2e7     (primary)
dim:       rgba(223,226,231,0.55)   (secondary)
faint:     rgba(223,226,231,0.28)   (tertiary, labels)

qvantel:   #7AA8E5     (VΛ mark + accent on dark bg —
                        a lighter tint of Qvantel's deep navy
                        that stays legible on #0d0f12)
accent:    #5B92FF     (interactive: prompt ›, slash cmds, cursor)
green:     #84C896     (active/ok status)
yellow:    #D9B36C     (warn)
red:       #E37B7B     (error)
cyan:      #6FC9D6     (specialist agents)

font-mono:    ui-monospace, "SF Mono", "Menlo", "Monaco", "JetBrains Mono", monospace
font-text:    -apple-system, "SF Pro Text", "Inter", system-ui, sans-serif
font-display: -apple-system, "SF Pro Display", "Inter", system-ui, sans-serif

stroke-weight (VΛ at 110×70): 11
border-radius (composer): 8px
gap (mark ↔ body): 28px
gap (body row): 22px
```

## Assets
- **VΛ glyph**: drawn inline as SVG; no external asset. See `cli/banner-logos.jsx` → `MBanner_VAMark`.
- **Logos**: no raster assets in the design; everything is SVG or text.

## Files
- `Qrush Banner Logo Variations.html` — the design canvas containing all 6 logo variations. 02g is artboard `va-mark`.
- `app-banner-logos.jsx` — design canvas wiring (which variations live in which artboards).
- `cli/banner-logos.jsx` — the variation components themselves. Implementation reference for **02g** is `MBanner_VAMark`.
- `cli/term-frame.jsx` — the terminal-window chrome used in the prototype. NOT shipped; only for presentation.
- `cli/splash-variations.jsx` — the earlier round of splash explorations, included for context.
- `architecture.md` — **TODO: drop your architecture.md into this folder before zipping.** This README references it as the source of truth for runtime structure, agent contracts, and MCP wiring; the developer should read it first.

## Implementation Notes
1. Read `architecture.md` first.
2. Pick a terminal-rendering library appropriate to the qrush stack (Ink for React-in-terminal, or hand-rolled ANSI if you're already there).
3. Recreate `MBanner_VAMark` as the splash component. Keep the VΛ mark as inline SVG (if your renderer supports it via e.g. terminal-image) or as drawn box-drawing characters at higher resolution.
4. Wire the runtime state (model, skills, agents, mcp) from the actual qrush boot path — do not hardcode `"5 baked into image"` etc.
5. Match the color tokens above. Treat `#7AA8E5` as the qvantel-brand stroke; treat `#5B92FF` as the interactive accent.
6. The frame chrome (red/yellow/green dots, title bar) is presentation-only — drop it.
