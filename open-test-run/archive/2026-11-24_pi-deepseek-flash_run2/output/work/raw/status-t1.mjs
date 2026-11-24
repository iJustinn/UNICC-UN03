// Read-only status check of the T1 space: was anything sent before the abort? No clicks, no typing.
const W = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/local-model-test/work/raw";
const task = await taskSpace("UNICC local test T1");
const page = task.page("p1");
const st = await page.evaluate(() => ({
  url: location.href,
  users: document.querySelectorAll('[data-conversation-role="user"]').length,
  answers: document.querySelectorAll('[class*="DilResponseRoot"]').length,
  composer: (document.querySelector("div.ProseMirror[role=textbox]")?.innerText || "").trim().slice(0, 200),
  head: (document.querySelector("main")?.innerText || "").slice(0, 300),
}));
console.log("T1STATE>>", JSON.stringify(st, null, 1));
await page.screenshot({ path: `${W}/status-T1.png` });
