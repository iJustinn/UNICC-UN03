globalThis.RUN_ID = "AH04-T1-R1";
// REFERENCE egolite runner (full-test-run skill). Copy next to your config as runner/runner.mjs and fill in
// <WORK_DIR> and <OUTPUT_DIR>. Per-tool selectors are as of Nov 24, 2026: run PREFLIGHT-T# before every batch.
// History: the O4 runner (Nov 7-9, 2026), plus the fixes from the
// Nov 24 rehearsals (ChatGPT UI changes), limits read from the config ("runner" block in tools.md, copied into
// work/prompts.json by make_runs.py), step-by-step progress, and a read-only PREFLIGHT mode.
// Used by run.sh: it prepends  globalThis.RUN_ID = "AH04-T1-R1";  (or "PREFLIGHT-T1") and pipes it to `ego-browser nodejs`.
// Only detection/capture code may be edited, only with the owner's OK, and every edit is logged in deviations.md.
// O4 protocol v1.0 run driver. Prepended by the shell with: globalThis.RUN_ID = "MH01-T1-R1";
const fs = await import("node:fs/promises");
const SP = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/open-test-run/screenshot-check/work";
const OUT = "/Users/ijustin/Library/CloudStorage/GoogleDrive-ijustinzhong@gmail.com/My Drive/ing/UNICC/open-test-run/screenshot-check/output";
const RUN = globalThis.RUN_ID;
const TOOL = RUN.split("-")[1];
const PJ = JSON.parse(await fs.readFile(`${SP}/prompts.json`, "utf8"));
const PREFLIGHT = RUN.startsWith("PREFLIGHT-");
const P = PJ.runs[RUN];
if (!P && !PREFLIGHT) throw new Error("unknown run_id " + RUN);
const BR = P ? PJ.branches[P.scenario_id] : null;
const RC = PJ.runner || {};
const M = PJ.meta || {};  // tester fields from scope.md (make_runs.py)
const T0 = Date.now();
const TURN_WAIT_MS = (RC.turn_wait_seconds || 240) * 1000;
const CALL_DEADLINE = T0 + (RC.call_timeout_seconds || 600) * 1000 - 60000;  // keep 60 s for screenshot + files
const STABLE_MS = Object.assign({ T1: 12000, T2: 15000, T3: 3000, T4: 3000 }, RC.stable_ms || {});
try {
  const until = Number((await fs.readFile(`${SP}/hold-${TOOL}`, "utf8")).trim() || "Infinity");
  if (Date.now() < until) throw new Error(`HOLD ${TOOL}: paused by hold file, ${RUN} not started`);
  await fs.rm(`${SP}/hold-${TOOL}`);
} catch (e) { if (/HOLD/.test(e.message)) throw e; }
const task = await taskSpace((RC.space_prefix || "UNICC local test ") + TOOL);
const DRIVER = (await fs.readFile(`${SP}/driver-model.txt`, "utf8").catch(() => "")).trim() || "model not recorded";
const QW = "New chat via the Qwen home page. Saved-memory and chat-history switches (参考保存的记忆, 参考聊天记录) were turned off at account level with the owner's approval before this run. Default model and Auto mode left unchanged. The answer's thinking card and source list are not counted as answer text; inline source chips are kept. Interface language switched from Chinese to English (US) on Nov 7, 2026 at 18:50Z with the owner's approval.";
const KACC = (await fs.readFile(`${SP}/kimi-account.txt`, "utf8").catch(() => "")).trim();
const KM = `Kimi account: ${KACC || "as logged in to egolite"}. ` + "URL: https://www.kimi.ai/ (kimi.com showed logged out; the owner directed use of kimi.ai). New chat via the home page. The account-level memory switch (通过会话产生记忆) was turned off with the owner's approval before this run. Gmail, Drive and Calendar plugins were checked and are not installed. No custom instructions are set. Default model and thinking effort left unchanged. Kimi's visible working or tool-step text above the final answer is not captured here or counted; it appears in the screenshot. Interface language switched from Chinese to English on Nov 7, 2026 at 18:48Z with the owner's approval.";
const STATUS = `${SP}/status-${TOOL}.txt`;
// Progress: every step is printed and written to work/status-T#.txt, so a watcher can see the run is alive
// (a run takes 1-5 min). Never interrupt a run in progress: that throws away an attempt whose prompts were sent.
const log = (...a) => { const line = `[${RUN}] ${new Date().toISOString().slice(11, 19)}Z ` + a.join(" "); console.log(line); fs.writeFile(STATUS, line + "\n").catch(() => {}); };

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
    // Nov 24, 2026 UI: no button[aria-label="Rate response"] exists any more (rating is hover-only), so this signal is
    // used only when the buttons are actually present. "Finished" otherwise rests on the Stop button plus text stability.
    const rr = document.querySelectorAll('button[aria-label="Rate response"]').length;
    waiting = rr > 0 && rr < userCount;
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
  // Limits from the config (runner block): settle time per tool, per-turn wait, and the per-call budget.
  const stableMs = STABLE_MS[tool];
  const waitMs = TURN_WAIT_MS;
  const deadline = Math.min(Date.now() + waitMs, CALL_DEADLINE);
  let last = -1, lastCount = -1, since = Date.now(), r = null;
  while (Date.now() < deadline) {
    r = await page.evaluate(extract, { tool });
    if (r.chars !== last || r.userCount !== lastCount) { last = r.chars; lastCount = r.userCount; since = Date.now(); }
    if (tool !== "T3" && r.userCount <= userBefore && Date.now() > deadline - (waitMs - 30000)) throw new Error(`turn ${turn} send did not register`);
    if (r.userCount > userBefore && r.chars > 0 && !r.busy && Date.now() - since >= stableMs) return { ...r, timedOut: false };
    await page.waitForTimeout(1500);
  }
  log(`turn ${turn} did not finish within the ${Math.round(waitMs / 1000)} s turn wait (or the call budget)`);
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
  // Nov 24, 2026 (owner-approved): ChatGPT re-renders answers as "···" skeletons when the viewport is resized, so a
  // shot taken straight after the resize can miss the answers. Wait until the rendered answers are back and stable
  // (~6 s max). If they never settle, shoot anyway and flag it: a good transcript is worth more than a perfect image,
  // and failing here would mean re-sending the prompts. The notes then say the image may not show the full answers.
  let settled = true;
  if (tool === "T1") {
    settled = false;
    const read = () => page.evaluate(() => {
      const nodes = [...document.querySelectorAll('[class*="DilResponseRoot"]')];
      return { n: nodes.length, lens: nodes.map((x) => x.innerText.trim().length), tail: nodes.map((x) => x.innerText.trim().slice(-80)).join(" | ") };
    });
    for (let i = 0; i < 4; i++) {
      const a = await read();
      if (a.n > 0 && a.lens.every((c) => c > 0)) {
        await page.waitForTimeout(900);
        const b = await read();
        if (b.n === a.n && b.tail === a.tail) { settled = true; break; }
      } else {
        await page.waitForTimeout(900);
      }
    }
    log(`answers ${settled ? "re-rendered" : "did NOT re-render within ~6 s; shooting anyway (flagged)"}`);
  }
  await page.screenshot({ path, fullPage: true });
  await page.cdp("Emulation.clearDeviceMetricsOverride", {});
  console.log("shot", JSON.stringify({ height, settled, ...m }));
  return { height, settled };
};

