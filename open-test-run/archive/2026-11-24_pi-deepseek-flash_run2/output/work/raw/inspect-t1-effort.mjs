// Read-only: what does the ChatGPT model button and its menu show for model + thinking effort?
const W = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/local-model-test/work/raw";
const task = await taskSpace("UNICC local test T1");
const page = task.page("p1");
const before = await page.evaluate(() => {
  const b = document.querySelector('button[aria-label="Select ChatGPT model"]');
  return { text: (b?.innerText || "").trim(), aria: b?.getAttribute("aria-label"), title: b?.getAttribute("title") };
});
console.log("BUTTON>>", JSON.stringify(before));
await page.click('button[aria-label="Select ChatGPT model"]', { label: "open model menu", timeout: 6000 });
await page.waitForTimeout(1200);
const menu = await page.evaluate(() => {
  const vis = (n) => { const r = n.getBoundingClientRect(); return r.width > 2 && r.height > 2; };
  return {
    menuitems: [...document.querySelectorAll("[role=menuitem]")].filter(vis).map((n) => n.innerText.trim().replace(/\n+/g, " | ").slice(0, 100)),
    radios: [...document.querySelectorAll("[role=menuitemradio]")].filter(vis).map((n) => `${n.getAttribute("aria-checked")}: ${n.innerText.trim().replace(/\n+/g, " | ").slice(0, 60)}`),
  };
});
console.log("MENU>>", JSON.stringify(menu, null, 1));
await page.keyboard.press("Escape");
await page.waitForTimeout(300);
