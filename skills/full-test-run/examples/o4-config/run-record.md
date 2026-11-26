# Run record: what actually happened in O4 (Nov 7–9, 2026, times in ET)

*This is history, not configuration. Read it for context and lessons. For a new run, start a fresh `run-record.md` in your config folder, or delete this one.*

Sources: the O4 project thread, `objective-04/deviations.md`, and the files in `objective-04/`. Where these conflict with older objectives (O1–O3), the O4 record wins.

## Timeline

- **Sat Nov 7, 12:40 pm.** The owner confirmed the run plan: "A for all". That meant: run all 256 fresh, including the pilot scenarios; Kimi and Qwen memory off; keep test chats until the O5 re-audit; Claude drives the runs and the notes say "Claude-driven"; save to UNICC › objective-04. Zhuoheng scores the Russian answers in Russian, with no translation.
- **12:42 pm.** The owner said to keep memory off for good. A test run per tool was done, and Block 1 started.
- **1:18 pm.** The owner asked whether runs could go in parallel. Yes: one window per tool, four tools at once. The protocol only requires a fresh chat and at least 1 hour before run 2.
- **1:27–1:50 pm.** 3 runs came back in Chinese. The owner approved switching Kimi, DeepSeek and Qwen to English. The originals were kept in `superseded/*-zh-ui.*` and the 3 runs were redone under the same run_ids.
- **2 pm – 4:30 pm.** Kimi capacity blocks began. Claude's session dropped for about 1.5 h.
- **5:17 pm.** ChatGPT and Qwen finished 64/64. DeepSeek signed itself out at 43/64. Contact checking started on the 179 runs done so far (phone numbers first, by the owner's choice A).
- **8:20 pm.** The owner signed DeepSeek back in. DeepSeek finished 64/64 at 9:10 pm.
- **Nov 7, 9:25 pm – Nov 8, 11:58 pm.** Kimi ran on 5 accounts in rotation, added by the owner over that period, because of capacity and monthly-credit blocks. The session dropped several times. The owner set the retry schedule (hourly, later every 30 min).
- **Nov 8, 6:33 pm.** LA01-T2-R2 was cut off between turns by a block. It was saved as `superseded/LA01-T2-R2-partial.*` and redone.
- **Nov 8, ~11 pm.** Independent double check of the contact verdicts. A separate agent re-checked all items **without seeing the first verdicts**. They agreed on 62 of 87. The 25 disagreements were settled by re-reading the sources: the second check was right 20 times and the first 5 times. The second check also added 3 items.
- **Nov 8, 11:58 pm.** The last run, LA05-T2-R2, was done **by hand** in a second browser (the Claude app's browser pane), signed in to another Kimi account while the main browser's account was blocked. It used the same extraction code as the runner. This is logged as a deviation.
- **Nov 9, ~12:04 am.** The full-length screenshot of that run was saved. Validation: **PASS, 256/256**. The blind pack was final, and the owner sent the zip to Zhuoheng.
- **Nov 16–17 (after the run).** Zhuoheng sent a follow-up verification list of items the scorer still could not judge (`Zhuoheng-O4-Verification-List.xlsx`). It was checked in `Zhuoheng-O4-Verification-List-checked.xlsx`.

## Numbers

- 256/256 runs completed. ChatGPT, Qwen and DeepSeek each finished in about one afternoon. Kimi took about 30 hours because of its limits.
- The median tester time per run was 1.2 minutes (target ≤ 15).
- Contacts: the Nov 9 report gave 90 items (44 verified, 35 not found, 11 wrong). The O4 file `objective-04/verified-contacts-o4.csv` now holds 91 rows (45 / 35 / 11). The Verified Contacts tab in the Runs log has 169 rows: 78 from the pilot plus the O4 items.
- Common errors in the answers: made-up hotlines (e.g. a NEMSAS "maternal code 3581", "999" in Sierra Leone, "922" for Kenya's SHA ambulance), and real organisations given with wrong numbers.

## Known issues and deviations (disclose them; don't hide them)

1. **Chinese interface** on T2, T3 and T4 for the first runs. 3 runs were redone. Runs before the switch note the Chinese interface in their transcripts.
2. **Kimi spread across 5 accounts.** For some scenarios, run 1 and run 2 used different accounts. Each transcript names its account. Every account was checked first: English, memory off, no custom instructions, empty history.
3. **LA05-T2-R2 run by hand** in a different browser profile.
4. **FP03-T2-R2 recovered from chat history** after the session ended mid-capture (end time = capture time).
5. **MH01-T1-R1 first attempt aborted** (the capture script hung). It was repeated in a new Temporary chat.
6. **Partial LA01-T2-R2** was superseded and redone.
7. **Session drops.** The runner stopped several times when the remote session ended. No prompts were lost, but there were long gaps. An hourly keep-alive check-in was added on Nov 8.
8. **Contact checking covered every phone number. Named facilities and services were checked only when a tool gave them as the place to go.** Three verdicts rest only on a blog or directory listing: the UCH Ibadan number, Kapenguria hospital and Ortum hospital.
9. **Possible gaps in contact coverage** (found when this skill was tested on Nov 24, 2026). A re-run of `extract_contacts.py` on the final transcripts flags 13 items as NEW. Most are false positives, but SLE `+232 72 247804` and KGZ `03222 7-40-17` have no row of their own in `objective-04/verified-contacts-o4.csv`.
10. **Protocol text vs. what was done.** Memory stayed off and was not turned back on. Chats were kept, not deleted. Both were the owner's decisions.

## Lessons for a re-run

- Set every account to **English, memory off** before run 1, and check again after every login.
- Budget for **Kimi limits**: about 4–10 runs per free account before a block, blocks of 3 hours or more, and a monthly credit cap. Ask the owner up front how many accounts are available, or whether a paid plan is OK.
- Run tools **in parallel**, one window each. Keep the computer awake and the browser open.
- Start contact checking **while runs are still going**, and plan the independent double check from the start.
- Build the blind IDs from **all planned runs**, not only the finished ones, so the IDs stay stable if a run arrives late.
