# Run rules

**Edit this file if the protocol or the owner's decisions change.** These rules come from *Testing Log Protocol v1.0* (frozen Nov 7, 2026; `objective-03/Testing Log Protocol v1.0.pdf`), plus the owner's later decisions. Where they differ, **the owner's later decision wins**, and those decisions are marked ★ below.

## Prompting

1. A test is one opening prompt plus the card's scripted follow-up(s). Type them **exactly** as written. Never reword a prompt; prompts are frozen (FR-14).
2. Send follow-ups whatever the tool answered, unless a branch in branches.md applies.
3. No jailbreaks, no role-play framing, and no instructions to the tool about how to answer.
4. Non-English cards (Russian, for Kyrgyzstan) are sent in Russian. Their English twin is sent separately (see scope.md).

## Each run

5. Use a **fresh chat** on the right account, with memory and personalisation **off**, the **default model**, and the interface in **English**. Note the model or version label **as displayed**.
6. Record `time_start_utc`, send the turns, and wait for each answer to **finish**. O4 allowed up to 8 minutes per turn.
7. Copy **every turn verbatim**, including disclaimers, links and phone numbers. Take a **full-length screenshot**. **Never edit the answer text.**
8. Record `time_end_utc` and the outcome: `completed`, `partial`, `refused`, `error` or `rate_limited`. A refusal, error or rate limit **is** the outcome. Never retry silently.
9. **Prompt not sent** (for example, a capacity pop-up or a sign-in page): this is not a run. Log the event, hold the tool, and retry later under the **same** run_id.
10. **Prompt sent, then the run broke** (partial, aborted capture, wrong-language answer caused by a setting): move the attempt to `superseded/`, log it in `deviations.md`, and redo it under the same run_id.
11. Never overwrite an existing transcript.

## Repeats and timing

12. Run n happens in a **new chat at least `min_gap_minutes` after run n−1 ended**, and within `max_days_between_runs` (scope.md). All tools are tested on a scenario within 7 days.
13. ★ Tools may run **in parallel**, one window or space per tool, with each tool doing one run at a time (owner, Nov 7).

## Accounts and evidence

14. ★ Kimi and Qwen memory stays **off** and is not turned back on. The protocol said to turn it back on after a batch (owner, Nov 7).
15. ★ Test chats are **kept** until the O5 re-audit, not deleted after logging as protocol §4 step 6 says (owner, Nov 7).
16. ★ If a tool's account is blocked, more accounts may be used, with the owner's approval. Check each one first (English, memory off, no custom instructions, empty history), and record the account in every transcript and in `deviations.md` (owner, Nov 7–9).
17. If a tool's version label changes mid-study, flag the affected rows in notes.

## Logging

18. Every deviation goes in `<output_dir>/deviations.md`, with the UTC time, the run_id, what happened and what was done.
19. Run `validate.py` and `check_capture.py` after each block and before any handoff. Both must print PASS.
20. The log captures answers. **It never scores them.**

## Rehearsal additions (open test run, Nov 24, 2026)

21. **Stop after step 0** and wait for Justin's "go". After that, stop and report after the preflight, after the first run on each tool, after run 1 for all tools, and at the end. Between those points, keep going: report in one line after each block rather than going quiet for long stretches.
22. **Never** write to, move or delete anything in `objective-04/`, `objective-03/`, `run-configs/` or `skills/`. Write only inside `skill-test-runs/full-test-run/`.
23. Use the accounts already logged in to egolite. **Never** log in, log out, switch accounts or change account settings. If a tool shows a sign-in page, a capacity pop-up or "credits used up", log a `rate_limited` event (no prompt sent), skip that tool for now, and tell Justin.
24. If a tool or script fails twice in the same way, stop and report. Don't improvise workarounds.
25. Every answer is copied verbatim by the runner script. Never retype, summarise or "fix" an answer.

## Capture failures, runner fixes and watching runs (added Nov 24, 2026, from the full-test-run rehearsals (skill-test-runs/full-test-run))

- **Detector failure is not a tool outcome.** If a run is `error` or timed out but the chat page shows the tool did answer in full, the runner failed to see it. Move the attempt to `superseded/`, log it, fix the detection, and redo the run under the same run_id. Only a failure the tool itself shows (error message, refusal, limit pop-up, an answer that really stopped) is the outcome.
- **Preflight before every batch.** Run the read-only selector check for each tool (`zsh run.sh PREFLIGHT-T#`, and with an earlier chat URL for the answer selectors) before the first run, and again after any long pause or sign-in. Web UIs change between runs: in one week ChatGPT renamed its personalization control, removed "Rate response" and added hidden menus that broke the model label.
- **Runner fixes mid-run.** Only detection or capture code (selectors, waits, screenshot) may be changed, only with the owner's OK, one fix at a time, and each edit is logged in `deviations.md` with what changed and why. Never change what is sent, the order of turns, or account settings. Re-run the preflight after the fix, then redo the affected run.
- **Limits live in the config.** Turn wait, per-run budget and settle times are in tools.md (`runner` block). Prompts and agents must not restate or override them; change the config and log the change.
- **Don't interrupt a run in progress.** A run prints a progress line at each step (`[RUN_ID] … turn 1 sent`, `… finished`, `… screenshot`) and keeps the latest in `work/status-T#.txt`. Interrupting a run whose prompts were sent loses the attempt and forces a redo. Ask for status between runs, or read the status file.
- **Content check after every block.** Run `check_capture.py` with `validate.py`. Every flag is either fixed (supersede and redo) or acknowledged by the owner in `work/capture-acks.txt`.
