// term-frame.jsx — shared macOS terminal window chrome.
// Each variation can override colors via props.

function TermFrame({
  width = 760,
  height = 480,
  bg = '#0b0d10',
  border = 'rgba(255,255,255,0.08)',
  title = '~/qvantel/billing — qrush',
  titleColor = 'rgba(255,255,255,0.45)',
  children,
  pad = 18,
  scrollable = false,
  fontSize = 12.5,
  fontFamily = 'var(--font-mono)',
  textColor = 'rgba(232,234,237,0.92)',
  lineHeight = 1.55,
}) {
  return (
    <div style={{
      width, height,
      borderRadius: 10,
      overflow: 'hidden',
      background: bg,
      border: `1px solid ${border}`,
      boxShadow: '0 18px 60px rgba(10,15,25,0.18), 0 2px 6px rgba(10,15,25,0.08)',
      display: 'flex',
      flexDirection: 'column',
      fontFamily,
      color: textColor,
    }}>
      {/* title bar */}
      <div style={{
        height: 28,
        display: 'flex',
        alignItems: 'center',
        gap: 8,
        padding: '0 12px',
        background: 'rgba(255,255,255,0.025)',
        borderBottom: `1px solid ${border}`,
        flexShrink: 0,
      }}>
        <div style={{ display: 'flex', gap: 6 }}>
          <span style={{ width: 11, height: 11, borderRadius: 99, background: '#ff5f57' }} />
          <span style={{ width: 11, height: 11, borderRadius: 99, background: '#febc2e' }} />
          <span style={{ width: 11, height: 11, borderRadius: 99, background: '#28c840' }} />
        </div>
        <div style={{
          flex: 1, textAlign: 'center',
          fontFamily: 'var(--font-text)',
          fontSize: 11.5, fontWeight: 500,
          color: titleColor,
          letterSpacing: 0.1,
        }}>{title}</div>
        <div style={{ width: 39 }} />
      </div>
      {/* body */}
      <div style={{
        flex: 1,
        padding: pad,
        fontSize,
        lineHeight,
        overflow: scrollable ? 'auto' : 'hidden',
        position: 'relative',
      }}>
        {children}
      </div>
    </div>
  );
}

// Tiny helpers used across variations
function Cursor({ color = '#fff', w = 8, h = 14 }) {
  return <span style={{
    display: 'inline-block', width: w, height: h,
    background: color, verticalAlign: 'text-bottom',
    animation: 'qrush-blink 1s steps(2) infinite',
    marginLeft: 2,
  }} />;
}

// global keyframes
if (typeof document !== 'undefined' && !document.getElementById('qrush-anim')) {
  const s = document.createElement('style');
  s.id = 'qrush-anim';
  s.textContent = `
    @keyframes qrush-blink { 50% { opacity: 0; } }
    @keyframes qrush-spin { to { transform: rotate(360deg); } }
    @keyframes qrush-pulse { 0%, 100% { opacity: .35; } 50% { opacity: 1; } }
    @keyframes qrush-stream { from { opacity: 0; transform: translateY(2px); } to { opacity: 1; transform: none; } }
    .qrush-stream > * { animation: qrush-stream .35s ease-out backwards; }
    .qrush-stream > *:nth-child(2) { animation-delay: .08s; }
    .qrush-stream > *:nth-child(3) { animation-delay: .16s; }
    .qrush-stream > *:nth-child(4) { animation-delay: .24s; }
    .qrush-stream > *:nth-child(5) { animation-delay: .32s; }
    .qrush-stream > *:nth-child(6) { animation-delay: .40s; }
    .qrush-stream > *:nth-child(7) { animation-delay: .48s; }
    .qrush-stream > *:nth-child(8) { animation-delay: .56s; }
  `;
  document.head.appendChild(s);
}

Object.assign(window, { TermFrame, Cursor });
