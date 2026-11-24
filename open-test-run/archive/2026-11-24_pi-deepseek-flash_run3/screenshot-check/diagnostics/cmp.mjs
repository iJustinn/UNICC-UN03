// READ-ONLY: compare CSS rects with the same screenshot's pixels on the ChatGPT page (zoom check).
const SP = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/open-test-run/screenshot-check/work";
const spaces = await listTaskSpaces();
const entry = spaces.find((s) => s.name === "UNICC local test T1");
const task = entry.ownership === "user" ? await claimTaskSpace(entry.id) : await taskSpace(entry.id);
const page = (await task.pages())[0];
console.log("url", await page.url());
const M = () => page.evaluate(() => {
  const R = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return { x: +b.x.toFixed(1), w: +b.width.toFixed(1), right: +b.right.toFixed(1) }; };
  const q = (s) => document.querySelector(s);
  const root = q('[class*="DilResponseRoot"]');
  const mains = [...document.querySelectorAll("main")].map((m) => R(m));
  const side = q("#stage-slideover-sidebar") || q("nav") || q('[data-testid="sidebar"]');
  return {
    iw: innerWidth, ih: innerHeight, dpr: devicePixelRatio, zoom: Math.round((devicePixelRatio / (window.outerWidth ? 2 : 2)) * 100) / 100,
    docW: document.documentElement.clientWidth, sw: document.documentElement.scrollWidth,
    bodyRect: R(document.body), side: R(side), mains,
    root: R(root),
    rootP: root && R(root.parentElement),
    firstP: root && R(root.querySelector("p")),
    cssZoom: getComputedStyle(document.body).zoom, fontScale: getComputedStyle(document.body).getPropertyValue("--page-font-scale"),
  };
});
const shot = async (n) => { await page.screenshot({ path: `${SP}/cmp-${n}.png` }); console.log("shot", n); };
await page.cdp("Emulation.clearDeviceMetricsOverride", {});
await page.waitForTimeout(1000);
console.log("native", JSON.stringify(await M()));
await shot("native");
await page.cdp("Emulation.setDeviceMetricsOverride", { width: 1200, height: 1400, deviceScaleFactor: 0, mobile: false });
await page.waitForTimeout(1500);
console.log("w1200", JSON.stringify(await M()));
await shot("w1200");
await page.cdp("Emulation.clearDeviceMetricsOverride", {});
await page.waitForTimeout(1000);
console.log("cleared", JSON.stringify(await M()));
