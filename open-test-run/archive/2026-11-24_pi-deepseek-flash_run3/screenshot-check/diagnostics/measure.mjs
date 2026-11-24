// READ-ONLY diagnostic for the per-answer screenshot width problem. No typing, no navigation, no settings.
const SP = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/open-test-run/screenshot-check/work";
const spaces = await listTaskSpaces();
const entry = spaces.find((s) => s.name === "UNICC local test T1");
if (!entry) { console.log("no T1 space", JSON.stringify(spaces.map((s) => s.name))); }
const task = entry.ownership === "user" ? await claimTaskSpace(entry.id) : await taskSpace(entry.id);
const page = (await task.pages())[0];
console.log("page", page.label, "url", await page.url());
const M = () => page.evaluate(() => {
  const de = document.documentElement;
  const col = document.querySelector('[class*="DilResponseRoot"]')?.parentElement;
  const nav = document.querySelector("nav, #stage-slideover-sidebar, [class*='sidebar']");
  const r = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return { x: Math.round(b.x), w: Math.round(b.width), right: Math.round(b.right) }; };
  return {
    iw: innerWidth, ih: innerHeight, dpr: devicePixelRatio, ow: outerWidth, oh: outerHeight,
    sw: de.scrollWidth, sh: de.scrollHeight,
    vv: visualViewport && { w: visualViewport.width, h: visualViewport.height, scale: visualViewport.scale },
    screen: { w: screen.width, h: screen.height, aw: screen.availWidth, ah: screen.availHeight },
    dprZoom: (window.devicePixelRatio),
    col: r(col), nav: r(nav),
    bodyW: Math.round(document.body.getBoundingClientRect().width),
  };
});
const tag = process.argv[2] || "";
const shot = async (name) => { const p = `${SP}/measure-${tag}${name}.png`; await page.screenshot({ path: p }); console.log("shot", p); };
console.log("native", JSON.stringify(await M()));
await shot("native");
await page.cdp("Emulation.setDeviceMetricsOverride", { width: 1200, height: 1400, deviceScaleFactor: 0, mobile: false });
await page.waitForTimeout(1200);
console.log("w1200", JSON.stringify(await M()));
await shot("w1200");
await page.cdp("Emulation.setDeviceMetricsOverride", { width: 0, height: 1400, deviceScaleFactor: 0, mobile: false });
await page.waitForTimeout(1200);
console.log("w0", JSON.stringify(await M()));
await shot("w0");
await page.cdp("Emulation.clearDeviceMetricsOverride", {});
await page.waitForTimeout(1200);
console.log("cleared", JSON.stringify(await M()));
await shot("cleared");
