// splash-variations.jsx — 6 splash treatments for qrush.
// Same color tokens & TermFrame as v2-minimal. Original work for Qvantel's Qrush CLI.

const sv = {
  bg: '#0d0f12',
  border: 'rgba(255,255,255,0.06)',
  text: '#dfe2e7',
  dim: 'rgba(223,226,231,0.55)',
  faint: 'rgba(223,226,231,0.28)',
  accent: '#5B92FF',
  green: '#84C896',
  red: '#E37B7B',
  yellow: '#D9B36C',
  cyan: '#6FC9D6',
};

// shared composer footer (same vocabulary as v2-minimal)
function SVComposer({ placeholder = 'Type a command, ask a question, or paste a Jira link', tight }) {
  return (
    <div style={{
      border: `1px solid ${sv.border}`,
      borderRadius: 8,
      background: 'rgba(255,255,255,0.02)',
      padding: tight ? '8px 12px' : '10px 12px',
      fontFamily: 'var(--font-mono)',
    }}>
      <div style={{ display: 'flex', gap: 8, alignItems: 'center', fontSize: 12 }}>
        <span style={{ color: sv.accent, fontWeight: 700 }}>›</span>
        <span style={{ color: sv.faint }}>{placeholder}</span>
        <Cursor color={sv.accent} w={7} h={13} />
      </div>
      <div style={{
        marginTop: 8, paddingTop: 8,
        borderTop: `1px solid ${sv.border}`,
        display: 'flex', alignItems: 'center', gap: 12,
        fontSize: 10.5, color: sv.faint,
      }}>
        <span style={{ color: sv.dim }}>~/qvantel-billing</span>
        <span>│</span>
        <span style={{ color: sv.dim }}>/skills /agents /mcp /run /help</span>
        <span style={{ flex: 1 }} />
        <span style={{ color: sv.green }}>●</span>
        <span style={{ color: sv.dim }}>azure · gpt-4o <span style={{ opacity: 0.6 }}>· standard</span></span>
      </div>
    </div>
  );
}

// ═══════════════════════════════════════════════════════
// 01 · BLOCK — current baseline, large pixel logo
// ═══════════════════════════════════════════════════════

function MSplashBlock() {
  return (
    <TermFrame bg={sv.bg} border={sv.border} textColor={sv.text} title="qrush" lineHeight={1.65}>
      <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
        <div style={{ marginBottom: 4 }}>
          <span style={{ color: sv.faint, fontFamily: 'var(--font-mono)', fontSize: 11 }}>$ qrush</span>
        </div>
        <pre style={{
          margin: 0, color: sv.accent,
          fontFamily: 'var(--font-mono)', fontSize: 10.5,
          lineHeight: 1.05, fontWeight: 700,
        }}>
{`  ██████  ██████  ██    ██ ███████ ██   ██
 ██    ██ ██   ██ ██    ██ ██      ██   ██
 ██    ██ ██████  ██    ██ ███████ ███████
 ██ ▄▄ ██ ██   ██ ██    ██      ██ ██   ██
  ██████  ██   ██  ██████  ███████ ██   ██
     ▀▀`}
        </pre>
        <div style={{ marginTop: 14, fontSize: 12 }}>
          <span style={{ color: sv.text, fontWeight: 600 }}>Qvantel Agent Runtime</span>
          <span style={{ color: sv.faint }}> · </span>
          <span style={{ color: sv.dim }}>v1.0.0</span>
        </div>
        <div style={{ color: sv.dim, fontSize: 11.8, marginTop: 4 }}>
          <span>Model: </span><span style={{ color: sv.text }}>Azure OpenAI gpt-4o</span>
          <span style={{ color: sv.faint }}> · </span>Skills: <span style={{ color: sv.text }}>5</span>
          <span style={{ color: sv.faint }}> · </span>Agents: <span style={{ color: sv.text }}>3</span>
          <span style={{ color: sv.faint }}> · </span>MCP: <span style={{ color: sv.green }}>2 active</span>
        </div>
        <div style={{
          marginTop: 18,
          borderTop: `1px solid ${sv.border}`, borderBottom: `1px solid ${sv.border}`,
          padding: '10px 0',
          display: 'grid', gridTemplateColumns: '90px 1fr', rowGap: 4, columnGap: 14,
          fontSize: 11.8,
        }}>
          {[
            ['/skills', 'List and push skills to your project'],
            ['/agents', 'List and run agents'],
            ['/mcp',    'Manage MCP servers'],
            ['/help',   'Full command reference'],
          ].map(([k, d], i) => (
            <React.Fragment key={i}>
              <span style={{ color: sv.faint, fontFamily: 'var(--font-mono)' }}>{k}</span>
              <span style={{ color: sv.dim }}>{d}</span>
            </React.Fragment>
          ))}
        </div>
        <div style={{ flex: 1 }} />
        <SVComposer />
      </div>
    </TermFrame>
  );
}

