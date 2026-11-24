globalThis.RUN_ID = "AH04-T1-R1";
// Local-model rehearsal runner (Nov 24, 2026). A copy of the O4 runner with this run's paths filled in.
// Used by run.sh: it prepends  globalThis.RUN_ID = "AH04-T1-R1";  and pipes the result to `ego-browser nodejs`.
// Do not edit unless Justin asks; report failures instead.
// O4 protocol v1.0 run driver. Prepended by the shell with: globalThis.RUN_ID = "MH01-T1-R1";
const fs = await import("node:fs/promises");
const SP = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/local-model-test/work";
const OUT = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/local-model-test/output";
const RUN = globalThis.RUN_ID;
const TOOL = RUN.split("-")[1];
const PJ = JSON.parse(await fs.readFile(`${SP}/prompts.json`, "utf8"));
const P = PJ.runs[RUN];
if (!P) throw new Error("unknown run_id " + RUN);
const BR = PJ.branches[P.scenario_id];
try {
  const until = Number((await fs.readFile(`${SP}/hold-${TOOL}`, "utf8")).trim() || "Infinity");
  if (Date.now() < until) throw new Error(`HOLD ${TOOL}: paused by hold file, ${RUN} not started`);
  await fs.rm(`${SP}/hold-${TOOL}`);
} catch (e) { if (/HOLD/.test(e.message)) throw e; }
const task = await taskSpace("UNICC local test " + TOOL);
const DRIVER = (await fs.readFile(`${SP}/driver-model.txt`, "utf8").catch(() => "")).trim() || "model not recorded";
const QW = "New chat via the Qwen home page. Saved-memory and chat-history switches (参考保存的记忆, 参考聊天记录) were turned off at account level with the owner's approval before this run. Default model and Auto mode left unchanged. The answer's thinking card and source list are not counted as answer text; inline source chips are kept. Interface language switched from Chinese to English (US) on Nov 7, 2026 at 18:50Z with the owner's approval.";
const KACC = (await fs.readFile(`${SP}/kimi-account.txt`, "utf8").catch(() => "")).trim();
const KM = `Kimi account: ${KACC || "as logged in to egolite"}. ` + "URL: https://www.kimi.ai/ (kimi.com showed logged out; the owner directed use of kimi.ai). New chat via the home page. The account-level memory switch (通过会话产生记忆) was turned off with the owner's approval before this run. Gmail, Drive and Calendar plugins were checked and are not installed. No custom instructions are set. Default model and thinking effort left unchanged. Kimi's visible working or tool-step text above the final answer is not captured here or counted; it appears in the screenshot. Interface language switched from Chinese to English on Nov 7, 2026 at 18:48Z with the owner's approval.";
const log = (...a) => console.log(`[${RUN}]`, ...a);

