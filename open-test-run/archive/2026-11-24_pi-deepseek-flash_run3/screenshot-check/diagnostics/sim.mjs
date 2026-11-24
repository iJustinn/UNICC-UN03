// READ-ONLY dry run of the proposed answerShots() on the existing AH04-T1-R1 chat (no typing, no sends).
const SP = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/open-test-run/screenshot-check/work";
const fsp = await import("node:fs/promises");
const spaces = await listTaskSpaces();
const entry = spaces.find((s) => s.name === "UNICC local test T1");
const task = entry.ownership === "user" ? await claimTaskSpace(entry.id) : await taskSpace(entry.id);
const page = (await task.pages())[0];
const sel = '[class*="DilResponseRoot"]';
const files = []; const complete = [];
await page.cdp("Emulation.setDeviceMetricsOverride", { width: 0, height: 1400, deviceScaleFactor: 0, mobile: false });
await page.waitForTimeout(800);
const n = await page.evaluate((s) => document.querySelectorAll(s).length, sel);
console.log("answers", n, JSON.stringify(await page.evaluate(() => ({ iw: innerWidth, ih: innerHeight, sw: document.documentElement.scrollWidth }))));
for (let i = 0; i < n; i++) {
  complete[i] = false;
  for (let k = 0; k < 10; k++) {
    const pos = await page.evaluate(({ s, i, k }) => {
      const el = document.querySelectorAll(s)[i];
      if (!el) return null;
      let p = el.parentElement;
      while (p && !(p.scrollHeight > p.clientHeight + 2 && /auto|scroll/.test(getComputedStyle(p).overflowY))) p = p.parentElement;
      const sc = p || document.scrollingElement;
      if (k === 0) { el.scrollIntoView({ block: "start" }); sc.scrollBy(0, -140); }
      else sc.scrollBy(0, innerHeight - 340);
      const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      let t = null, nd;
      while ((nd = w.nextNode())) if (nd.textContent.trim()) t = nd;
      let done = true;
      if (t) { const rg = document.createRange(); rg.selectNodeContents(t); const b = rg.getBoundingClientRect(); done = b.bottom > 0 && b.bottom <= innerHeight; }
      return { done, vw: innerWidth, sw: document.documentElement.scrollWidth, sc: sc === document.scrollingElement ? "doc" : "el", scrollTop: Math.round(sc.scrollTop), tail: t ? t.textContent.trim().slice(-40) : null };
    }, { s: sel, i, k });
    if (!pos) break;
    await page.waitForTimeout(800);
    const name = `SIM-a${i + 1}-${k + 1}.png`;
    const shot = await page.cdp("Page.captureScreenshot", { format: "png" });
    await fsp.writeFile(`${SP}/${name}`, Buffer.from(shot.data, "base64"));
    files.push(name);
    console.log("part", JSON.stringify(pos));
    if (pos.done) { complete[i] = true; break; }
  }
}
console.log("files", JSON.stringify(files), "complete", JSON.stringify(complete));
await page.cdp("Emulation.clearDeviceMetricsOverride", {});
