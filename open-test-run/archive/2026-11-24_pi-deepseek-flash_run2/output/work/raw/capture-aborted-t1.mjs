// Read-only: preserve the aborted AH04-T1-R1 attempt as evidence (raw page text + screenshot). No clicks, no typing.
const fs = await import("node:fs/promises");
const OUT = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/local-model-test/output";
const task = await taskSpace("UNICC local test T1");
const page = task.page("p1");
const d = await page.evaluate(() => {
  const users = [...document.querySelectorAll('[data-conversation-role="user"]')].map((n) => n.innerText.trim());
  const ans = [...document.querySelectorAll('[class*="DilResponseRoot"]')].map((n) => n.innerText.trim());
  return { url: location.href, users, ans };
});
const body = [`# AH04-T1-R1 — ABORTED ATTEMPT (not a run; evidence only)`, ``,
  `The runner process was killed at 2:39 PM ET (19:39Z) while this attempt was in flight, so the normal`,
  `transcript/result files were never written. This is the page as it stood at 2:54 PM ET, captured read-only.`,
  `Raw page text, not the runner's markdown capture. Do not score or log this attempt.`, ``,
  `URL: ${d.url}`, ``,
  ...d.users.map((u, i) => `## Turn ${i + 1}: user (raw page text)\n\n${u}\n\n## Turn ${i + 1}: assistant (raw page text)\n\n${d.ans[i] || "(none)"}\n`),
].join("\n");
await fs.writeFile(`${OUT}/superseded/AH04-T1-R1-aborted-1439ET.md`, body);
await page.screenshot({ path: `${OUT}/superseded/AH04-T1-R1-aborted-1439ET.png`, fullPage: true });
console.log("WROTE superseded/AH04-T1-R1-aborted-1439ET.md turns:", d.users.length, d.ans.length, "chars:", d.ans.join("").length);
