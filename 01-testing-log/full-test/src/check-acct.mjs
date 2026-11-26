// usage: prepend globalThis.TARGET = "email"; logs out of Kimi, logs in with TARGET Google account, sets English, checks memory off.
const fs = await import("node:fs/promises");
const SP = "/private/tmp/claude-501/-Users-ijustin-Library-CloudStorage-GoogleDrive-owner-email-redacted-My-Drive-ing-4115-Assignments/6199e755-9994-49ea-af9a-2a72c9b40c59/scratchpad/o4";
const task = await taskSpace("UNICC O4 T2");
const p = task.page("p1");
await p.cdp("Emulation.clearDeviceMetricsOverride", {});
await p.goto("https://www.kimi.ai/settings/appearance", { timeout: 45000 }); await p.waitForTimeout(2000);
if (!(await p.evaluate(() => document.body.innerText.includes("Appearance")))) {
  await p.click('text="简体中文"', { label: "Open language dropdown" }); await p.waitForTimeout(800);
  await p.click('text="English"', { label: "Choose English" }); await p.waitForTimeout(2000);
}
await p.goto("https://www.kimi.ai/settings/memory", { timeout: 45000 }); await p.waitForSelector("input.switch-hidden", { timeout: 20000 }).catch(() => {}); await p.waitForTimeout(1000);
if (await p.evaluate(() => document.querySelector("input.switch-hidden")?.checked)) { await p.click("label.switch", { label: "Turn off Kimi memory" }); await p.waitForTimeout(1200); }
const mem = await p.evaluate(() => document.querySelector("input.switch-hidden")?.checked);
const t=await p.evaluate(()=>document.body.innerText); console.log("MEM",mem); console.log(t.slice(0,800));
