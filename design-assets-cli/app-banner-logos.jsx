// app-banner-logos.jsx — 6 logo treatments for the 02 Banner splash

function App() {
  const W = 760, H = 500;
  return (
    <DesignCanvas>
      <DCSection
        id="banner-logos"
        title="02 Banner — logo variations"
        subtitle="Six logo treatments for the qrush banner. Each riffs on Qvantel's chevron-letter brand DNA (the angled v/a in the qvantel wordmark)."
      >
        <DCArtboard id="chevron-q"      label="02a · Pixel Q with chevron descender"     width={W} height={H}><MBanner_ChevronQ /></DCArtboard>
        <DCArtboard id="wordmark"       label="02b · Geometric wordmark, no Q monogram"  width={W} height={H}><MBanner_Wordmark /></DCArtboard>
        <DCArtboard id="chevron-mark"   label="02c · Circle + chevron mark"              width={W} height={H}><MBanner_ChevronMark /></DCArtboard>
        <DCArtboard id="stamped"        label="02d · Qvantel-q stamped + ·rush suffix"   width={W} height={H}><MBanner_Stamped /></DCArtboard>
        <DCArtboard id="pixel-chevron"  label="02e · Box-drawing Q + 'by qvantel' tag"   width={W} height={H}><MBanner_PixelChevron /></DCArtboard>
        <DCArtboard id="lockup"         label="02f · Stacked Q+rule+QRUSH lockup"        width={W} height={H}><MBanner_Lockup /></DCArtboard>
        <DCArtboard id="va-mark"        label="02g · VΛ mark + qrush wordmark"           width={W} height={H}><MBanner_VAMark /></DCArtboard>
        <DCArtboard id="va-inline"      label="02h · qVΛsh — VΛ inside the wordmark"     width={W} height={H}><MBanner_VAInline /></DCArtboard>
        <DCArtboard id="va-tile"        label="02i · VΛ tile + product wordmark"         width={W} height={H}><MBanner_VATile /></DCArtboard>
      </DCSection>
    </DesignCanvas>
  );
}

ReactDOM.createRoot(document.getElementById('root')).render(<App />);