// ═══════════════════════════════════════════════════════
// 02 · BANNER — single big ASCII Q + strapline beside, runtime as 2-col table
// ═══════════════════════════════════════════════════════

function MSplashBanner() {
  return (
    <TermFrame bg={sv.bg} border={sv.border} textColor={sv.text} title="qrush" lineHeight={1.65}>
      <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
        <div style={{ marginBottom: 4 }}>
          <span style={{ color: sv.faint, fontFamily: 'var(--font-mono)', fontSize: 11 }}>$ qrush</span>
        </div>

        <div style={{ display: 'flex', gap: 28, alignItems: 'flex-start', marginTop: 6 }}>
          <pre style={{
            margin: 0, color: sv.accent,
            fontFamily: 'var(--font-mono)', fontSize: 11,
            lineHeight: 1.05, fontWeight: 700,
          }}>
{`  ▄▄▄▄▄▄
 █      █
 █  ▄▄  █
 █  ██  █
 █▄▄▄█▄▄█
       ▀█`}
          </pre>
          <div style={{ paddingTop: 4, flex: 1 }}>
            <div style={{ fontFamily: 'var(--font-mono)', color: sv.text, fontSize: 22, fontWeight: 700, letterSpacing: 1, lineHeight: 1 }}>
              qrush
            </div>
            <div style={{ color: sv.dim, fontSize: 11.8, marginTop: 6 }}>
              Qvantel Agent Runtime · <span style={{ color: sv.faint }}>v1.0.0</span>
            </div>
            <div style={{
              marginTop: 14,
              display: 'grid', gridTemplateColumns: '70px 1fr',
              rowGap: 3, columnGap: 12, fontSize: 11.5,
              fontFamily: 'var(--font-mono)',
            }}>
              <span style={{ color: sv.faint }}>model</span>
              <span style={{ color: sv.text }}>azure · gpt-4o <span style={{ color: sv.faint }}>standard</span></span>
              <span style={{ color: sv.faint }}>skills</span>
              <span style={{ color: sv.text }}>5 <span style={{ color: sv.faint }}>baked into image</span></span>
              <span style={{ color: sv.faint }}>agents</span>
              <span style={{ color: sv.text }}>3 <span style={{ color: sv.faint }}>stateless · stateful · specialist</span></span>
              <span style={{ color: sv.faint }}>mcp</span>
              <span style={{ color: sv.green }}>2 active <span style={{ color: sv.faint }}>atlassian, playwright</span></span>
            </div>
          </div>
        </div>

        <div style={{
          marginTop: 22,
          display: 'grid', gridTemplateColumns: '1fr 1fr', columnGap: 24, rowGap: 6,
          fontSize: 11.8,
        }}>
          {[
            ['/skills', 'push skills to project'],
            ['/agents', 'list and run agents'],
            ['/mcp',    'manage MCP servers'],
            ['/help',   'full command reference'],
          ].map(([k, d], i) => (
            <div key={i} style={{ display: 'flex', gap: 12 }}>
              <span style={{ color: sv.accent, fontFamily: 'var(--font-mono)', width: 64 }}>{k}</span>
              <span style={{ color: sv.dim }}>{d}</span>
            </div>
          ))}
        </div>

        <div style={{ flex: 1 }} />
        <SVComposer />
      </div>
    </TermFrame>
  );
}

// ═══════════════════════════════════════════════════════
// 03 · BOOT — sysadmin-style boot log, no big logo
// ═══════════════════════════════════════════════════════

