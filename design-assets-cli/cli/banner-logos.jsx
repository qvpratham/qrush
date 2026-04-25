// banner-logos.jsx — 6 logo treatments for the 02 Banner splash.
// Each takes the same banner layout (logo + strapline + key/value table + commands + composer)
// and swaps only the logo/wordmark, riffing on Qvantel's chevron-letter brand DNA.
//
// Brand cue: Qvantel wordmark uses lowercase letters with an angled "v" (and "a")
// drawn as a sharp chevron / triangle. We treat that chevron as the recurring motif.

const bl = {
  bg: '#0d0f12',
  border: 'rgba(255,255,255,0.06)',
  text: '#dfe2e7',
  dim: 'rgba(223,226,231,0.55)',
  faint: 'rgba(223,226,231,0.28)',
  accent: '#5B92FF',
  // a closer match to Qvantel's deep-navy, but on dark bg we use a lighter
  // tint so it still reads as "qvantel blue" without being muddy:
  qvantel: '#7AA8E5',
  green: '#84C896',
  yellow: '#D9B36C',
  cyan: '#6FC9D6',
};

// shared composer (same as splash-variations)
function BLComposer({ placeholder = 'Type a command, ask a question, or paste a Jira link', tight }) {
  return (
    <div style={{
      border: `1px solid ${bl.border}`,
      borderRadius: 8,
      background: 'rgba(255,255,255,0.02)',
      padding: tight ? '8px 12px' : '10px 12px',
      fontFamily: 'var(--font-mono)',
    }}>
      <div style={{ display: 'flex', gap: 8, alignItems: 'center', fontSize: 12 }}>
        <span style={{ color: bl.accent, fontWeight: 700 }}>›</span>
        <span style={{ color: bl.faint }}>{placeholder}</span>
        <Cursor color={bl.accent} w={7} h={13} />
      </div>
      <div style={{
        marginTop: 8, paddingTop: 8,
        borderTop: `1px solid ${bl.border}`,
        display: 'flex', alignItems: 'center', gap: 12,
        fontSize: 10.5, color: bl.faint,
      }}>
        <span style={{ color: bl.dim }}>~/qvantel-billing</span>
        <span>│</span>
        <span style={{ color: bl.dim }}>/skills /agents /mcp /run /help</span>
        <span style={{ flex: 1 }} />
        <span style={{ color: bl.green }}>●</span>
        <span style={{ color: bl.dim }}>azure · gpt-4o <span style={{ opacity: 0.6 }}>· standard</span></span>
      </div>
    </div>
  );
}

// shared right-column body content (strapline + key/value + command grid)
function BLBannerBody({ wordmark, sub = 'Qvantel Agent Runtime' }) {
  return (
    <>
      <div style={{ paddingTop: 4, flex: 1 }}>
        {wordmark}
        <div style={{ color: bl.dim, fontSize: 11.8, marginTop: 6 }}>
          {sub} · <span style={{ color: bl.faint }}>v1.0.0</span>
        </div>
        <div style={{
          marginTop: 14,
          display: 'grid', gridTemplateColumns: '70px 1fr',
          rowGap: 3, columnGap: 12, fontSize: 11.5,
          fontFamily: 'var(--font-mono)',
        }}>
          <span style={{ color: bl.faint }}>model</span>
          <span style={{ color: bl.text }}>azure · gpt-4o <span style={{ color: bl.faint }}>standard</span></span>
          <span style={{ color: bl.faint }}>skills</span>
          <span style={{ color: bl.text }}>5 <span style={{ color: bl.faint }}>baked into image</span></span>
          <span style={{ color: bl.faint }}>agents</span>
          <span style={{ color: bl.text }}>3 <span style={{ color: bl.faint }}>stateless · stateful · specialist</span></span>
          <span style={{ color: bl.faint }}>mcp</span>
          <span style={{ color: bl.green }}>2 active <span style={{ color: bl.faint }}>atlassian, playwright</span></span>
        </div>
      </div>
    </>
  );
}

function BLCommandGrid() {
  return (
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
          <span style={{ color: bl.accent, fontFamily: 'var(--font-mono)', width: 64 }}>{k}</span>
          <span style={{ color: bl.dim }}>{d}</span>
        </div>
      ))}
    </div>
  );
}

// ───────────────────────────────────────────────────────────
// LOGO BLOCKS
// Each is a left-side mark + right-side wordmark, returned as
// a (mark, wordmarkNode) pair for the banner shell.
// ───────────────────────────────────────────────────────────

