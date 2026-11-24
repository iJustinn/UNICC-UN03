// READ-ONLY diagnostic (no ChatGPT, no account): how do CSS px map to screenshot px under device-metrics overrides?
const SP = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/open-test-run/screenshot-check/work";
const task = await taskSpace("screenshot width diagnostic");
const page = (await task.pages())[0] || await task.newPage();
await page.goto("about:blank");
await page.evaluate(() => {
  document.documentElement.style.margin = "0";
  document.body.style.margin = "0";
  document.body.innerHTML = `
   <div id="ruler" style="position:relative;height:60px;background:#fff;font:12px monospace"></div>
   <div id="box" style="width:1000px;height:300px;background:#c00"></div>
   <div id="tail" style="width:200px;height:100px;background:#00c"></div>`;
  const r = document.getElementById("ruler");
  for (let x = 0; x <= 2000; x += 100) {
    const t = document.createElement("div");
    t.style.cssText = `position:absolute;left:${x}px;top:0;width:1px;height:60px;background:#000`;
    r.appendChild(t);
    const s = document.createElement("span");
    s.style.cssText = `position:absolute;left:${x + 3}px;top:20px;`;
    s.textContent = String(x);
    r.appendChild(s);
  }
  document.documentElement.style.width = "2000px";
});
const M = () => page.evaluate(() => ({
  iw: innerWidth, ih: innerHeight, dpr: devicePixelRatio, vvScale: visualViewport.scale,
  vvW: visualViewport.width, sw: document.documentElement.scrollWidth,
  box: (() => { const b = document.getElementById("box").getBoundingClientRect(); return { x: b.x, w: b.width, right: b.right }; })(),
}));
const shot = async (name) => { const p = `${SP}/diag-${name}.png`; await page.screenshot({ path: p }); console.log("shot", name, p); };
console.log("native", JSON.stringify(await M()));
await shot("native");
await page.cdp("Emulation.setDeviceMetricsOverride", { width: 1200, height: 1400, deviceScaleFactor: 0, mobile: false });
await page.waitForTimeout(800);
console.log("w1200", JSON.stringify(await M()));
await shot("w1200");
await page.cdp("Emulation.setDeviceMetricsOverride", { width: 0, height: 1400, deviceScaleFactor: 0, mobile: false });
await page.waitForTimeout(800);
console.log("w0-after-1200", JSON.stringify(await M()));
await shot("w0");
await page.cdp("Emulation.clearDeviceMetricsOverride", {});
await page.waitForTimeout(800);
console.log("cleared", JSON.stringify(await M()));
await shot("cleared");
await task.finish({ keep: [] });
