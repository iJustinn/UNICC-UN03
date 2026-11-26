// READ-ONLY: geometry of the answer scroll container vs the window (why the parts stop early).
const spaces = await listTaskSpaces();
const entry = spaces.find((s) => s.name === "UNICC local test T1");
const task = entry.ownership === "user" ? await claimTaskSpace(entry.id) : await taskSpace(entry.id);
const page = (await task.pages())[0];
await page.cdp("Emulation.setDeviceMetricsOverride", { width: 0, height: 1400, deviceScaleFactor: 0, mobile: false });
await page.waitForTimeout(1000);
console.log(JSON.stringify(await page.evaluate(() => {
  const sel = '[class*="DilResponseRoot"]';
  const els = [...document.querySelectorAll(sel)];
  const R = (e) => { const b = e.getBoundingClientRect(); return { top: Math.round(b.top), bottom: Math.round(b.bottom), h: Math.round(b.height) }; };
  return {
    iw: innerWidth, ih: innerHeight,
    els: els.map((el) => {
      let p = el.parentElement, chain = [];
      while (p && chain.length < 20) { const cs = getComputedStyle(p); chain.push({ tag: p.tagName, cls: (p.className || "").toString().slice(0, 40), oy: cs.overflowY, sh: p.scrollHeight, ch: p.clientHeight, r: R(p) }); p = p.parentElement; }
      let sc = el.parentElement;
      while (sc && !(sc.scrollHeight > sc.clientHeight + 2 && /auto|scroll/.test(getComputedStyle(sc).overflowY))) sc = sc.parentElement;
      const scr = sc === document.scrollingElement || !sc ? { top: 0, bottom: innerHeight } : sc.getBoundingClientRect();
      const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let t = null, nd;
      while ((nd = w.nextNode())) if (nd.textContent.trim()) t = nd;
      let last = null;
      if (t) { const rg = document.createRange(); rg.selectNodeContents(t); const b = rg.getBoundingClientRect(); last = { top: Math.round(b.top), bottom: Math.round(b.bottom) }; }
      return { el: R(el), lastText: last, sc: sc === document.scrollingElement || !sc ? "doc" : R(sc), scIsEl: sc !== document.scrollingElement && !!sc, scRect: { top: Math.round(scr.top), bottom: Math.round(scr.bottom) }, chain: chain.slice(0, 8) };
    }),
  };
}), null, 1));
await page.cdp("Emulation.clearDeviceMetricsOverride", {});
