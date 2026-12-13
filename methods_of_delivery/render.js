// Renders methods_of_delivery.html -> vector PDF (A3 landscape) + PNG.
// usage: node render.js [dpi]   (default 300)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const dpi = +(process.argv[2] || 300);
  const file = 'file://' + path.join(__dirname, 'methods_of_delivery.html');
  const b = await chromium.launch();
  const pxW = Math.round(420 / 25.4 * 96), pxH = Math.round(297 / 25.4 * 96);
  const p = await b.newPage({ viewport: { width: pxW, height: pxH }, deviceScaleFactor: dpi / 96 });
  await p.goto(file); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(__dirname, 'methods_of_delivery.png'), fullPage: false });
  await p.pdf({ path: path.join(__dirname, 'methods_of_delivery.pdf'), width: '420mm', height: '297mm', printBackground: true, pageRanges: '1' });
  await b.close();
})();