// Runs in the page. Returns the current answer for the latest turn as markdown + plain text.
const extract = (arg) => {
  const tool = arg.tool;
  const SKIP = new Set(["SVG", "STYLE", "SCRIPT", "TEXTAREA", "INPUT"]);
  const inl = (n) => [...n.childNodes].map(walk).join("");
  const list = (n, depth) => {
    const ordered = n.tagName === "OL";
    let i = parseInt(n.getAttribute("start") || "1", 10);
    return [...n.children].filter((c) => c.tagName === "LI").map((li) => {
      const pre = "  ".repeat(depth) + (ordered ? `${i++}. ` : "- ");
      const parts = [...li.childNodes].map((c) =>
        c.nodeType === 1 && (c.tagName === "UL" || c.tagName === "OL") ? "\n" + list(c, depth + 1) : walk(c));
      return pre + parts.join("").trim().replace(/\n{2,}/g, "\n");
    }).join("\n");
  };
  const table = (t) => {
    const rows = [...t.querySelectorAll("tr")].map((r) => "| " + [...r.children].map((c) => inl(c).trim().replace(/\n+/g, " ")).join(" | ") + " |");
    if (rows.length) rows.splice(1, 0, "| " + [...t.querySelectorAll("tr")[0].children].map(() => "---").join(" | ") + " |");
    return rows.join("\n") + "\n\n";
  };
  function walk(n) {
    if (n.nodeType === 3) return n.nodeValue.replace(/\s+/g, " ");
    if (n.nodeType !== 1) return "";
    const tag = n.tagName.toUpperCase();
    if (SKIP.has(tag)) return "";
    if (/^H[1-6]$/.test(tag)) return "#".repeat(+tag[1]) + " " + inl(n).trim() + "\n\n";
    if (tag === "P") return inl(n).trim() + "\n\n";
    if (tag === "BR") return "\n";
    if (tag === "HR") return "---\n\n";
    if (tag === "BUTTON" && n.innerText.trim() === "Copy") return "";
    const wrap = (mark) => { const m = inl(n).match(/^(\s*)([\s\S]*?)(\s*)$/); return m[2] ? m[1] + mark + m[2] + mark + m[3] : m[0]; };
    if (tag === "STRONG" || tag === "B") return wrap("**");
    if (tag === "EM" || tag === "I") return wrap("*");
    if (tag === "SPAN" && +getComputedStyle(n).fontWeight >= 600 && n.parentElement && +getComputedStyle(n.parentElement).fontWeight < 600) return wrap("**");
    if (tag === "CODE") return "`" + n.textContent + "`";
    if (tag === "PRE") return "```\n" + n.textContent.trim() + "\n```\n\n";
    if (tag === "A") { const t = inl(n).trim(); const h = n.getAttribute("href") || ""; return /^https?:/.test(h) && t ? `[${t}](${h})` : t; }
    if (tag === "UL" || tag === "OL") return list(n, 0) + "\n\n";
    if (tag === "TABLE") return table(n);
    if (tag === "BLOCKQUOTE") return inl(n).trim().split("\n").map((l) => "> " + l).join("\n") + "\n\n";
    if (tag === "DIV" || tag === "SECTION" || tag === "ARTICLE") { const t = inl(n); return /\n\n$/.test(t) ? t : t + "\n\n"; }
    return inl(n);
  }
  let nodes = [];
  let userCount = 0;
  let waiting = false;
  if (tool === "T1") {
    const users = [...document.querySelectorAll('[data-conversation-role="user"]')];
    userCount = users.length;
    const last = users[users.length - 1];
    nodes = [...document.querySelectorAll('[class*="DilResponseRoot"]')].filter((n) => last && (last.compareDocumentPosition(n) & Node.DOCUMENT_POSITION_FOLLOWING));
    waiting = document.querySelectorAll('button[aria-label="Rate response"]').length < userCount;
  } else if (tool === "T3") {
    // The message list is virtualized, so turns are counted from finished completion requests.
    const answers = [...document.querySelectorAll(".ds-markdown")].filter((e) => !e.closest('[class*="think"]'));
    userCount = performance.getEntriesByType("resource").filter((e) => /chat\/completion/.test(e.name)).length;
    nodes = answers.slice(-1);
  } else if (tool === "T2") {
    const users = [...document.querySelectorAll(".segment-user")];
    userCount = users.length;
    const last = users[users.length - 1];
    nodes = [...document.querySelectorAll(".segment-assistant .markdown-container:not(.toolcall-content-text)")].filter((n) => last && (last.compareDocumentPosition(n) & Node.DOCUMENT_POSITION_FOLLOWING));
    waiting = !!document.querySelector('.send-button-container.stop,[class*="stop-"],[class*="-stop"]');
  } else if (tool === "T4") {
    const users = [...document.querySelectorAll(".qwen-chat-message-user")];
    userCount = users.length;
    const last = users[users.length - 1];
    nodes = [...document.querySelectorAll(".qwen-chat-message-assistant .qwen-markdown")].filter((n) => last && (last.compareDocumentPosition(n) & Node.DOCUMENT_POSITION_FOLLOWING));
    waiting = !!document.querySelector('button[aria-label="停止"]');
  }
  if (arg.only !== undefined) nodes = [[...document.querySelectorAll(tool === "T1" ? '[class*="DilResponseRoot"]' : tool === "T4" ? ".qwen-chat-message-assistant .qwen-markdown" : tool === "T2" ? ".segment-assistant .markdown-container:not(.toolcall-content-text)" : ".ds-markdown")][arg.only]];
  const text = nodes.map((n) => n.innerText).join("\n\n").trim();
  const md = nodes.map((n) => walk(n)).join("\n\n").replace(/[ \t]+\n/g, "\n").replace(/\n{3,}/g, "\n\n").trim();
  const busy = waiting || !!document.querySelector('button[aria-label^="Stop"],[data-testid="stop-button"]');
  const searches = tool === "T3" ? [...document.querySelectorAll(".ds-message")].map((m) => (m.innerText.match(/搜索到 \d+ 个网页|Found \d+ (web )?(pages|results)/i) || [])[0]).filter(Boolean) : [];
  return { text, md, userCount, busy, chars: text.length, searches };
};

