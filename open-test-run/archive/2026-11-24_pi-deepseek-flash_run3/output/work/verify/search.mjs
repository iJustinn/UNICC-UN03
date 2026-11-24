const task = await taskSpace("UNICC contact check (read only)");
const page = task.page("p1");
const q = globalThis.Q;
await page.goto("https://www.bing.com/search?q=" + encodeURIComponent(q) + "&mkt=en-US&setlang=en");
await page.waitForTimeout(2500);
const txt = await page.evaluate(() => {
  const out = [];
  for (const li of document.querySelectorAll("li.b_algo")) {
    const a = li.querySelector("h2 a"); const p = li.querySelector("p, .b_caption");
    out.push({ t: a ? a.innerText : "", u: a ? a.href : "", s: p ? p.innerText.slice(0, 220) : "" });
  }
  return out.slice(0, 10);
});
console.log(JSON.stringify(txt, null, 1));
console.log("NO_RESULTS", txt.length === 0);
await page.close();
await task.finish({ keep: false });
