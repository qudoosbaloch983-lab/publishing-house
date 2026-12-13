const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [,, html, outPng, scale, outPdf, crop] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 2400, height: 1697 }, deviceScaleFactor: +scale || 1 });
  await p.goto('file://' + path.resolve(html));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  const opts = { path: outPng };
  if (crop) { const [x,y,w,h] = crop.split(',').map(Number); opts.clip = {x,y,width:w,height:h}; }
  await p.screenshot(opts);
  if (outPdf && outPdf !== '-') await p.pdf({ path: outPdf, width: '841mm', height: '594mm', printBackground: true, pageRanges: '1' });
  await b.close();
})();
