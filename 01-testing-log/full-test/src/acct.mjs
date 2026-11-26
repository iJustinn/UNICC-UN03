// usage: prepend globalThis.TARGET = "email"; logs out of Kimi, logs in with TARGET Google account, sets English, checks memory off.
const fs = await import("node:fs/promises");
const SP = "/private/tmp/claude-501/-Users-ijustin-Library-CloudStorage-GoogleDrive-owner-email-redacted-My-Drive-ing-4115-Assignments/6199e755-9994-49ea-af9a-2a72c9b40c59/scratchpad/o4";
const task = await taskSpace("UNICC O4 T2");
const p = task.page("p1");
await p.goto("https://www.kimi.ai/settings/account",{timeout:45000}); await p.waitForTimeout(2500); console.log((await p.evaluate(()=>document.body.innerText)).slice(0,900));
