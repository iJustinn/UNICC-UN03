// Read-only: why did the finished-answer detector time out, and where does the model label come from?
// No typing. Opens the model menu (read-only) and closes it with Escape.
const W = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/local-model-test/work/raw";
const task = await taskSpace("UNICC local test T1");
const page = task.page("p1");
await page.cdp("Emulation.setDeviceMetricsOverride", { width: 1400, height: 1000, deviceScaleFactor: 0, mobile: false });
await page.waitForTimeout(600);
const a = await page.evaluate(() => {
  const vis = (n) => { const r = n.getBoundingClientRect(); return r.width > 2 && r.height > 2; };
  const labels = [...document.querySelectorAll("button")].filter(vis).map((b) => ({ al: b.getAttribute("aria-label"), t: b.innerText.trim().slice(0, 40) })).filter((x) => x.al || x.t);
  return {
    users: document.querySelectorAll('[data-conversation-role="user"]').length,
    answers: document.querySelectorAll('[class*="DilResponseRoot"]').length,
    rateResponse: document.querySelectorAll('button[aria-label="Rate response"]').length,
    stopBtns: document.querySelectorAll('button[aria-label^="Stop"],[data-testid="stop-button"]').length,
    modelBtn: (document.querySelector('button[aria-label="Select ChatGPT model"]') || {}).innerText,
    visibleButtons: labels.slice(0, 25),
  };
});
console.log("PAGE>>", JSON.stringify(a, null, 1));
await page.click('button[aria-label="Select ChatGPT model"]', { label: "open model menu", timeout: 6000 });
await page.waitForTimeout(1200);
const m = await page.evaluate(() => {
  const vis = (n) => { const r = n.getBoundingClientRect(); return r.width > 2 && r.height > 2; };
  return {
    visibleRadios: [...document.querySelectorAll("[role=menuitemradio]")].filter(vis).map((n) => ({ checked: n.getAttribute("aria-checked"), text: n.innerText.trim().replace(/\n+/g, " | ").slice(0, 80) })),
    allCheckedCount: [...document.querySelectorAll("[role=menuitemradio]")].filter((n) => n.getAttribute("aria-checked") === "true").map((n) => ({ visible: vis(n), text: n.innerText.trim().replace(/\n+/g, " | ").slice(0, 60) })),
  };
});
console.log("MODELMENU>>", JSON.stringify(m, null, 1));
await page.keyboard.press("Escape");
await page.waitForTimeout(300);
