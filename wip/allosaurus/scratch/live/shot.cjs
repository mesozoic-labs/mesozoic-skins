const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const out = process.argv[2];
  await Promise.all([['stegosaurus','/animals/stegosaurus'],['keuppia','/animals/keuppia_levante']].map(async ([name, path]) => {
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    const bad = [];
    page.on('pageerror', e => bad.push('error: ' + e.message));
    page.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url().split('?')[0]); });
    await page.goto('https://mesozoiclabs.com' + path, { waitUntil: 'load', timeout: 45000 });
    await page.waitForTimeout(6000);
    await page.screenshot({ path: `${out}/${name}.png` });
    console.log(name, await page.title(), JSON.stringify(bad));
  }));
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });
