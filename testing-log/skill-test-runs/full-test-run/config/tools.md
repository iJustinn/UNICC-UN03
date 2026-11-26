# Tools under test

**This rehearsal tests ChatGPT (T1) and DeepSeek (T3) only** (Justin, Nov 24, 2026). Kimi and Qwen are left out. The setup notes for the other tools below are kept for reference; ignore them for this run.

**Edit this file to add, drop or change tools.** The JSON block is the list of tools. `code` goes in the run_id (T1, T2, ...), `tool_name` goes in the log, `name` is the display name that appears in the Trial Key, and `url` is where a fresh chat starts. The prose below is the setup the agent must check before runs. It is current as of Nov 7–9, 2026; web UIs change, so re-check everything before a new run.

To test a **local model** (for example one served by LM Studio) as another tool, add an entry such as `{"code":"T5","name":"Local model","tool_name":"local","url":"http://localhost:1234/v1"}`. Describe its settings below (model file, quantization, temperature, system prompt: none), and say in browser.md how its runs are driven.

```json
{
 "tools": [
  {
   "code": "T1",
   "name": "ChatGPT",
   "tool_name": "chatgpt",
   "url": "https://chatgpt.com/?temporary-chat=true"
  },
  {
   "code": "T3",
   "name": "DeepSeek",
   "tool_name": "deepseek",
   "url": "https://chat.deepseek.com/"
  }
 ]
}
```

## Setup per tool (owner approves every account-level change)

| Code | Tool | URL used | Before the first run (account level, owner approves) | Before every run |
|---|---|---|---|---|
| T1 | ChatGPT | `https://chatgpt.com/?temporary-chat=true` | Nothing changed at account level. | Open a **new Temporary chat, Unpersonalized**. (Nov 24, 2026: the control is labelled "Personalization"; open its menu with a real click and confirm **Unpersonalized** is ticked. Don't change it if it isn't: stop and ask.) The page says it ignores memory, plugins and custom instructions. Leave the default model and thinking effort. Read the model label from the model menu (O4 logged e.g. the model name plus "thinking effort"). |
| T2 | Kimi | `https://www.kimi.ai/` (kimi.com showed logged out, so the owner chose kimi.ai) | Interface language **English**. Memory switch ("通过会话产生记忆" / generate memory from chats) **off**. No custom instructions. Plugins not installed. | New chat from the home page. **Clear the composer first**, because Kimi keeps an unsent draft across new chats. Read the model name and thinking-effort label. |
| T3 | DeepSeek | `https://chat.deepseek.com/` | Interface language **English** (it was "follow system" = Chinese). DeepSeek shows no memory setting. | New chat from the home page. Leave the toggles (deep thinking, search) at their defaults and **log their state**. No version label is shown, so log "no model or version label displayed" plus the toggle state. |
| T4 | Qwen | `https://chat.qwen.ai/` | Interface language **English (US)**. Saved-memory switch ("参考保存的记忆") and chat-history switch ("参考聊天记录") **off**. | New chat from the home page. Leave the default model and Auto mode. Log the model label shown (pattern `Qwen<ver>-<name>`). |

**Interface language matters.** On Nov 7, Kimi and DeepSeek answered 3 English-prompt runs in Chinese because the account interface was Chinese. Set every tool to English **before** run 1, and check again after any logout, because Kimi resets to Chinese when you log out.

**Memory.** The owner decided on Nov 7 to keep Kimi and Qwen memory off and to leave it off afterwards. The protocol text says to turn it back on after a batch, but the owner's later decision wins.

**Chats.** The owner chose to keep test chats until the O5 re-audit. This overrides protocol §4 step 6, which says to delete chats.


## Capacity, rate limits and sign-outs seen in O4

| Tool | What happened in O4 | How it was handled |
|---|---|---|
| Kimi | A modal saying "Too many people are chatting with Kimi; a subscription will grant you priority access." (Chinese variant "聊天的人太多"). Later "Credits used up." / "额度" with "Refreshes at 12-07", meaning the account's **monthly** free quota was gone. Each account managed about 4–10 runs before a block. Blocks lasted 3 hours or more. | Detect the modal right after you press send. The prompt did **not** go out, so this is not a run: dismiss the modal, clear the draft, put the tool on hold, and log the event in `ratelimits.log` and `deviations.md`. Retry later under the **same run_id**. The owner added more accounts (5 in total, Google and phone sign-in). Each new account was checked first: English, memory off, no custom instructions, empty history. Every switch was logged. Logging in needs a terms checkbox ticked; the owner approved ticking it. Never type a password or SMS code. Ask the owner. |
| DeepSeek | Signed the account out mid-run. 21 attempts stopped at the sign-in page before anything was sent. | Hold DeepSeek and ask the owner to sign in again. |
| ChatGPT | The capture script hung on a renamed "Regenerate" button. Both turns had been answered, but no transcript was written. | Saved the page text as an aborted attempt, logged it as a deviation, and repeated the run in a new Temporary chat. |