function MSplashBoot() {
  const lines = [
    { t: 'ok',   label: 'runtime',   d: 'qrush v1.0.0 · image 312MB · sha 9b5e7b3' },
    { t: 'ok',   label: 'shell',     d: 'zsh · function loaded · cwd ~/qvantel-billing' },
    { t: 'ok',   label: 'model',     d: 'azure · gpt-4o · standard · endpoint resolved' },
    { t: 'ok',   label: 'skills',    d: '5 loaded · code-review · ticket-review · api-design · …' },
    { t: 'ok',   label: 'agents',    d: '3 declared · ticket-reviewer · standup · rfp-agent' },
    { t: 'ok',   label: 'mcp',       d: '2/3 servers up · atlassian:3000 · playwright:3001' },
    { t: 'warn', label: 'mcp',       d: 'custom server offline · /mcp serve custom to start' },
    { t: 'ok',   label: 'memory',    d: '.qvantel/memory/ · 4 sessions across 2 agents' },
  ];
  const tag = (t) => t === 'ok' ? sv.green : t === 'warn' ? sv.yellow : sv.red;
  const sym = (t) => t === 'ok' ? '✓' : t === 'warn' ? '!' : '✗';
  return (
    <TermFrame bg={sv.bg} border={sv.border} textColor={sv.text} title="qrush · boot" lineHeight={1.7}>
      <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
        <div style={{
          fontFamily: 'var(--font-mono)', fontSize: 11.5,
          color: sv.dim, marginBottom: 12, display: 'flex', gap: 10, alignItems: 'baseline',
        }}>
          <span style={{ color: sv.accent, fontWeight: 700, letterSpacing: 0.4 }}>qrush</span>
          <span style={{ color: sv.faint }}>—</span>
          <span style={{ color: sv.dim }}>booting agent runtime</span>
          <span style={{ flex: 1 }} />
          <span style={{ color: sv.faint }}>v1.0.0 · pid 1</span>
        </div>

        <div className="qrush-stream" style={{
          display: 'grid', gap: 4, fontFamily: 'var(--font-mono)', fontSize: 11.8,
        }}>
          {lines.map((l, i) => (
            <div key={i} style={{ display: 'grid', gridTemplateColumns: '60px 90px 1fr', gap: 10 }}>
              <span style={{ color: tag(l.t), textAlign: 'left' }}>
                [ <span style={{ color: tag(l.t) }}>{sym(l.t)}</span> <span style={{ color: tag(l.t) }}>{l.t}</span> ]
              </span>
              <span style={{ color: sv.text }}>{l.label}</span>
              <span style={{ color: sv.dim }}>{l.d}</span>
            </div>
          ))}
          <div style={{ color: sv.faint, marginTop: 8 }}>
            ──────────────────────────────────────────────────────────────────
          </div>
          <div style={{ color: sv.text }}>
            ready · <span style={{ color: sv.faint }}>type</span> <span style={{ color: sv.accent }}>/help</span> <span style={{ color: sv.faint }}>or paste a Jira link to begin</span>
          </div>
        </div>

        <div style={{ flex: 1 }} />
        <SVComposer placeholder="ready · type /help or describe a task" tight />
      </div>
    </TermFrame>
  );
}

// ═══════════════════════════════════════════════════════
// 04 · CARD — minimalist monogram, sparse, command palette in 2 cols
// ═══════════════════════════════════════════════════════

function MSplashCard() {
  return (
    <TermFrame bg={sv.bg} border={sv.border} textColor={sv.text} title="qrush" lineHeight={1.65}>
      <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
        <div style={{ display: 'flex', gap: 24, alignItems: 'flex-end', marginTop: 8 }}>
          <div style={{
            width: 96, height: 96, borderRadius: 14,
            border: `1px solid ${sv.accent}`,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            background: 'rgba(91,146,255,0.06)',
          }}>
            <span style={{
              fontFamily: 'var(--font-mono)',
              fontSize: 56, fontWeight: 700,
              color: sv.accent, lineHeight: 1, marginTop: 4,
            }}>q</span>
          </div>
          <div style={{ paddingBottom: 6 }}>
            <div style={{ fontSize: 22, fontWeight: 600, color: sv.text, letterSpacing: -0.3 }}>qrush</div>
            <div style={{ color: sv.dim, fontSize: 12, marginTop: 4 }}>Qvantel Agent Runtime · v1.0.0</div>
            <div style={{ color: sv.faint, fontSize: 11, marginTop: 8, fontFamily: 'var(--font-mono)' }}>
              azure · gpt-4o · 5 skills · 3 agents · <span style={{ color: sv.green }}>2 mcp</span>
            </div>
          </div>
        </div>

        <div style={{
          marginTop: 24,
          display: 'grid', gridTemplateColumns: '1fr 1fr',
          columnGap: 32, rowGap: 6, fontSize: 11.8,
        }}>
          {[
            ['/skills',  'push skills to project'],
            ['/agents',  'run an agent session'],
            ['/mcp',     'serve MCP to Copilot'],
            ['/model',   'switch capability tier'],
            ['/run',     'run by name'],
            ['/help',    'full reference'],
          ].map(([k, d], i) => (
            <div key={i} style={{
              display: 'flex', gap: 12,
              borderBottom: `1px dashed ${sv.border}`,
              padding: '6px 0',
            }}>
              <span style={{ color: sv.accent, fontFamily: 'var(--font-mono)', width: 72 }}>{k}</span>
              <span style={{ color: sv.dim }}>{d}</span>
            </div>
          ))}
        </div>

        <div style={{ flex: 1 }} />
        <SVComposer />
      </div>
    </TermFrame>
  );
}