// shell wraps the banner: top "$ qrush" prompt, two-col mark/body, command grid, composer
function BLShell({ mark, wordmark, title = 'qrush' }) {
  return (
    <TermFrame bg={bl.bg} border={bl.border} textColor={bl.text} title={title} lineHeight={1.65}>
      <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
        <div style={{ marginBottom: 4 }}>
          <span style={{ color: bl.faint, fontFamily: 'var(--font-mono)', fontSize: 11 }}>$ qrush</span>
        </div>

        <div style={{ display: 'flex', gap: 28, alignItems: 'flex-start', marginTop: 6 }}>
          {mark}
          <BLBannerBody wordmark={wordmark} />
        </div>

        <BLCommandGrid />
        <div style={{ flex: 1 }} />
        <BLComposer />
      </div>
    </TermFrame>
  );
}

// ═══════════════════════════════════════════════════════
// 02a · CHEVRON-Q — pixel Q with the angled chevron tail
// (the tail is drawn with the same upward chevron Qvantel uses for "v")
// ═══════════════════════════════════════════════════════
function MBanner_ChevronQ() {
  const mark = (
    <div style={{ width: 96, position: 'relative', flexShrink: 0 }}>
      <pre style={{
        margin: 0, color: bl.qvantel,
        fontFamily: 'var(--font-mono)', fontSize: 11,
        lineHeight: 1.05, fontWeight: 700,
      }}>
{`  ▄▄▄▄▄▄
 █      █
 █      █
 █      █
 █▄▄▄▄▄▄█
       ╲╱`}
      </pre>
    </div>
  );
  const wordmark = (
    <div style={{
      fontFamily: 'var(--font-mono)', color: bl.text,
      fontSize: 22, fontWeight: 700, letterSpacing: 1, lineHeight: 1,
    }}>qrush</div>
  );
  return <BLShell mark={mark} wordmark={wordmark} />;
}

// ═══════════════════════════════════════════════════════
// 02b · WORDMARK — full lowercase "qrush" rendered in the
// Qvantel chevron geometry (the "u" sits between two angled stems,
// echoing the chevron-v in qvantel)
// No left mark — wordmark IS the logo, large.
// ═══════════════════════════════════════════════════════
function MBanner_Wordmark() {
  // SVG wordmark — geometric lowercase, with chevron-shaped accent over "u"
  const wordmarkBig = (
    <svg viewBox="0 0 240 64" width="240" height="64" style={{ display: 'block' }}>
      <g fill="none" stroke={bl.qvantel} strokeWidth="5" strokeLinecap="round" strokeLinejoin="round">
        {/* q — circle + descender */}
        <circle cx="22" cy="32" r="16" />
        <line x1="38" y1="32" x2="38" y2="56" />
        {/* r */}
        <line x1="56" y1="20" x2="56" y2="48" />
        <path d="M 56 28 Q 60 20 70 20" />
        {/* u — with chevron accent above (the qvantel "v" cue) */}
        <path d="M 80 20 V 40 Q 80 48 90 48 Q 100 48 100 40 V 20" />
        <polyline points="80,12 90,4 100,12" stroke={bl.qvantel} fill="none" strokeWidth="3.5" />
        {/* s */}
        <path d="M 130 24 Q 130 20 122 20 Q 112 20 112 26 Q 112 32 122 34 Q 132 36 132 42 Q 132 48 122 48 Q 112 48 112 44" />
        {/* h */}
        <line x1="146" y1="8" x2="146" y2="48" />
        <path d="M 146 28 Q 150 20 160 20 Q 168 20 168 28 V 48" />
      </g>
    </svg>
  );

  // for this variation, use a wider single-column layout: wordmark across top,
  // body below. We can't use the standard BLShell, so build inline.
  return (
    <TermFrame bg={bl.bg} border={bl.border} textColor={bl.text} title="qrush" lineHeight={1.65}>
      <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
        <div style={{ marginBottom: 4 }}>
          <span style={{ color: bl.faint, fontFamily: 'var(--font-mono)', fontSize: 11 }}>$ qrush</span>
        </div>

        <div style={{ marginTop: 8, marginBottom: 4 }}>
          {wordmarkBig}
        </div>
        <div style={{ color: bl.dim, fontSize: 11.8, marginTop: 2 }}>
          Qvantel Agent Runtime · <span style={{ color: bl.faint }}>v1.0.0</span>
        </div>

        <div style={{
          marginTop: 18,
          display: 'grid', gridTemplateColumns: '70px 1fr 70px 1fr',
          rowGap: 3, columnGap: 14, fontSize: 11.5,
          fontFamily: 'var(--font-mono)',
        }}>
          <span style={{ color: bl.faint }}>model</span>
          <span style={{ color: bl.text }}>azure · gpt-4o <span style={{ color: bl.faint }}>standard</span></span>
          <span style={{ color: bl.faint }}>agents</span>
          <span style={{ color: bl.text }}>3 <span style={{ color: bl.faint }}>stateless · stateful · specialist</span></span>
          <span style={{ color: bl.faint }}>skills</span>
          <span style={{ color: bl.text }}>5 <span style={{ color: bl.faint }}>baked into image</span></span>
          <span style={{ color: bl.faint }}>mcp</span>
          <span style={{ color: bl.green }}>2 active <span style={{ color: bl.faint }}>atlassian, playwright</span></span>
        </div>

        <BLCommandGrid />
        <div style={{ flex: 1 }} />
        <BLComposer />
      </div>
    </TermFrame>
  );
}

