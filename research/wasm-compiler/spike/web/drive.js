// node drive.js '["check","-j","1","--no-cache","/work/primer/src/Toy.antt"]' [timeoutSeconds]
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch(); const page = await browser.newPage();
  page.on('console', m => console.log('[console]', m.text())); page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto('http://localhost:8765/index.html#' + encodeURIComponent(process.argv[2]));
  try { await page.waitForFunction(() => window.done !== null, null, { timeout: 1000 * (+process.argv[3] || 50) }); } catch (e) { console.log('TIMEOUT'); }
  console.log((await page.textContent('#out')).split('\n').map(l => l.slice(0, 230)).slice(-14).join('\n'));
  await browser.close();
})();
