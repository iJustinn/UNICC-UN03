// READ-ONLY: can raw CDP Page.captureScreenshot capture the whole CSS viewport on the zoomed ChatGPT tab?
const SP = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/open-test-run/screenshot-check/work";
const fsp = await import("node:fs/promises");
const pngW = async (p) => { const b = await fsp.readFile(p); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
const spaces = await listTaskSpaces();
const entry = spaces.find((s) => s.name === "UNICC local test T1");
const task = entry.ownership === "user" ? await claimTaskSpace(entry.id) : await taskSpace(entry.id);
const page = (await task.pages())[0];
const M = () => page.evaluate(() => ({
  iw: innerWidth, ih: innerHeight, dpr: devicePixelRatio,
  sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight,
  colX: Math.round(document.querySelector('[class*="DilResponseRoot"]').getBoundingClientRect().x),
  colRight: Math.round(document.querySelector('[class*="DilResponseRoot"]').getBoundingClientRect().right),
}));
const raw = async (name, params) => {
  const p = `${SP}/raw-${name}.png`;
  const r = await page.cdp("Page.captureScreenshot", params);
  await fsp.writeFile(p, Buffer.from(r.data, "base64"));
  console.log("raw", name, JSON.stringify(await pngW(p)), JSON.stringify(await M()));
};
await page.cdp("Emulation.clearDeviceMetricsOverride", {});
await page.waitForTimeout(1200);
console.log("native", JSON.stringify(await M()));
await raw("native", { format: "png" });
await raw("native-clip", { format: "png", clip: { x: 0, y: 0, width: 1211, height: 905, scale: 1 } });
await page.cdp("Emulation.setDeviceMetricsOverride", { width: 1200, height: 1400, deviceScaleFactor: 0, mobile: false });
await page.waitForTimeout(1500);
console.log("w1200", JSON.stringify(await M()));
await raw("w1200", { format: "png" });
await page.cdp("Emulation.clearDeviceMetricsOverride", {});
