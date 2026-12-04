// Build a shareable Gambly bet slip from a plain-English request.
// 2026-12-04, user: "put the picks into like gambly.com and have the links
// already on my site ... U do not need an account for gambly".
//
//   node tools/gambly_share.js "<request>" <out.json>
//
// Opens gambly.com/chat (no login), asks for the slip, presses Share Slip and
// writes Gambly's saved-slip JSON (sharedBetSlipId, betAbstracts with every
// leg Gambly matched, per book) to <out.json>. The share page is then
// https://gambly.com/share-bet/<sharedBetSlipId>. tools/gambly_link.py checks
// the matched legs against the picks before any link is posted.
const fs = require("fs");
const { chromium } = require("playwright");

(async () => {
  const [ask, out] = process.argv.slice(2);
  if (!ask || !out) { console.error("usage: gambly_share.js <request> <out.json>"); process.exit(2); }
  const b = await chromium.launch();
  let saved = null;
  try {
    const p = await (await b.newContext()).newPage();
    p.on("response", async r => {
      if (/\/share\/save-shared-bet-slip/.test(r.url())) {
        try { saved = await r.text(); } catch (e) { /* ignore */ }
      }
    });
    await p.goto("https://gambly.com/chat", { timeout: 60000 });
    await p.waitForSelector('textarea[aria-label="Ask Gambly"]', { timeout: 60000 });
    await p.click('textarea[aria-label="Ask Gambly"]');
    await p.keyboard.type(ask);
    await p.keyboard.press("Enter");
    const share = p.getByRole("button", { name: "Share Slip" });
    for (let i = 0; i < 45 && !(await share.count()); i++) await p.waitForTimeout(1000);
    if (!(await share.count())) throw new Error("no slip built");
    await p.waitForTimeout(4000);                 // let the slip settle before sharing
    await share.first().click({ force: true });
    for (let i = 0; i < 30 && !saved; i++) await p.waitForTimeout(1000);
    if (!saved) throw new Error("share not saved");
    fs.writeFileSync(out, saved);
    console.log("saved", JSON.parse(saved).sharedBetSlipId);
  } catch (e) {
    console.error("gambly:", String(e).slice(0, 300));
    process.exitCode = 1;
  } finally {
    await b.close();
  }
})();
