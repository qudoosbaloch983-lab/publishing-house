// Render build/sheet.html to PNG (A3 portrait @ ~254 dpi) and PDF (A3).
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const dir = path.resolve(process.argv[2] || 'build');
  const scale = parseFloat(process.argv[3] || '2');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1485, height: 2100 }, deviceScaleFactor: scale });
  await page.goto('file://' + dir + '/sheet.html');
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(800);
  await page.screenshot({ path: dir + '/sheet_raw.png', fullPage: false, timeout: 300000 });
  if (process.argv[4] === 'pdf') {
    page.setDefaultTimeout(600000); await page.pdf({ path: dir + '/sheet.pdf', width: '297mm', height: '420mm', printBackground: true, scale: 297 / 1485 * 96 / 25.4 });
  }
  await browser.close();
  console.log('rendered');
})();
