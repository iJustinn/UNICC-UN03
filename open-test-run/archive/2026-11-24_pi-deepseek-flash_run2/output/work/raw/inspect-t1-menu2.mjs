// Read-only diagnostic 2: open the Personalization popup with a real pointer click and dump it. Escape after; no item selected.
const W = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/local-model-test/work/raw";
const task = await taskSpace("UNICC local test T1");
const page = task.page("p1");
await page.goto("https://chatgpt.com/?temporary-chat=true", { timeout: 45000 });
await page.waitForSelector("div.ProseMirror[role=textbox]", { timeout: 25000 });
await page.waitForTimeout(2500);
await page.cdp("Emulation.setDeviceMetricsOverride", { width: 1400, height: 900, deviceScaleFactor: 0, mobile: false });
await page.waitForTimeout(600);
await page.click('text="Personalization"', { label: "open Personalization menu", timeout: 8000 });
await page.waitForTimeout(1500);
const st = await page.evaluate(() => {
  const btn = [...document.querySelectorAll("button")].find((b) => /^Personali[sz]ation/.test(b.innerText.trim()));
  const vis = (n) => { const r = n.getBoundingClientRect(); return r.width > 2 && r.height > 2; };
  const items = [...document.querySelectorAll("[role=menuitemradio],[role=menuitem],[role=option]")].filter(vis).map((n) => ({ tag: n.tagName, role: n.getAttribute("role"), checked: n.getAttribute("aria-checked"), sel: n.getAttribute("aria-selected"), state: n.getAttribute("data-state"), text: (n.innerText || "").trim().replace(/\n+/g, " | ").slice(0, 120) }));
  const pop = [...document.querySelectorAll("[data-radix-popper-content-wrapper],[role=menu],[role=dialog]")].filter(vis).map((n) => ({ role: n.getAttribute("role"), text: (n.innerText || "").trim().replace(/\n+/g, " | ").slice(0, 300) }));
  return { expanded: btn && btn.getAttribute("aria-expanded"), items, pop };
});
console.log("STATE>>", JSON.stringify(st, null, 1));
await page.screenshot({ path: `${W}/inspect-T1-menu-open.png` });
await page.keyboard.press("Escape");
await page.waitForTimeout(400);
const after = await page.evaluate(() => {
  const btn = [...document.querySelectorAll("button")].find((b) => /^Personali[sz]ation/.test(b.innerText.trim()));
  return { expanded: btn && btn.getAttribute("aria-expanded"), head: document.querySelector("main").innerText.slice(0, 120) };
});
console.log("AFTER>>", JSON.stringify(after));
