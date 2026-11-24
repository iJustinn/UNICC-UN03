// READ-ONLY: which emulation setting makes page.screenshot cover the whole CSS viewport on a zoomed tab?
const SP = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/open-test-run/screenshot-check/work";
const fsp = await import("node:fs/promises");
const pngW = async (p) => { const b = await fsp.readFile(p); return b.readUInt32BE(16); };
const spaces = await listTaskSpaces();
const entry = spaces.find((s) => s.name === "UNICC local test T1");
const task = entry.ownership === "user" ? await claimTaskSpace(entry.id) : await taskSpace(entry.id);
const page = (await task.pages())[0];
const M = () => page.evaluate(() => ({
  iw: innerWidth, ih: innerHeight, dpr: devicePixelRatio,
  vvScale: visualViewport.scale, vvW: Math.round(visualViewport.width),
  sw: document.documentElement.scrollWidth,
  colRight: Math.round(document.querySelector('[class*="DilResponseRoot"]').getBoundingClientRect().right),
}));
const variants = [
  ["clear", null],
  ["dsf2", { width: 1200, height: 1400, deviceScaleFactor: 2, mobile: false }],
  ["dsf1", { width: 1200, height: 1400, deviceScaleFactor: 1, mobile: false }],
  ["dsf0-w1200", { width: 1200, height: 1400, deviceScaleFactor: 0, mobile: false }],
  ["dsf2-w0", { width: 0, height: 1400, deviceScaleFactor: 2, mobile: false }],
];
for (const [name, v] of variants) {
  if (!v) await page.cdp("Emulation.clearDeviceMetricsOverride", {});
  else await page.cdp("Emulation.setDeviceMetricsOverride", v);
  await page.waitForTimeout(1500);
  const m = await M();
  const p = `${SP}/var-${name}.png`;
  try { await page.screenshot({ path: p }); } catch (e) { console.log(name, "shot error", e.message); }
  console.log(name, JSON.stringify(m), "pngW", await pngW(p).catch(() => "?"));
}
await page.cdp("Emulation.clearDeviceMetricsOverride", {});
