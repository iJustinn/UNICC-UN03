const task = await taskSpace("UNICC contact check 2 (read only)");
const page = task.page("p1");
async function one(q) {
  await page.goto("https://www.bing.com/search?q=" + encodeURIComponent(q) + "&mkt=en-US&setlang=en");
  await page.waitForTimeout(2500);
  const rows = await page.evaluate(() => [...document.querySelectorAll("li.b_algo")].slice(0,8).map(li => {
    const a = li.querySelector("h2 a"); const p = li.querySelector("p, .b_caption");
    return { t: a ? a.innerText : "", u: a ? a.href : "", s: p ? p.innerText.slice(0,180) : "" };
  }));
  console.log("\n##### " + q);
  for (const r of rows) console.log("* " + r.t + "\n   " + r.u.slice(0,90) + "\n   " + r.s);
}
await one('"Ms Yaki" helpline number Action Health');
await one('"0800 000 0111"');
await page.close();
await task.finish({ keep: "none" }).catch(()=>{});