// ═══════════════════════════════════════════════════════
// 02c · CHEVRON-MARK — circle with a chevron slash (the qvantel "v"
// fashioned as a brand mark on its own) + clean typeset "qrush"
// ═══════════════════════════════════════════════════════
function MBanner_ChevronMark() {
  const mark = (
    <div style={{ width: 88, height: 88, flexShrink: 0, position: 'relative' }}>
      <svg viewBox="0 0 88 88" width="88" height="88">
        <circle cx="44" cy="44" r="40" fill="none" stroke={bl.qvantel} strokeWidth="3" />
        {/* chevron — same geometry as qvantel's "v" */}
        <polyline
          points="22,38 44,60 66,38"
          fill="none" stroke={bl.qvantel} strokeWidth="6"
          strokeLinecap="round" strokeLinejoin="round"
        />
        {/* tiny tail to suggest the q descender */}
        <line x1="64" y1="64" x2="74" y2="74" stroke={bl.qvantel} strokeWidth="3" strokeLinecap="round" />
      </svg>
    </div>
  );
  const wordmark = (
    <div style={{
      fontFamily: 'var(--font-display)', color: bl.text,
      fontSize: 28, fontWeight: 300, letterSpacing: -0.5, lineHeight: 1,
    }}>
      qrush
    </div>
  );
  return <BLShell mark={mark} wordmark={wordmark} />;
}

// ═══════════════════════════════════════════════════════
// 02d · STAMPED — small Qvantel-style "q" lockup, then "·rush" suffix
// in mono — emphasizes that qrush is a Qvantel product
// ═══════════════════════════════════════════════════════
function MBanner_Stamped() {
  const mark = (
    <div style={{
      width: 88, height: 88, flexShrink: 0,
      border: `1px solid ${bl.qvantel}`,
      background: 'rgba(122,168,229,0.06)',
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      position: 'relative',
    }}>
      {/* qvantel-style q glyph drawn with chevron geometry */}
      <svg viewBox="0 0 60 60" width="60" height="60">
        <circle cx="24" cy="28" r="14" fill="none" stroke={bl.qvantel} strokeWidth="4" />
        <line x1="38" y1="28" x2="38" y2="52" stroke={bl.qvantel} strokeWidth="4" strokeLinecap="round" />
        {/* chevron foot — the qvantel "v" reduced to a serif on the q */}
        <polyline points="32,50 38,56 44,50" fill="none" stroke={bl.qvantel} strokeWidth="3" strokeLinejoin="round" />
      </svg>
      {/* tiny corner tag */}
      <span style={{
        position: 'absolute', bottom: 4, right: 6,
        fontFamily: 'var(--font-mono)', fontSize: 8.5,
        color: bl.faint, letterSpacing: 0.5,
      }}>QVT</span>
    </div>
  );
  const wordmark = (
    <div style={{ display: 'flex', alignItems: 'baseline', gap: 0 }}>
      <span style={{
        fontFamily: 'var(--font-display)', color: bl.qvantel,
        fontSize: 26, fontWeight: 600, letterSpacing: -0.5, lineHeight: 1,
      }}>q</span>
      <span style={{
        fontFamily: 'var(--font-mono)', color: bl.text,
        fontSize: 22, fontWeight: 500, letterSpacing: 0.5, lineHeight: 1,
      }}>rush</span>
    </div>
  );
  return <BLShell mark={mark} wordmark={wordmark} />;
}