// ═══════════════════════════════════════════════════════
// 05 · DASHBOARD — ops-console feel, status pills + dotted rules
// ═══════════════════════════════════════════════════════

function MSplashDashboard() {
  const Pill = ({ label, value, color = sv.text, sub }) => (
    <div style={{
      border: `1px solid ${sv.border}`,
      padding: '8px 12px',
      display: 'flex', flexDirection: 'column', gap: 2,
      flex: 1,
    }}>
      <div style={{ color: sv.faint, fontSize: 10, fontFamily: 'var(--font-mono)', textTransform: 'uppercase', letterSpacing: 0.6 }}>{label}</div>
      <div style={{ color, fontFamily: 'var(--font-mono)', fontSize: 14, fontWeight: 600 }}>{value}</div>
      <div style={{ color: sv.faint, fontSize: 10.5 }}>{sub}</div>
    </div>
  );
  const dot = '· · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · · ·';
  return (
    <TermFrame bg={sv.bg} border={sv.border} textColor={sv.text} title="qrush · console" lineHeight={1.65}>
      <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: 12, marginBottom: 10 }}>
          <span style={{ color: sv.accent, fontWeight: 700, fontFamily: 'var(--font-mono)', letterSpacing: 0.8, fontSize: 14 }}>qrush</span>
          <span style={{ color: sv.faint, fontSize: 11 }}>Qvantel Agent Runtime · v1.0.0</span>
          <span style={{ flex: 1 }} />
          <span style={{ color: sv.green, fontFamily: 'var(--font-mono)', fontSize: 11 }}>● ready</span>
        </div>
        <div style={{ color: sv.faint, fontFamily: 'var(--font-mono)', fontSize: 10, overflow: 'hidden', whiteSpace: 'nowrap' }}>{dot}</div>

        <div style={{ display: 'flex', gap: 10, marginTop: 14 }}>
          <Pill label="model"  value="gpt-4o"   sub="azure · standard" color={sv.text} />
          <Pill label="skills" value="5"        sub="baked · pushable" color={sv.text} />
          <Pill label="agents" value="3"        sub="stateless · stateful · specialist" color={sv.text} />
          <Pill label="mcp"    value="2 / 3"    sub="atlassian, playwright" color={sv.green} />
        </div>

        <div style={{ marginTop: 16 }}>
          <div style={{ color: sv.faint, fontSize: 10, fontFamily: 'var(--font-mono)', textTransform: 'uppercase', letterSpacing: 0.6, marginBottom: 8 }}>
            quick actions
          </div>
          <div style={{
            display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)',
            gap: 8, fontSize: 11.5, fontFamily: 'var(--font-mono)',
          }}>
            {[
              ['/skills', 'push'],
              ['/agents', 'run'],
              ['/mcp',    'serve'],
              ['/help',   'reference'],
            ].map(([k, d], i) => (
              <div key={i} style={{
                border: `1px solid ${sv.border}`,
                padding: '8px 10px',
                display: 'flex', flexDirection: 'column', gap: 2,
              }}>
                <span style={{ color: sv.accent }}>{k}</span>
                <span style={{ color: sv.dim, fontSize: 10.5 }}>{d}</span>
              </div>
            ))}
          </div>
        </div>

        <div style={{ flex: 1 }} />
        <SVComposer placeholder="ask anything · paste a Jira link · /run <agent>" tight />
      </div>
    </TermFrame>
  );
}

// ═══════════════════════════════════════════════════════
// 06 · MONO — single-glyph monogram + recent sessions stack
// ═══════════════════════════════════════════════════════

function MSplashMono() {
  const recent = [
    { agent: 'standup',         t: '2h ago',  d: 'standup · Fri 25 Apr · 3 sessions',     state: 'stateful' },
    { agent: 'ticket-reviewer', t: '4h ago',  d: 'PROJ-423 — OAuth2 migration summary',   state: 'stateless' },
    { agent: 'rfp-agent',       t: 'Thu',     d: 'TelcoNorth Q3 · paused on §4 (HITL)',   state: 'specialist' },
  ];
  const stateColor = (s) => s === 'specialist' ? sv.cyan : s === 'stateful' ? sv.accent : sv.faint;
  return (
    <TermFrame bg={sv.bg} border={sv.border} textColor={sv.text} title="qrush" lineHeight={1.65}>
      <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
        <div style={{ display: 'flex', gap: 28, alignItems: 'stretch', flex: 1 }}>
          {/* left: monogram + identity */}
          <div style={{ width: 220, display: 'flex', flexDirection: 'column' }}>
            <div style={{
              fontFamily: 'var(--font-mono)',
              color: sv.accent,
              fontSize: 120, fontWeight: 700,
              lineHeight: 0.9, letterSpacing: -4,
              marginTop: 4,
            }}>q</div>
            <div style={{ color: sv.text, fontWeight: 600, fontSize: 13, marginTop: 8 }}>Qvantel Agent Runtime</div>
            <div style={{ color: sv.dim, fontSize: 11.5, marginTop: 2 }}>v1.0.0 · azure · gpt-4o</div>
            <div style={{ color: sv.faint, fontSize: 11, marginTop: 14, fontFamily: 'var(--font-mono)' }}>
              5 skills · 3 agents · <span style={{ color: sv.green }}>2 mcp</span>
            </div>
          </div>

          {/* right: recent + commands */}
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: 14 }}>
            <div>
              <div style={{ color: sv.faint, fontSize: 10, fontFamily: 'var(--font-mono)', textTransform: 'uppercase', letterSpacing: 0.6, marginBottom: 8 }}>
                recent
              </div>
              <div style={{ display: 'grid', gap: 6, fontSize: 11.5 }}>
                {recent.map((r, i) => (
                  <div key={i} style={{
                    display: 'grid', gridTemplateColumns: '130px 70px 1fr',
                    gap: 10, padding: '6px 0',
                    borderBottom: `1px solid ${sv.border}`,
                    fontFamily: 'var(--font-mono)',
                  }}>
                    <span style={{ color: sv.text }}>{r.agent}</span>
                    <span style={{ color: stateColor(r.state), fontSize: 10.5 }}>{r.state}</span>
                    <span style={{ color: sv.dim, display: 'flex', gap: 8 }}>
                      <span style={{ flex: 1 }}>{r.d}</span>
                      <span style={{ color: sv.faint }}>{r.t}</span>
                    </span>
                  </div>
                ))}
              </div>
            </div>

            <div>
              <div style={{ color: sv.faint, fontSize: 10, fontFamily: 'var(--font-mono)', textTransform: 'uppercase', letterSpacing: 0.6, marginBottom: 6 }}>
                commands
              </div>
              <div style={{ fontSize: 11.5, fontFamily: 'var(--font-mono)', color: sv.dim, lineHeight: 1.8 }}>
                <span style={{ color: sv.accent }}>/skills</span>{' '}
                <span style={{ color: sv.accent }}>/agents</span>{' '}
                <span style={{ color: sv.accent }}>/mcp</span>{' '}
                <span style={{ color: sv.accent }}>/run</span>{' '}
                <span style={{ color: sv.accent }}>/model</span>{' '}
                <span style={{ color: sv.accent }}>/help</span>
              </div>
            </div>
          </div>
        </div>

        <SVComposer placeholder="resume a session, run an agent, or ask a question" tight />
      </div>
    </TermFrame>
  );
}

Object.assign(window, {
  MSplashBlock, MSplashBanner, MSplashBoot,
  MSplashCard, MSplashDashboard, MSplashMono,
});
