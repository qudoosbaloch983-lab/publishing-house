// Renders manifesto.html to a 300 dpi A3 PNG and a vector-text PDF.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const dpi = +(process.argv[2] || 300);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1123, height: 1588 }, deviceScaleFactor: dpi / 96 });
  await p.goto('file://' + path.resolve('manifesto.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  await p.screenshot({ path: `out/Concept_Manifesto_A3_${dpi}dpi.png`, clip: { x: 0, y: 0, width: 1122.52, height: 1587.4 } });
  if (dpi >= 300) await p.pdf({ path: 'out/Concept_Manifesto_A3.pdf', width: '297mm', height: '420mm', printBackground: true, preferCSSPageSize: true });
  await b.close();
})();
