// Read-only diagnosis of the T1 screenshot problem on whatever chat is open in the T1 tab.
const task = await taskSpace("UNICC local test T1");
const page = task.page("p1");
const snap = () => page.evaluate(() => {
  const nodes = [...document.querySelectorAll('[class*="DilResponseRoot"]')];
  const sc = [...document.querySelectorAll("*")].map((e) => { const o = getComputedStyle(e).overflowY; return (o === "auto" || o === "scroll") ? { sh: e.scrollHeight, ch: e.clientHeight, st: e.scrollTop } : null; }).filter(Boolean);
  return {
    vh: innerHeight, w: innerWidth,
    n: nodes.length,
    nodes: nodes.map((n) => { const r = n.getBoundingClientRect(); return { len: n.innerText.trim().length, h: Math.round(r.height), top: Math.round(r.top), vis: getComputedStyle(n).visibility, disp: getComputedStyle(n).display, opacity: getComputedStyle(n).opacity }; }),
    scrollers: sc.slice(0, 4),
    skeleton: document.querySelectorAll('[class*="result-streaming"],[class*="loading"],[class*="skeleton"]').length,
  };
});
console.log("BEFORE>>", JSON.stringify(await snap()));
await page.cdp("Emulation.setDeviceMetricsOverride", { width: 1200, height: 9000, deviceScaleFactor: 0, mobile: false });
for (let i = 0; i < 8; i++) {
  await page.waitForTimeout(1000);
  console.log(`t+${i + 1}s>>`, JSON.stringify(await snap()));
}
