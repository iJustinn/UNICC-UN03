// READ-ONLY dry run #2: candidate fix (raw CDP capture + occlusion-aware "last line on screen") on the AH04 chat.
const SP = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/open-test-run/screenshot-check/work";
const fsp = await import("node:fs/promises");
const spaces = await listTaskSpaces();
const entry = spaces.find((s) => s.name === "UNICC local test T1");
const task = entry.ownership === "user" ? await claimTaskSpace(entry.id) : await taskSpace(entry.id);
const page = (await task.pages())[0];
const sel = '[class*="DilResponseRoot"]';
const files = []; const complete = [];
const RUN = "SIM2";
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
      let done = true, host = null;
      if (t) {
        const rg = document.createRange(); rg.selectNodeContents(t);
        const rs = rg.getClientRects(); const b = rs.length ? rs[rs.length - 1] : rg.getBoundingClientRect();
        done = b.bottom > 0 && b.bottom <= innerHeight;
        if (done) {
          const x = Math.min(Math.max(b.left + 4, 0), innerWidth - 2);
          const y = Math.min(Math.max(b.top + b.height / 2, 1), innerHeight - 1);
          const hit = document.elementFromPoint(x, y);
          host = hit ? (hit.tagName + "." + String(hit.className || "").slice(0, 30)) : null;
          done = !!hit && (hit === el || el.contains(hit));
        }
        if (!done && k === 9) console.log("GAVE UP answer", i + 1, "last line bottom", Math.round(b.bottom), "innerHeight", innerHeight);
      }
      return { done, vw: innerWidth, sw: document.documentElement.scrollWidth, lastBottom: t ? 1 : 0, host };
    }, { s: sel, i, k });
    if (!pos) break;
    await page.waitForTimeout(800);
    const name = `${RUN}-a${i + 1}-${k + 1}.png`;
    const shot = await page.cdp("Page.captureScreenshot", { format: "png" });
    await fsp.writeFile(`${SP}/${name}`, Buffer.from(shot.data, "base64"));
    files.push(name);
    console.log("part", JSON.stringify(pos));
    if (pos.done) { complete[i] = true; break; }
  }
}
console.log("files", JSON.stringify(files), "complete", JSON.stringify(complete));
await page.cdp("Emulation.clearDeviceMetricsOverride", {});
