// Read-only diagnostic: what does ChatGPT's Temporary-chat header + Personalization menu look like today?
// Opens the menu, dumps its markup, presses Escape. Never selects an item.
const fs = await import("node:fs/promises");
const W = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/local-model-test/work/raw";
const task = await taskSpace("UNICC local test T1");
const page = task.page("p1");
await page.goto("https://chatgpt.com/?temporary-chat=true", { timeout: 45000 });
await page.waitForSelector("div.ProseMirror[role=textbox]", { timeout: 25000 });
await page.waitForTimeout(2500);
const head = await page.evaluate(() => document.querySelector("main").innerText.slice(0, 500));
console.log("HEAD>>", JSON.stringify(head));
const btns = await page.evaluate(() => [...document.querySelectorAll("main button, header button")].map((b) => ({ t: b.innerText.trim().slice(0, 60), al: b.getAttribute("aria-label"), exp: b.getAttribute("aria-expanded") })));
console.log("BUTTONS>>", JSON.stringify(btns, null, 1));
const clicked = await page.evaluate(() => {
  const b = [...document.querySelectorAll("main button, header button")].find((x) => /^Personali[sz]ation/.test(x.innerText.trim()));
  if (!b) return false; b.click(); return true;
});
console.log("CLICKED>>", clicked);
await page.waitForTimeout(1500);
const dump = await page.evaluate(() => {
  const desc = (n) => ({ tag: n.tagName, role: n.getAttribute("role"), checked: n.getAttribute("aria-checked"), sel: n.getAttribute("aria-selected"), state: n.getAttribute("data-state"), text: (n.innerText || "").trim().slice(0, 80), cls: (n.className || "").toString().slice(0, 80) });
  const all = [...document.querySelectorAll("[role=menuitemradio],[role=menuitem],[role=option],[role=menu],[role=dialog],[data-radix-popper-content-wrapper],[data-radix-menu-content]")].map(desc);
  const byText = [...document.querySelectorAll("div,button,li,span")].filter((n) => /^Unpersonali[sz]ed/i.test((n.innerText || "").trim()) && (n.innerText || "").trim().length < 60).slice(0, 8).map(desc);
  return { roles: all.length, all: all.slice(0, 40), byText };
});
console.log("MENU>>", JSON.stringify(dump, null, 1));
await page.screenshot({ path: `${W}/inspect-T1-menu.png` });
await page.keyboard.press("Escape");
await page.waitForTimeout(500);
const after = await page.evaluate(() => document.querySelector("main").innerText.slice(0, 200));
console.log("AFTER>>", JSON.stringify(after));