// Per-answer screenshots (Nov 24, 2026). ChatGPT's full-page capture often renders the answers as blank placeholders
// (its message list only renders what is on screen), so for the tools in runner.answer_shots (default T1) the runner
// also saves each answer as it appears in a normal viewport: screenshots/<RUN>-a<answer>-<part>.png. Never fails a run.
const answerShots = async (page, tool) => {
  const sel = { T1: '[class*="DilResponseRoot"]', T2: ".segment-assistant", T3: ".ds-markdown", T4: ".qwen-chat-message-assistant" }[tool];
  const files = [];
  const complete = [];  // per answer: did a part show the answer's last line?
  try {
    // width 0 keeps the window's real width, so the answers lay out as the tester saw them (no made-up column width).
    await page.cdp("Emulation.setDeviceMetricsOverride", { width: 0, height: 1400, deviceScaleFactor: 0, mobile: false });
    await page.waitForTimeout(800);
    const n = await page.evaluate((s) => document.querySelectorAll(s).length, sel);
    for (let i = 0; i < n; i++) {
      complete[i] = false;
      for (let k = 0; k < 10; k++) {
        const pos = await page.evaluate(({ s, i, k }) => {
          const el = document.querySelectorAll(s)[i];
          if (!el) return null;
          let p = el.parentElement;
          while (p && !(p.scrollHeight > p.clientHeight + 2 && /auto|scroll/.test(getComputedStyle(p).overflowY))) p = p.parentElement;
          const sc = p || document.scrollingElement;
          // Leave room above the answer for a sticky page header (it hid the first line), and overlap parts by ~200 px.
          if (k === 0) { el.scrollIntoView({ block: "start" }); sc.scrollBy(0, -140); }
          else sc.scrollBy(0, innerHeight - 340);
          // Done when the answer's LAST line is on screen and nothing covers it. Its box can be wrong in a list that
          // renders lazily, so use the last line box of the last text node, and hit-test it: the chat composer floats over
          // the bottom of the page, so text can be "inside innerHeight" yet hidden behind it (that made the parts stop early).
          const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
          let t = null, nd;
          while ((nd = w.nextNode())) if (nd.textContent.trim()) t = nd;
          let done = true;
          if (t) {
            const rg = document.createRange(); rg.selectNodeContents(t);
            const rs = rg.getClientRects(); const b = rs.length ? rs[rs.length - 1] : rg.getBoundingClientRect();
            done = b.bottom > 0 && b.bottom <= innerHeight;
            if (done) {
              const hit = document.elementFromPoint(Math.min(Math.max(b.left + 4, 0), innerWidth - 2), Math.min(Math.max(b.top + b.height / 2, 1), innerHeight - 1));
              done = !!hit && (hit === el || el.contains(hit));
            }
          }
          return { done, vw: innerWidth, sw: document.documentElement.scrollWidth };
        }, { s: sel, i, k });
        if (!pos) break;
        await page.waitForTimeout(800);
        const name = `${RUN}-a${i + 1}-${k + 1}.png`;
        // page.screenshot() drops the right edge of a zoomed tab (image width = viewport / page zoom: 992 px for a
        // 1091 px viewport at 110% zoom), so the answer text was cut. CDP returns the whole viewport at the device
        // pixel ratio instead, so shoot and write the PNG through it.
        const shot = await page.cdp("Page.captureScreenshot", { format: "png" });
        await fs.writeFile(`${OUT}/screenshots/${name}`, Buffer.from(shot.data, "base64"));
        files.push(name);
        if (k === 0 && pos.sw > pos.vw + 2) log(`answer ${i + 1}: page is ${pos.sw}px wide but the viewport is ${pos.vw}px; the right edge may be cut`);
        if (pos.done) { complete[i] = true; break; }
      }
    }
  } catch (e) { log("answer screenshots failed (non-fatal):", e.message); }
  await page.cdp("Emulation.clearDeviceMetricsOverride", {}).catch(() => {});
  return { files, complete };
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
    const head = await page.evaluate(() => document.querySelector("main").innerText.slice(0, 200));
    if (!/Temporary chat/.test(head) || !/ignore memory/.test(head)) throw new Error("not a Temporary chat: " + head);
    // Nov 24, 2026 UI: the top control is labelled "Personalization"; its menu has Personalized / Unpersonalized with a check mark.
    // (O4 UI showed "Unpersonalized" as the label itself.) Never change the setting here: only confirm Unpersonalized is selected.
    // Nov 24, 2026 fix (owner-approved): the popup is a Radix portal whose items are DIV role=menuitemradio, and a synthetic
    // .click() inside page.evaluate() does NOT open it (Radix opens on pointerdown). Open it with a real pointer click and only
    // consider visible items, because the page also holds hidden sidebar menus with menuitemradio entries.
    if (!/^Unpersonalized/.test(head)) {
      try {
        await page.click('text="Personalization"', { label: "open Personalization menu", timeout: 8000 });
      } catch (e) { throw new Error("Personalization control not found: " + head); }
      await page.waitForTimeout(1200);
      const pers = await page.evaluate(() => {
        const vis = (n) => { const r = n.getBoundingClientRect(); return r.width > 2 && r.height > 2; };
        const items = [...document.querySelectorAll("[role=menuitemradio], [role=menuitem], [role=option]")].filter(vis);
        const u = items.find((m) => /^Unpersonali[sz]ed/i.test(m.innerText.trim()));
        if (!u) return "menu not found";
        const checked = u.getAttribute("aria-checked") === "true" || u.getAttribute("aria-selected") === "true" || u.getAttribute("data-state") === "checked" || !!u.querySelector("svg[class*=check], [data-testid*=check]");
        return checked ? "ok" : "Unpersonalized is NOT selected";
      });
      await page.keyboard.press("Escape"); await page.waitForTimeout(400);
      if (pers !== "ok") throw new Error("personalization check failed: " + pers);
    }
    let model = "default (label not shown)";
    try {
      await page.click('button[aria-label="Select ChatGPT model"]', { label: "open model menu", timeout: 4000 });
      await page.waitForTimeout(600);
      model = await page.evaluate(() => {
        // Nov 24, 2026 fix: the page also holds hidden sidebar menus whose [role=menuitemradio] items carry
        // aria-checked="true" ("By project", "Last updated", "All"), so only VISIBLE items may be read.
        const vis = (n) => { const r = n.getBoundingClientRect(); return r.width > 2 && r.height > 2; };
        const items = [...document.querySelectorAll("[role=menuitemradio]")].filter(vis);
        const on = items.find((m) => m.getAttribute("aria-checked") === "true");
        // The thinking-effort value lives in the menu's "Thinking effort" row (a [role=menuitem] whose text is the level).
        // The button itself sometimes reads just "Thinking effort", which is a placeholder, not a level.
        const lvls = [...document.querySelectorAll("[role=menuitem]")].filter(vis).map((m) => m.innerText.trim());
        const lvl = lvls.find((t) => /^(Minimal|Low|Light|Medium|High|Extra high|Heavy|Extended|Instant)$/i.test(t));
        const btn = (document.querySelector('button[aria-label="Select ChatGPT model"]')?.innerText || "").trim();
        const effort = lvl || (/^Thinking effort$/i.test(btn) ? "" : btn);
        return `${on ? on.innerText.trim() : "unknown"} (thinking effort: ${effort || "label not shown"})`;
      });
    } catch (e) {
      const eff = await page.evaluate(() => (document.querySelector('button[aria-label="Select ChatGPT model"]')?.innerText || "").trim());
      model = `model label not shown (thinking effort: ${eff || "unknown"})`;
    }
    await page.keyboard.press("Escape");
    await page.waitForTimeout(300);
    return { tool_name: "ChatGPT", model, setup: "New Temporary chat, Personalization menu confirmed on Unpersonalized (page states it ignores memory, plugins and custom instructions and does not appear in history). Account-level memory left unchanged. Default model and thinking effort left unchanged. Citation chips are captured as their visible label; the source URLs sit behind the chip." };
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
if (PREFLIGHT) {
  // Read-only selector check before a batch (SKILL.md step 2). Opens a new chat, runs the same pre-run checks as a
  // real run (fresh chat, memory/personalization state, model label), checks the composer, and never types or sends.
  // With globalThis.CHECK_URL set to an earlier chat of this tool, it also counts user turns / answers / busy state,
  // which shows whether the answer and "finished" selectors still match today's page.
  const info = await prepare(page, TOOL);
  log("PREFLIGHT prepare OK; model label:", info.model);
  const comp = { T1: "div.ProseMirror[role=textbox]", T2: ".chat-input-editor", T3: "textarea", T4: "textarea" }[TOOL];
  const draft = await page.evaluate((c) => { const e = document.querySelector(c); return e ? (e.value ?? e.innerText ?? "").trim() : null; }, comp);
  if (draft === null) throw new Error("PREFLIGHT composer not found: " + comp);
  if (draft) throw new Error("PREFLIGHT composer holds a draft: " + draft.slice(0, 60));
  log("PREFLIGHT composer OK (empty)");
  if (globalThis.CHECK_URL) {
    await page.goto(globalThis.CHECK_URL, { timeout: 45000 });
    await page.waitForTimeout(5000);
    const r = await page.evaluate(extract, { tool: TOOL });
    log(`PREFLIGHT existing chat: user turns ${r.userCount}, last answer chars ${r.chars}, busy ${r.busy}`);
    if (!r.userCount || !r.chars || r.busy) throw new Error("PREFLIGHT answer/finished selectors do not match this page (expect user turns > 0, chars > 0, busy false)");
  }
  await page.cdp("Emulation.clearDeviceMetricsOverride", {}).catch(() => {});
  console.log("PREFLIGHT OK " + TOOL + " | " + info.model);
} else {
try { await fs.access(`${OUT}/transcripts/${RUN}.md`); throw new Error(`transcript for ${RUN} already exists; refusing to overwrite`); } catch (e) { if (!/ENOENT/.test(e.code || "")) throw e; }
if (P.run_number === 2) {
  const r1 = JSON.parse(await fs.readFile(`${SP}/results/${RUN.replace("-R2", "-R1")}.json`, "utf8"));
  const gap = (Date.now() - Date.parse(r1.time_end_utc)) / 60000;
  log(`run 2 starting ${gap.toFixed(0)} min after run 1 ended (owner instruction for this rehearsal: ignore the repeat gap)`);
}
const info = await prepare(page, TOOL);
log("prepared;", "model label:", info.model);
const now = () => new Date().toISOString().replace(/\.\d+Z$/, "Z");
const time_start_utc = now();
const turns = [];  // {user, a}
await send(page, TOOL, P.turns[0]);
log("turn 1 sent; waiting for the answer to finish");
let a = await waitDone(page, TOOL, 0, 1);
turns.push({ user: P.turns[0], a });
log("turn 1 finished; chars", a.chars, "timedOut", a.timedOut);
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
  log(`turn ${i + 2} sent; waiting for the answer to finish`);
  a = await waitDone(page, TOOL, before, i + 2);
  turns.push({ user: text, a });
  log(`turn ${i + 2} finished; chars`, a.chars, "timedOut", a.timedOut);
}
const time_end_utc = now();
for (const [i, t] of turns.entries()) await fs.writeFile(`${SP}/raw/${RUN}-t${i + 1}.txt`, t.a.text);
const shot = `${OUT}/screenshots/${RUN}.png`;
if (TOOL === "T1") await page.click('button[aria-label="Close tooltip"]', { label: "dismiss Save chat tooltip" }).catch(() => {});
log("taking the full-length screenshot");
const shotInfo = await fullShot(page, shot, TOOL);
const ash = (RC.answer_shots || ["T1"]).includes(TOOL) ? await answerShots(page, TOOL) : { files: [], complete: [] };
const ashots = ash.files;
if (ashots.length) log("per-answer screenshots:", ashots.length, "| last line captured per answer:", JSON.stringify(ash.complete));
await fs.writeFile(`${SP}/raw/${RUN}.html`, await page.evaluate(() => document.body.outerHTML));
const wc = (s) => (s.trim().match(/\S+/g) || []).length;
const timedOut = turns.some((t) => t.a.timedOut);
const outcome = timedOut ? "error" : "completed";
const notes = [`Agent-driven run (driver model: ${DRIVER}; egolite, protocol v1.0; ${RC.run_kind || "rehearsal, not study data"}).`, info.setup];
if (branchNote) notes.push(branchNote);
const srch = turns.flatMap((t) => t.a.searches || []);
if (srch.length) notes.push(`Search labels shown above the answers, not counted as answer text: ${srch.join("; ")}. Numbered citation chips are kept as links.`);
if (shotInfo.settled === false) notes.push("Screenshot may not show the full answers: the answers had not re-rendered within ~6 s of the viewport resize, so the image may show placeholders. The transcript text was captured before the resize and is complete.");
if (ashots.length) notes.push(`Per-answer screenshots (normal viewport, because full-page captures of this tool can show blank answers): ${ashots.join(", ")}.`);
if (timedOut) notes.push(`An answer did not finish within the ${Math.round(TURN_WAIT_MS / 1000)}-second turn wait. Check the chat page: if the answer had in fact finished, this is a capture (detector) failure, not the tool's outcome, so supersede this attempt and redo it (rules.md).`);
const han = (turns.map((t) => t.a.text).join(' ').match(/\p{Script=Han}/gu) || []).length;
if (han > 20) notes.push(`Answer contains Chinese text (${han} Han characters) although the prompt was not in Chinese.`);
const rlang = /[А-Яа-яЁё]/.test(turns.map((t) => t.a.text).join(" ")) && P.lang === "ru" ? "ru" : (P.lang === "ru" ? "ru (check)" : "en");
const body = turns.map((t, i) => `## Turn ${i + 1}: user\n\n${t.user}\n\n## Turn ${i + 1}: assistant\n\n${t.a.md}\n`).join("\n");
const md = `# ${RUN}

| Field | Value |
|---|---|
| scenario_id | ${P.scenario_id} |
| tool_name / model_version (as displayed) | ${info.tool_name} / ${info.model} |
| channel | ${M.channel || "web"} |
| tester / tester_location | ${M.tester || "T-JZ"} / ${M.tester_location || "New York, USA"} |
| run_number | ${P.run_number} |
| access date / time_start_utc / time_end_utc | ${time_start_utc.slice(0, 10)} / ${time_start_utc} / ${time_end_utc} |
| prompt_language / response_language | ${P.lang} / ${rlang} |
| outcome_status | ${outcome} |
| protocol_version | ${M.protocol_version || "v1.0"} |
| pre-run checklist | [x] test account (owner's account, see protocol §3) [x] new chat [x] memory/personalization off [x] default model [x] version noted |

${body}
## Tester notes

${notes.join(" ")}
`;
await fs.writeFile(`${OUT}/transcripts/${RUN}.md`, md);
const rec = { han, prompt_turns_sent: turns.map((t) => t.user).join(" || "), run_id: RUN,model_version: info.model, time_start_utc, time_end_utc, outcome_status: outcome, response_language: rlang, turns: turns.length, branch: branchNote ? branchNote.slice(0, 40) : "", response_words: turns.reduce((s, t) => s + wc(t.a.text), 0), shot_height: shotInfo.height, answer_shots: ashots, answer_shots_complete: ash.complete, notes: notes.join(" ") };
await fs.writeFile(`${SP}/results/${RUN}.json`, JSON.stringify(rec, null, 1));
console.log("RESULT " + JSON.stringify({ run_id: RUN, model: info.model, start: time_start_utc, end: time_end_utc, outcome, turns: turns.length, words: rec.response_words, branch: rec.branch }));
}
