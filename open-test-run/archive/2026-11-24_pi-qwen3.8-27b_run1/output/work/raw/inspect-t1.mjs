const task = await taskSpace("UNICC local test T1");
const page = task.page("p1");
await page.goto("https://chatgpt.com/?temporary-chat=true", { timeout: 45000 });
await page.waitForTimeout(6000);
const info = await page.evaluate(() => ({
  url: location.href,
  mainHead: document.querySelector("main")?.innerText.slice(0, 700),
  hasComposer: !!document.querySelector("div.ProseMirror[role=textbox]"),
}));
console.log(JSON.stringify(info, null, 1));
await page.screenshot({ path: "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/local-model-test/work/raw/inspect-T1-home.png", fullPage: true });
console.log("saved inspect-T1-home.png");
