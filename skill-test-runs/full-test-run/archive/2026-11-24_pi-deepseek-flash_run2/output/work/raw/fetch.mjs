// Fetch one URL and dump its text (contact verification research only). No logins, no settings.
const u = "__U__";
const task = await taskSpace("UNICC contact check");
const page = task.page("p1");
await page.goto(u, { timeout: 45000 });
await page.waitForTimeout(2500);
const t = await page.evaluate(() => document.body.innerText.replace(/\n{3,}/g, "\n\n"));
console.log(t.slice(0, 3500));
