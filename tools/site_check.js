// Open the live site in a phone-size browser, click every tab, and report page errors,
// console errors and suspicious text (undefined / NaN / [object Object]) per tab.
// 2026-12-05, user: "Make sure site is fixed and all ready by 8".
//   node tools/site_check.js [screenshot dir]
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport:{width:390,height:844}});
  const errs = [];
  p.on('pageerror', e => errs.push('pageerror: ' + e.message.slice(0,200)));
  p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text().slice(0,200)); });
  await p.goto('https://skizzunni.github.io/HEHE/?x=' + Date.now(), {waitUntil: 'domcontentloaded', timeout: 60000});
  await p.waitForTimeout(4000);
  const slots = await p.$$eval('[data-slot]', els => [...new Set(els.map(e => e.dataset.slot))]);
  console.log('tabs', slots.join(','));
  for (const s of slots) {
    try { await p.$eval(`[data-slot="${s}"]`, el => el.click()); await p.waitForTimeout(2500); }
    catch (e) { errs.push('click ' + s + ': ' + e.message.slice(0,100)); continue; }
    const txt = await p.evaluate(() => (document.querySelector('main') || document.body).innerText.slice(0, 30000));
    const bad = /undefined|NaN|\[object Object\]|could not load|failed to load|error/i.exec(txt);
    console.log(s, txt.length, bad ? 'SUSPECT: ' + txt.substr(Math.max(0, bad.index - 80), 160).replace(/\n/g, ' ') : 'ok');
    if (['ufc','scripts','today'].includes(s)) await p.screenshot({path: (process.argv[2] || "/tmp") + '/site_' + s + '.png'});
  }
  console.log('errors', JSON.stringify(errs));
  await b.close();
})();