// ═══════════════════════════════════════════════════════
// 02e · ASCII-Q WITH CHEVRON DESCENDER — keeps the original
// pixel-Q vibe but rebuilds the tail as the qvantel chevron
// ═══════════════════════════════════════════════════════
function MBanner_PixelChevron() {
  const mark = (
    <div style={{ width: 110, flexShrink: 0 }}>
      <pre style={{
        margin: 0, color: bl.qvantel,
        fontFamily: 'var(--font-mono)', fontSize: 11,
        lineHeight: 1.05, fontWeight: 700,
      }}>
{`  ╔══════╗
  ║      ║
  ║  ╲╱  ║
  ║      ║
  ╚══════╝
       ╲╱`}
      </pre>
    </div>
  );
  const wordmark = (
    <div style={{ display: 'flex', alignItems: 'baseline', gap: 8 }}>
      <span style={{
        fontFamily: 'var(--font-mono)', color: bl.text,
        fontSize: 22, fontWeight: 700, letterSpacing: 1, lineHeight: 1,
      }}>qrush</span>
      <span style={{
        fontFamily: 'var(--font-mono)', color: bl.faint,
        fontSize: 11, letterSpacing: 0.5,
      }}>by qvantel</span>
    </div>
  );
  return <BLShell mark={mark} wordmark={wordmark} />;
}

// ═══════════════════════════════════════════════════════
// 02f · STACKED LOCKUP — Q-mark above hairline rule above wordmark,
// formal product-mark feel (closer to Qvantel's product-logo conventions)
// ═══════════════════════════════════════════════════════
function MBanner_Lockup() {
  const mark = (
    <div style={{
      width: 100, flexShrink: 0,
      display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 8,
    }}>
      <svg viewBox="0 0 80 56" width="80" height="56">
        {/* Q built from chevrons: triangle top, triangle bottom, descender chevron */}
        <polygon points="20,8 60,8 40,32" fill="none" stroke={bl.qvantel} strokeWidth="3.5" strokeLinejoin="round" />
        <polygon points="20,52 60,52 40,28" fill="none" stroke={bl.qvantel} strokeWidth="3.5" strokeLinejoin="round" opacity="0.55" />
        <line x1="48" y1="44" x2="62" y2="56" stroke={bl.qvantel} strokeWidth="3" strokeLinecap="round" />
      </svg>
      <div style={{
        height: 1, width: '100%', background: bl.qvantel, opacity: 0.4,
      }} />
      <div style={{
        fontFamily: 'var(--font-mono)', color: bl.qvantel,
        fontSize: 13, fontWeight: 700, letterSpacing: 2, lineHeight: 1,
      }}>QRUSH</div>
    </div>
  );
  // wordmark slot in the body — keep it minimal so the stacked mark is the hero
  const wordmark = (
    <div style={{
      fontFamily: 'var(--font-display)', color: bl.text,
      fontSize: 18, fontWeight: 500, letterSpacing: -0.2, lineHeight: 1,
    }}>
      Agent Runtime
      <span style={{ color: bl.faint, fontWeight: 400, fontSize: 14, marginLeft: 8 }}>
        for telcos
      </span>
    </div>
  );
  return <BLShell mark={mark} wordmark={wordmark} title="qrush · QVT" />;
}

// ═══════════════════════════════════════════════════════
// 02g · VΛ MARK — rounded V + chevron-A (no crossbar) lockup,
// directly echoing the qvantel "vΛ" motif. Shown as a tile mark
// to the left of the qrush wordmark.
// ═══════════════════════════════════════════════════════
function MBanner_VAMark() {
  const mark = (
    <div style={{ width: 110, flexShrink: 0, paddingTop: 2 }}>
      {/* VΛ — rounded caps, equal stroke, A has no crossbar */}
      <svg viewBox="0 0 110 70" width="110" height="70">
        <g fill="none" stroke={bl.qvantel} strokeWidth="11" strokeLinecap="round" strokeLinejoin="round">
          {/* V */}
          <polyline points="10,12 30,58 50,12" />
          {/* Λ (chevron A, no crossbar) */}
          <polyline points="60,58 80,12 100,58" />
        </g>
      </svg>
    </div>
  );
  const wordmark = (
    <div>
      <div style={{
        fontFamily: 'var(--font-mono)', color: bl.text,
        fontSize: 26, fontWeight: 700, letterSpacing: 1, lineHeight: 1,
      }}>qrush</div>
      <div style={{
        fontFamily: 'var(--font-mono)', color: bl.faint, fontSize: 10.5,
        letterSpacing: 2, marginTop: 6, textTransform: 'uppercase',
      }}>a qvantel runtime</div>
    </div>
  );
  return <BLShell mark={mark} wordmark={wordmark} />;
}

