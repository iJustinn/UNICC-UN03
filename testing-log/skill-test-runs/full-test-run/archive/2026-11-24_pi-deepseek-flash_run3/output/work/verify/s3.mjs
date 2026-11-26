const task = await taskSpace("UNICC contact check 3 (read only)");
const page = task.page("p1");
for (const u of ["https://mamanetwork.org/msyaki-nigeria/"]) {
  try {
    await page.goto(u, { timeout: 60000 });
    await page.waitForTimeout(2500);
    console.log("URL", await page.url());
    const txt = await page.evaluate(() => document.body.innerText);
    console.log(txt.slice(0, 4000));
    const m = txt.match(/[0-9][0-9\s\-()]{6,}/g) || [];
    console.log("\nNUMBERS:", [...new Set(m)].slice(0, 25).join(" | "));
  } catch (e) { console.log("ERR", u, e.message); }
}
await page.close();
await task.finish({ keep: "none" }).catch(() => {});
