// Renders sections/<n>_<Name>.html -> sections/<Name>.pdf (one A3 landscape page each).
// usage: node render_sections.js [previewDir]   (also writes 120 dpi PNG previews there)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dir = path.join(__dirname, 'sections');
  const prev = process.argv[2];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1587, height: 1123 }, deviceScaleFactor: 1.25 });
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.html')).sort()) {
    const name = f.replace(/^\d+_/, '').replace(/\.html$/, '');
    await p.goto('file://' + path.join(dir, f));
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: path.join(dir, name + '.pdf'), width: '420mm', height: '297mm', printBackground: true, pageRanges: '1' });
    if (prev) await p.screenshot({ path: path.join(prev, name + '.png') });
  }
  await b.close();
})();