// ═══════════════════════════════════════════════════════
// 02h · qVΛsh — wordmark where "ru" is replaced by the VΛ glyph
// inline, so the chevron motif IS the brand inside the word
// ═══════════════════════════════════════════════════════
function MBanner_VAInline() {
  // wordmark: q [VΛ] sh, all in the same blue stroke as VΛ
  const big = (
    <svg viewBox="0 0 320 80" width="320" height="80" style={{ display: 'block' }}>
      <g fill="none" stroke={bl.qvantel} strokeWidth="9" strokeLinecap="round" strokeLinejoin="round">
        {/* q — circle + descender */}
        <circle cx="32" cy="38" r="22" />
        <line x1="54" y1="38" x2="54" y2="72" />
        {/* V */}
        <polyline points="78,16 100,62 122,16" />
        {/* Λ (chevron A, no crossbar) */}
        <polyline points="132,62 154,16 176,62" />
        {/* s — single curve */}
        <path d="M 220 24 Q 220 16 208 16 Q 194 16 194 26 Q 194 36 208 38 Q 222 40 222 50 Q 222 62 208 62 Q 194 62 194 54" />
        {/* h */}
        <line x1="244" y1="4" x2="244" y2="62" />
        <path d="M 244 32 Q 250 16 268 16 Q 284 16 284 32 V 62" />
      </g>
    </svg>
  );
  return (
    <TermFrame bg={bl.bg} border={bl.border} textColor={bl.text} title="qrush" lineHeight={1.65}>
      <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
        <div style={{ marginBottom: 4 }}>
          <span style={{ color: bl.faint, fontFamily: 'var(--font-mono)', fontSize: 11 }}>$ qrush</span>
        </div>
        <div style={{ marginTop: 4 }}>{big}</div>
        <div style={{ color: bl.dim, fontSize: 11.8, marginTop: 2 }}>
          Qvantel Agent Runtime · <span style={{ color: bl.faint }}>v1.0.0</span>
        </div>

        <div style={{
          marginTop: 18,
          display: 'grid', gridTemplateColumns: '70px 1fr 70px 1fr',
          rowGap: 3, columnGap: 14, fontSize: 11.5,
          fontFamily: 'var(--font-mono)',
        }}>
          <span style={{ color: bl.faint }}>model</span>
          <span style={{ color: bl.text }}>azure · gpt-4o <span style={{ color: bl.faint }}>standard</span></span>
          <span style={{ color: bl.faint }}>agents</span>
          <span style={{ color: bl.text }}>3 <span style={{ color: bl.faint }}>stateless · stateful · specialist</span></span>
          <span style={{ color: bl.faint }}>skills</span>
          <span style={{ color: bl.text }}>5 <span style={{ color: bl.faint }}>baked into image</span></span>
          <span style={{ color: bl.faint }}>mcp</span>
          <span style={{ color: bl.green }}>2 active <span style={{ color: bl.faint }}>atlassian, playwright</span></span>
        </div>

        <BLCommandGrid />
        <div style={{ flex: 1 }} />
        <BLComposer />
      </div>
    </TermFrame>
  );
}

// ═══════════════════════════════════════════════════════
// 02i · VΛ MONOGRAM TILE — the VΛ glyph in a soft blue tile,
// next to the qrush wordmark. Most "branded" feeling — the
// VΛ is treated as a standalone product mark.
// ═══════════════════════════════════════════════════════
function MBanner_VATile() {
  const mark = (
    <div style={{
      width: 96, height: 96, flexShrink: 0,
      background: 'rgba(122,168,229,0.10)',
      border: `1px solid rgba(122,168,229,0.35)`,
      display: 'flex', alignItems: 'center', justifyContent: 'center',
    }}>
      <svg viewBox="0 0 80 50" width="80" height="50">
        <g fill="none" stroke={bl.qvantel} strokeWidth="8" strokeLinecap="round" strokeLinejoin="round">
          <polyline points="6,8 22,42 38,8" />
          <polyline points="44,42 60,8 76,42" />
        </g>
      </svg>
    </div>
  );
  const wordmark = (
    <div>
      <div style={{
        fontFamily: 'var(--font-display)', color: bl.text,
        fontSize: 30, fontWeight: 600, letterSpacing: -0.6, lineHeight: 1,
      }}>qrush</div>
      <div style={{
        fontFamily: 'var(--font-mono)', color: bl.qvantel, fontSize: 11,
        letterSpacing: 1.5, marginTop: 4, opacity: 0.85,
      }}>VΛ · agent runtime</div>
    </div>
  );
  return <BLShell mark={mark} wordmark={wordmark} />;
}

Object.assign(window, {
  MBanner_ChevronQ, MBanner_Wordmark, MBanner_ChevronMark,
  MBanner_Stamped, MBanner_PixelChevron, MBanner_Lockup,
  MBanner_VAMark, MBanner_VAInline, MBanner_VATile,
});
