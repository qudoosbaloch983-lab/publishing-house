const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [,, html, outPng, scale, outPdf, crop] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +(process.env.VW||2400), height: +(process.env.VH||1697) }, deviceScaleFactor: +scale || 1 });
  await p.goto('file://' + path.resolve(html));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  const opts = { path: outPng };
  if (crop) { const [x,y,w,h] = crop.split(',').map(Number); opts.clip = {x,y,width:w,height:h}; }
  await p.screenshot(opts);
  if (outPdf && outPdf !== '-') await p.pdf({ path: outPdf, width: process.env.PW||'841mm', height: process.env.PH||'594mm', printBackground: true, pageRanges: '1' });
  await b.close();
})();