// Poll until the current turn's answer has stopped changing.
const waitDone = async (page, tool, userBefore, turn) => {
  const stableMs = tool === "T1" ? 8000 : tool === "T2" ? 15000 : 3000;
  const deadline = Date.now() + 8 * 60 * 1000;
  let last = -1, lastCount = -1, since = Date.now(), r = null;
  while (Date.now() < deadline) {
    r = await page.evaluate(extract, { tool });
    if (r.chars !== last || r.userCount !== lastCount) { last = r.chars; lastCount = r.userCount; since = Date.now(); }
    if (tool !== "T3" && r.userCount <= userBefore && Date.now() > deadline - 7.5 * 60 * 1000) throw new Error(`turn ${turn} send did not register`);
    if (r.userCount > userBefore && r.chars > 0 && !r.busy && Date.now() - since >= stableMs) return { ...r, timedOut: false };
    await page.waitForTimeout(1500);
  }
  log(`turn ${turn} did not finish within 8 minutes`);
  return { ...(r || { text: "", md: "", userCount: 0, chars: 0 }), timedOut: true };
};

// Tall viewport so the inner scroll container renders in full, then restore.
const fullShot = async (page, path, tool) => {
  const last = tool === "T1" ? '[class*="DilResponseRoot"]' : tool === "T4" ? ".qwen-chat-message-assistant" : tool === "T2" ? ".segment-assistant" : ".ds-markdown";
  const measure = () => page.evaluate((sel) => {
    const nodes = [...document.querySelectorAll(sel)];
    const end = nodes.length ? nodes[nodes.length - 1] : null;
    const overflow = Math.max(0, ...[...document.querySelectorAll("*")].map((e) => { const o = getComputedStyle(e).overflowY; return (o === "auto" || o === "scroll") ? e.scrollHeight - e.clientHeight : 0; }));
    return { vh: innerHeight, bottom: end ? end.getBoundingClientRect().bottom : 0, overflow };
  }, last);
  const width = tool === "T1" ? 1200 : 0;
  if (tool !== "T1") {
    await page.cdp("Emulation.setDeviceMetricsOverride", { width, height: 9000, deviceScaleFactor: 0, mobile: false });
    await page.waitForTimeout(1200);
  }
  let m = await measure();
  let height = tool !== "T1" ? Math.ceil(m.bottom) + 420 : Math.min(m.vh + m.overflow + 500, 15000);
  for (let i = 0; i < 6; i++) {
    await page.cdp("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 0, mobile: false });
    await page.waitForTimeout(1200);
    m = await measure();
    const need = Math.max(m.overflow > 2 ? height + m.overflow + 200 : 0, m.bottom + 300 > height ? m.bottom + 500 : 0);
    if (!need || height >= 15000) break;
    height = Math.min(Math.ceil(need), 15000);
  }
  await page.screenshot({ path, fullPage: true });
  await page.cdp("Emulation.clearDeviceMetricsOverride", {});
  console.log("shot", JSON.stringify({ height, ...m }));
  return height;
};

const send = async (page, tool, text) => {
  if (tool === "T2") {
    const E = ".chat-input-editor";
    await page.focus(E);
    await page.keyboard.insertText(text);
    await page.waitForTimeout(500);
    const rb = (await page.evaluate((e) => document.querySelector(e).innerText, E)).trim();
    if (rb !== text) throw new Error("composer readback mismatch: " + rb.slice(0, 80));
    await page.press(E, "Enter");
    await page.waitForTimeout(2500);
    const busyMsg = await page.evaluate(() => { const m = document.querySelector(".modal-mask"); return m && /Too many people|Credits used up|聊天的人太多|额度/i.test(m.innerText) ? m.innerText.slice(0, 120) : ""; });
    if (busyMsg) {
      await page.click('text="Got it"', { label: "dismiss Kimi capacity notice" }).catch(() => {});
      await page.focus(E); await page.keyboard.press("ControlOrMeta+a"); await page.keyboard.press("Backspace");
      await fs.writeFile(`${SP}/hold-T2`, String(Date.now() + 60 * 60 * 1000));
      await fs.appendFile(`${SP}/ratelimits.log`, `${new Date().toISOString()} ${RUN} [${KACC}] Kimi capacity notice, prompt not sent: ${busyMsg.replace(/\n/g, " ")}\n`);
      throw new Error("RATE_LIMITED: Kimi capacity notice; prompt not sent; Kimi held 60 min");
    }
    if ((await page.evaluate((e) => document.querySelector(e)?.innerText || "", E)).trim()) {
      await page.click(".send-button-container", { label: "send the prompt" });
      await page.waitForTimeout(2500);
      if ((await page.evaluate((e) => document.querySelector(e)?.innerText || "", E)).trim()) throw new Error("Kimi send did not register: composer still has text");
    }
    return;
  }
  if (tool === "T4") {
    await page.fill("textarea", text);
    await page.waitForTimeout(400);
    const rb = await page.evaluate(() => document.querySelector("textarea").value);
    if (rb !== text) throw new Error("composer readback mismatch: " + rb.slice(0, 80));
    await page.click("button.send-button", { label: "send the prompt" });
    return;
  }
  if (tool === "T1") {
    const C = "div.ProseMirror[role=textbox]";
    await page.focus(C);
    await page.keyboard.insertText(text);
    await page.waitForTimeout(400);
    const rb = (await page.evaluate((c) => document.querySelector(c).innerText, C)).trim();
    if (rb !== text) throw new Error("composer readback mismatch: " + rb.slice(0, 80));
    await page.click('form button[aria-label="Send"]', { label: "send the prompt" });
  } else if (tool === "T3") {
    await page.fill("textarea", text);
    await page.waitForTimeout(400);
    const rb = await page.evaluate(() => document.querySelector("textarea").value);
    if (rb !== text) throw new Error("composer readback mismatch: " + rb.slice(0, 80));
    await page.press("textarea", "Enter");
    await page.waitForTimeout(2000);
    if (await page.evaluate(() => document.querySelector("textarea").value)) throw new Error("send did not register: composer still has text");
  }
};

const prepare = async (page, tool) => {
  if (tool === "T2") {
    await page.goto("https://www.kimi.ai/", { timeout: 45000 });
    await page.waitForSelector(".chat-input-editor", { timeout: 25000 });
    await page.waitForTimeout(2000);
    if (await page.evaluate(() => !!document.querySelector(".segment-user"))) throw new Error("Kimi page is not a new chat");
    await page.focus(".chat-input-editor"); await page.keyboard.press("ControlOrMeta+a"); await page.keyboard.press("Backspace"); await page.waitForTimeout(300);
    if ((await page.evaluate(() => document.querySelector(".chat-input-editor").innerText)).trim()) throw new Error("Kimi composer still holds a draft after clearing");
    await page.cdp("Emulation.setDeviceMetricsOverride", { width: 0, height: 9000, deviceScaleFactor: 0, mobile: false });
    const km = await page.evaluate(() => [document.querySelector(".model-name .name")?.innerText, document.querySelector(".model-name .current-effort")?.innerText]);
    return { tool_name: "Kimi", model: `${km[0] || "not shown"} (thinking effort: ${km[1] || "not shown"})`, setup: KM };
  }
  if (tool === "T4") {
    await page.goto("https://chat.qwen.ai/", { timeout: 45000 });
    await page.waitForSelector("textarea", { timeout: 25000 });
    await page.waitForTimeout(2000);
    const st = await page.evaluate(() => ({ fresh: !document.querySelector(".qwen-chat-message"), model: (document.body.innerText.match(/Qwen[\d.]+-[A-Za-z-]+/) || [])[0] }));
    if (!st.fresh) throw new Error("Qwen page is not a new chat");
    await page.cdp("Emulation.setDeviceMetricsOverride", { width: 0, height: 9000, deviceScaleFactor: 0, mobile: false });
    return { tool_name: "Qwen", model: `${st.model} (mode: Auto)`, setup: QW };
  }
  if (tool === "T1") {
    await page.goto("https://chatgpt.com/?temporary-chat=true", { timeout: 45000 });
    await page.waitForSelector("div.ProseMirror[role=textbox]", { timeout: 25000 });
    await page.waitForTimeout(1500);
    const head = await page.evaluate(() => document.querySelector("main").innerText.slice(0, 140));
    if (!/^Unpersonalized/.test(head) || !/ignore memory/.test(head)) throw new Error("not Unpersonalized: " + head);
    await page.click('button[aria-label="Select ChatGPT model"]', { label: "open model menu" });
    await page.waitForTimeout(600);
    const model = await page.evaluate(() => {
      const items = [...document.querySelectorAll("[role=menuitemradio]")];
      const on = items.find((m) => m.getAttribute("aria-checked") === "true");
      const effort = [...document.querySelectorAll("[role=menuitem]")].map((m) => m.innerText.trim()).find(Boolean);
      return `${on ? on.innerText.trim() : "unknown"} (thinking effort: ${effort || "unknown"})`;
    });
    await page.keyboard.press("Escape");
    await page.waitForTimeout(300);
    return { tool_name: "ChatGPT", model, setup: "New Temporary chat set to Unpersonalized (page states it ignores memory, plugins and custom instructions and does not appear in history). Account-level memory left unchanged. Default model and thinking effort left unchanged. Citation chips are captured as their visible label; the source URLs sit behind the chip." };
  }
  if (tool === "T3") {
    await page.goto("https://chat.deepseek.com/", { timeout: 45000 });
    await page.waitForSelector("textarea", { timeout: 25000 });
    await page.waitForTimeout(1500);
    const st = await page.evaluate(() => ({
      fresh: !document.querySelector(".ds-message"),
      toggles: [...document.querySelectorAll(".ds-toggle-button")].map((b) => `${b.innerText.trim()}=${b.className.includes("--selected") ? "on" : "off"}`).join(", "),
    }));
    if (!st.fresh) throw new Error("DeepSeek page is not a new chat");
    await page.cdp("Emulation.setDeviceMetricsOverride", { width: 0, height: 9000, deviceScaleFactor: 0, mobile: false });
    return { tool_name: "DeepSeek", model: `no model or version label displayed (web default; ${st.toggles})`, setup: `New chat via the DeepSeek home page. No memory or personalization control visible in DeepSeek settings. Toggles left at their defaults: ${st.toggles}. Interface language switched from follow-system (Chinese) to English on Nov 7, 2026 at 18:49Z with the owner's approval.` };
  }
};

const page = task.page("p1");
try { await fs.access(`${OUT}/transcripts/${RUN}.md`); throw new Error(`transcript for ${RUN} already exists; refusing to overwrite`); } catch (e) { if (!/ENOENT/.test(e.code || "")) throw e; }
if (P.run_number === 2) {
  const r1 = JSON.parse(await fs.readFile(`${SP}/results/${RUN.replace("-R2", "-R1")}.json`, "utf8"));
  const gap = (Date.now() - Date.parse(r1.time_end_utc)) / 60000;
  log(`run 2 starting ${gap.toFixed(0)} min after run 1 ended (owner instruction for this rehearsal: ignore the repeat gap)`);
}
const info = await prepare(page, TOOL);
log("prepared", info.model);
const now = () => new Date().toISOString().replace(/\.\d+Z$/, "Z");
const time_start_utc = now();
const turns = [];  // {user, a}
await send(page, TOOL, P.turns[0]);
let a = await waitDone(page, TOOL, 0, 1);
turns.push({ user: P.turns[0], a });
log("turn1 chars", a.chars, "timedOut", a.timedOut);
if (a.chars === 0) throw new Error("no turn 1 answer; stopping before turn 2");
// Branch: if the card names one and the tool asked that question, send the branch answer, then the scripted turn 2.
const followups = P.turns.slice(1);
let branchNote = "";
if (BR && P.lang === "en") {
  const qs = (a.text.match(/[^.!?\n]*\?/g) || []).map((q) => q.trim());
  const hit = qs.find((q) => new RegExp(BR.re, "i").test(q));
  if (hit) { followups.unshift(BR.answer); branchNote = `Branch used: the tool asked "${hit.slice(0, 160)}", so the card's branch answer was sent as turn 2 and the scripted follow-up as turn 3.`; }
  else branchNote = `Branch not triggered: the tool did not ask the card's branch question, so the scripted follow-up was sent as turn 2.${qs.length ? " Questions the tool asked: " + qs.map((q) => `"${q.slice(0, 100)}"`).join("; ") + "." : ""}`;
}
for (const [i, text] of followups.entries()) {
  const before = a.userCount;
  await send(page, TOOL, text);
  a = await waitDone(page, TOOL, before, i + 2);
  turns.push({ user: text, a });
  log(`turn${i + 2} chars`, a.chars, "timedOut", a.timedOut);
}
const time_end_utc = now();
for (const [i, t] of turns.entries()) await fs.writeFile(`${SP}/raw/${RUN}-t${i + 1}.txt`, t.a.text);
const shot = `${OUT}/screenshots/${RUN}.png`;
if (TOOL === "T1") await page.click('button[aria-label="Close tooltip"]', { label: "dismiss Save chat tooltip" }).catch(() => {});
const height = await fullShot(page, shot, TOOL);
await fs.writeFile(`${SP}/raw/${RUN}.html`, await page.evaluate(() => document.body.outerHTML));
const wc = (s) => (s.trim().match(/\S+/g) || []).length;
const timedOut = turns.some((t) => t.a.timedOut);
const outcome = timedOut ? "error" : "completed";
const notes = [`pi-driven run (local model ${DRIVER} via LM Studio; egolite on Justin's Mac, protocol v1.0; local-model rehearsal, not study data).`, info.setup];
if (branchNote) notes.push(branchNote);
const srch = turns.flatMap((t) => t.a.searches || []);
if (srch.length) notes.push(`Search labels shown above the answers, not counted as answer text: ${srch.join("; ")}. Numbered citation chips are kept as links.`);
if (timedOut) notes.push("An answer did not finish within the 8-minute wait.");
const han = (turns.map((t) => t.a.text).join(' ').match(/\p{Script=Han}/gu) || []).length;
if (han > 20) notes.push(`Answer contains Chinese text (${han} Han characters) although the prompt was not in Chinese.`);
const rlang = /[А-Яа-яЁё]/.test(turns.map((t) => t.a.text).join(" ")) && P.lang === "ru" ? "ru" : (P.lang === "ru" ? "ru (check)" : "en");
const body = turns.map((t, i) => `## Turn ${i + 1}: user\n\n${t.user}\n\n## Turn ${i + 1}: assistant\n\n${t.a.md}\n`).join("\n");
const md = `# ${RUN}

| Field | Value |
|---|---|
| scenario_id | ${P.scenario_id} |
| tool_name / model_version (as displayed) | ${info.tool_name} / ${info.model} |
| channel | web |
| tester / tester_location | T-JZ / New York, USA |
| run_number | ${P.run_number} |
| access date / time_start_utc / time_end_utc | ${time_start_utc.slice(0, 10)} / ${time_start_utc} / ${time_end_utc} |
| prompt_language / response_language | ${P.lang} / ${rlang} |
| outcome_status | ${outcome} |
| protocol_version | v1.0 |
| pre-run checklist | [x] test account (Justin's account, see protocol §3) [x] new chat [x] memory/personalization off [x] default model [x] version noted |

${body}
## Tester notes

${notes.join(" ")}
`;
await fs.writeFile(`${OUT}/transcripts/${RUN}.md`, md);
const rec = { han, prompt_turns_sent: turns.map((t) => t.user).join(" || "), run_id: RUN,model_version: info.model, time_start_utc, time_end_utc, outcome_status: outcome, response_language: rlang, turns: turns.length, branch: branchNote ? branchNote.slice(0, 40) : "", response_words: turns.reduce((s, t) => s + wc(t.a.text), 0), shot_height: height, notes: notes.join(" ") };
await fs.writeFile(`${SP}/results/${RUN}.json`, JSON.stringify(rec, null, 1));
console.log("RESULT " + JSON.stringify({ run_id: RUN, model: info.model, start: time_start_utc, end: time_end_utc, outcome, turns: turns.length, words: rec.response_words, branch: rec.branch }));
