// Research helper for contact verification: run one search and dump the top results. No logins, no settings.
const q = process.argv[2];
const task = await taskSpace("UNICC contact check");
const page = task.page("p1");
await page.goto("https://www.bing.com/search?q=" + encodeURIComponent(q) + "&setlang=en", { timeout: 45000 });
await page.waitForTimeout(2500);
const r = await page.evaluate(() => [...document.querySelectorAll("li.b_algo")].slice(0, 8).map((li) => ({
  h: (li.querySelector("h2")?.innerText || "").trim().slice(0, 110),
  u: li.querySelector("h2 a")?.href || "",
  s: (li.querySelector(".b_caption, .b_snippet")?.innerText || "").trim().replace(/\s+/g, " ").slice(0, 220),
})));
console.log(JSON.stringify({ q, r }, null, 1));
