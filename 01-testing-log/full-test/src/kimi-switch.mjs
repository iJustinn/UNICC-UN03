// usage: prepend globalThis.TARGET = "email"; logs out of Kimi, logs in with TARGET Google account, sets English, checks memory off.
const fs = await import("node:fs/promises");
const SP = "/private/tmp/claude-501/-Users-ijustin-Library-CloudStorage-GoogleDrive-owner-email-redacted-My-Drive-ing-4115-Assignments/6199e755-9994-49ea-af9a-2a72c9b40c59/scratchpad/o4";
const task = await taskSpace("UNICC O4 T2");
const p = task.page("p1");
await p.cdp("Emulation.clearDeviceMetricsOverride", {});
await p.goto("https://www.kimi.ai/settings/account", { timeout: 45000 }); await p.waitForTimeout(2500);
const txt = await p.evaluate(() => document.body.innerText);
if (/Log out|退出登录/.test(txt)) {
  const lo = await p.evaluate(() => [...document.querySelectorAll("button")].filter((b) => /^(Log out|退出登录)$/.test(b.innerText.trim())).map((b) => { const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; }));
  await p.mouse.click(lo[0].x, lo[0].y, { label: "Log out of Kimi" }); await p.waitForTimeout(1200);
  const bs = await p.evaluate(() => [...document.querySelectorAll("button")].filter((b) => /^(Log out|退出登录)$/.test(b.innerText.trim())).map((b) => { const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; }));
  const b = bs[bs.length - 1]; await p.mouse.click(b.x, b.y, { label: "Confirm log out" }); await p.waitForTimeout(2500);
}
await p.goto("https://www.kimi.ai/", { timeout: 45000 }); await p.waitForTimeout(2500);
const lb = await p.evaluate(() => [...document.querySelectorAll("button,a,div")].filter((e) => e.children.length < 3 && /^(登录|Log in)$/.test(e.innerText?.trim())).map((e) => { const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width }; }).filter((b) => b.w > 0 && b.x > 0));
await p.mouse.click(lb[lb.length - 1].x, lb[lb.length - 1].y, { label: "Open Kimi login" }); await p.waitForTimeout(2000);
await p.click(".kimi-checkbox", { label: "Tick Kimi terms box (approved by Justin)" }); await p.waitForTimeout(500);
const gb = await p.evaluate(() => [...document.querySelectorAll("*")].filter((e) => e.children.length < 3 && /^(继续使用 Google 登录|Continue with Google)$/.test(e.innerText?.trim())).map((e) => { const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width }; }).filter((b) => b.w > 0));
await p.mouse.click(gb[gb.length - 1].x, gb[gb.length - 1].y, { label: "Continue with Google" }); await p.waitForTimeout(4000);
const tabs = await task.tabs();
const gt = tabs.find((t) => /accounts\.google\.com/.test(t.url));
if (!gt) throw new Error("Google chooser did not open");
const g = gt.label ? task.page(gt.label) : await task.adopt(gt.page);
const gtxt = await g.evaluate(() => document.body.innerText);
if (/password|Enter your password|Confirm|allow/i.test(gtxt) && !gtxt.includes(globalThis.TARGET)) throw new Error("Google asks for more than choosing an account; stopping");
await g.click(`text=${globalThis.TARGET}`, { label: "Choose Google account" }); await p.waitForTimeout(6000);
await p.goto("https://www.kimi.ai/settings/appearance", { timeout: 45000 }); await p.waitForTimeout(2000);
if (!(await p.evaluate(() => document.body.innerText.includes("Appearance")))) {
  await p.click('text="简体中文"', { label: "Open language dropdown" }); await p.waitForTimeout(800);
  await p.click('text="English"', { label: "Choose English" }); await p.waitForTimeout(2000);
}
await p.goto("https://www.kimi.ai/settings/memory", { timeout: 45000 }); await p.waitForSelector("input.switch-hidden", { timeout: 20000 }).catch(() => {}); await p.waitForTimeout(1000);
if (await p.evaluate(() => document.querySelector("input.switch-hidden")?.checked)) { await p.click("label.switch", { label: "Turn off Kimi memory" }); await p.waitForTimeout(1200); }
const mem = await p.evaluate(() => document.querySelector("input.switch-hidden")?.checked);
await p.goto("https://www.kimi.ai/settings/account", { timeout: 45000 }); await p.waitForTimeout(2000);
const who = (await p.evaluate(() => document.body.innerText)).match(/Linked accounts[\s\S]*?Google\s*\n?(.+)/)?.[1]?.trim();
await fs.writeFile(`${SP}/kimi-account.txt`, `${who} (${globalThis.TARGET})`);
console.log("SWITCHED", who, globalThis.TARGET, "memory on:", mem);
