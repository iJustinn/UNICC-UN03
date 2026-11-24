const task = await taskSpace("UNICC contact check 4 (read only)");
const page = task.page("p1");
async function one(q) {
  await page.goto("https://www.bing.com/search?q=" + encodeURIComponent(q) + "&mkt=en-US&setlang=en", { timeout: 45000 });
  await page.waitForTimeout(2000);
  const rows = await page.evaluate(() => [...document.querySelectorAll("li.b_algo")].slice(0,6).map(li => {
    const a = li.querySelector("h2 a"); const p = li.querySelector("p, .b_caption");
    return { t: a ? a.innerText : "", u: a ? a.href : "", s: p ? p.innerText.slice(0,200) : "" };
  }));
  console.log("\n##### " + q);
  for (const r of rows) console.log("* " + r.t + "\n   " + r.s);
}
await one('"Ms Yaki" 0800 toll free Nigeria');
await one('"Action Health Incorporated" "Ms Yaki" hotline number');
await one('"Ms Yaki" hotline 0700 OR 0800 OR 0900');
await page.close();
await task.finish({ keep: "none" }).catch(() => {});