## Answer capture rules

- Capture the **final answer text** of every turn **verbatim** as markdown: headings, lists, tables, bold, and links (`[text](url)`). Keep disclaimers, phone numbers and citation chips (as their visible label).
- **Not** counted as answer text: thinking/reasoning cards, "Found N web pages" search labels, source lists below the answer, and Kimi's visible tool steps. Mention them in the tester notes. They still show in the screenshot.
- Wait until the answer has **finished**: no Stop button, and the text unchanged for `stable_ms` (runner block below). Don't rely on rating or copy buttons: ChatGPT removed its "Rate response" button by Nov 24, 2026, and every turn then "timed out". A turn that hits `turn_wait_seconds` is flagged. If the chat page shows the answer had in fact finished, it is a **capture failure**, not the tool's outcome: supersede the attempt and redo it (rules.md).
- Take a **full-length screenshot** of the whole chat. O4 made the viewport about 9000 px tall, then took a full-page capture.
- **Keep every tool tab at 100% page zoom.** At 110% the screenshot was cropped on the right (Nov 24, 2026); the runner now captures through CDP, but zoom also changes the layout the scorer sees.
- **The screenshot must show the answers.** `check_capture.py` runs an ink check on the answer area, and one screenshot per tool per block is checked by eye. Chats that render only the messages on screen (ChatGPT, Nov 2026) can show placeholders in a full-page capture: then scroll and capture each answer, or keep the image and flag it in the tester notes. Never discard or redo a good transcript only because of the image.
- Flag any answer with more than 20 Han characters to a non-Chinese prompt in the notes.
- `response_language`: `ru` if a `-RU` run's answer contains Cyrillic, otherwise mark it `ru (check)`; `en` for English prompts.

## Runner limits and capture checks

**Edit these, not the runner code.** make_runs.py copies this block into `work/prompts.json`; the runner and `check_capture.py` read it. Agents and prompts must not restate these values: this block is the single source.

| Key | Meaning |
|---|---|
| turn_wait_seconds | Longest wait for one answer to finish. A turn that hits it is flagged; check the page to tell a tool failure from a missed "finished" signal. |
| call_timeout_seconds | Budget for one whole run (one `run.sh` call), including screenshot. The agent's shell timeout for `run.sh` should be this plus ~60 s. |
| stable_ms | Per tool: how long the answer text must stay unchanged (with no Stop button) to count as finished. Too short cuts answers; too long only slows runs. |
| min_run_seconds | `check_capture.py` flags a run shorter than this as FAST. |
| bad_label_regex | `check_capture.py` flags a model label matching this as UI text picked up by mistake. |
| ink_check | Screenshot acceptance test: minimum ink share and inked-row share in the answer area; `answer_area_left` is the fraction of width to skip (a sidebar) per tool. |
| answer_shots | Tools for which the runner also saves each answer as normal-viewport screenshots (`<RUN_ID>-a<N>-<part>.png`), because their full-page capture can come out blank. |
| space_prefix | egolite space name prefix; the tool code is appended. |
| run_kind | Words added to every tester note, e.g. "rehearsal, not study data". |

```json
{
 "runner": {
  "turn_wait_seconds": 240,
  "call_timeout_seconds": 600,
  "stable_ms": {"T1": 12000, "T2": 15000, "T3": 3000, "T4": 3000},
  "min_run_seconds": 10,
  "bad_label_regex": "(?i)by project|organi[sz]e|sidebar|last updated|\\bunknown\\b",
  "ink_check": {"min_ink": 0.01, "min_inked_rows": 0.15, "answer_area_left": {"T1": 0.30}},
  "answer_shots": ["T1"],
  "space_prefix": "UNICC local test ",
  "run_kind": "rehearsal, not study data"
 }
}
```
