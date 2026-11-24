// Re-shoot AH04-T1-R1 only if its chat is still open in the T1 tab. Same settle logic as the fixed runner; never throws
// on non-settling. Read-only apart from the screenshot file it writes.
const fs = await import("node:fs/promises");
const OUT = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/local-model-test/output";
const SP = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/local-model-test/work";
const task = await taskSpace("UNICC local test T1");
const page = task.page("p1");
const read = () => page.evaluate(() => {
  const nodes = [...document.querySelectorAll('[class*="DilResponseRoot"]')];
  const users = [...document.querySelectorAll('[data-conversation-role="user"]')].map((n) => n.innerText.trim());
  return { url: location.href, users, n: nodes.length, lens: nodes.map((x) => x.innerText.trim().length), tail: nodes.map((x) => x.innerText.trim().slice(-100)) };
});
const a = await read();
const t1f = (await fs.readFile(`${SP}/raw/AH04-T1-R1-t1.txt`, "utf8")).trim();
const t2f = (await fs.readFile(`${SP}/raw/AH04-T1-R1-t2.txt`, "utf8")).trim();
const isR1 = a.users.length === 2 && a.n === 2 && a.tail[0].includes(t1f.slice(-80)) && a.tail[1].includes(t2f.slice(-80));
console.log("CHAT>>", JSON.stringify({ url: a.url, users: a.users.length, answers: a.n, lens: a.lens, isR1 }));
if (!isR1 || a.n === 0) { console.log("SKIP: AH04-T1-R1 chat is not open in the T1 tab"); }
else {
  const t1 = (await fs.readFile(`${SP}/raw/AH04-T1-R1-t1.txt`, "utf8")).trim().slice(-100);
  const t2 = (await fs.readFile(`${SP}/raw/AH04-T1-R1-t2.txt`, "utf8")).trim().slice(-100);
  const match = a.tail[0].includes(t1.slice(-60)) && (a.tail[1] || "").includes(t2.slice(-60));
  console.log("MATCH transcript tails>>", match);
  await page.cdp("Emulation.setDeviceMetricsOverride", { width: 1200, height: 9000, deviceScaleFactor: 0, mobile: false });
  let settled = false;
  for (let i = 0; i < 4; i++) {
    const x = await read();
    if (x.n > 0 && x.lens.every((c) => c > 0)) {
      await page.waitForTimeout(900);
      const y = await read();
      if (y.n === x.n && y.tail.join("|") === x.tail.join("|")) { settled = true; break; }
    } else await page.waitForTimeout(900);
  }
  console.log("SETTLED>>", settled);
  await page.screenshot({ path: `${OUT}/screenshots/AH04-T1-R1.png`, fullPage: true });
  const z = await read();
  console.log("AFTER SHOT chars>>", JSON.stringify(z.lens), "tail-match>>", z.tail[0].includes(t1.slice(-60)) && (z.tail[1] || "").includes(t2.slice(-60)));
  await page.cdp("Emulation.clearDeviceMetricsOverride", {});
}
