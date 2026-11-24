// Test capture strategy: ONE tall-viewport set, one settle wait, then full-page shot. Read-only apart from the PNG.
const fs = await import("node:fs/promises");
const OUT = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/local-model-test/output";
const SP = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/local-model-test/work";
const RUN = process.argv[2] || "AH04-T1-R2";
const task = await taskSpace("UNICC local test T1");
const page = task.page("p1");
const read = () => page.evaluate(() => {
  const nodes = [...document.querySelectorAll('[class*="DilResponseRoot"]')];
  return { n: nodes.length, lens: nodes.map((x) => x.innerText.trim().length), tail: nodes.map((x) => x.innerText.trim().slice(-80)).join("|"), hs: nodes.map((x) => Math.round(x.getBoundingClientRect().height)) };
});
const a = await read();
const t1 = (await fs.readFile(`${SP}/raw/${RUN}-t1.txt`, "utf8")).trim();
const t2 = (await fs.readFile(`${SP}/raw/${RUN}-t2.txt`, "utf8")).trim();
const isIt = a.n === 2 && a.tail.split("|")[0].includes(t1.slice(-70)) && (a.tail.split("|")[1] || "").includes(t2.slice(-70));
console.log("CHAT RUN>>", RUN, "matches tab>>", isIt, JSON.stringify(a.lens));
if (isIt) {
  await page.cdp("Emulation.setDeviceMetricsOverride", { width: 1200, height: 10000, deviceScaleFactor: 0, mobile: false });
  await page.waitForTimeout(2000);
  let settled = false;
  for (let i = 0; i < 4; i++) {
    const x = await read();
    await page.waitForTimeout(1200);
    const y = await read();
    if (x.n === y.n && x.tail === y.tail && y.lens.every((c) => c > 0)) { settled = true; break; }
  }
  console.log("SETTLED>>", settled);
  await page.screenshot({ path: `${OUT}/screenshots/${RUN}.png`, fullPage: true });
  const z = await read();
  console.log("AFTER>>", JSON.stringify(z.lens), "tailmatch>>", z.tail.split("|")[0].includes(t1.slice(-70)) && (z.tail.split("|")[1] || "").includes(t2.slice(-70)));
  await page.cdp("Emulation.clearDeviceMetricsOverride", {});
}
