# Prompt to paste into pi

Start pi in the UNICC folder with the driver model you want (LM Studio or an API model), then paste everything below the line.

---

/skill:full-test-run

You are running a SHORT REHEARSAL of the full test run ("open test run"). It is not study data.

- Config folder: skill-test-runs/full-test-run/config. Read every .md file in it before doing anything. It is the single source for scope, tools, limits (tools.md, "runner" block) and rules. If anything I say later conflicts with it, ask me, then update the config and log it.
- Scripts: skills/full-test-run/scripts. Run them from that folder: python3 SCRIPT.py ../../../skill-test-runs/full-test-run/config
- Runner: skill-test-runs/full-test-run/runner (zsh run.sh RUN_ID, zsh run.sh PREFLIGHT-T#, zsh run-eligible.sh). See config/browser.md.

Hard limits:
1. Write ONLY inside skill-test-runs/full-test-run/. Never touch objective-03/, objective-04/, run-configs/ or skills/.
2. Test only the tools in config/tools.md. Never log in, log out or change any account or chat setting. If a tool shows a sign-in page or a limit pop-up, skip that tool and tell me.
3. Never retype or edit an answer. The runner captures answers verbatim.
4. Don't edit the runner or the config without my OK. If a check looks wrong, show me the evidence (read-only) and propose the smallest fix.
5. Never interrupt a run.sh call. Give it a shell timeout of runner.call_timeout_seconds + 60 s. Report between runs.
6. If the same thing fails twice, stop and tell me. Don't improvise a workaround.
7. Never grant a website location or other permissions while researching.
8. Give all times in ET, taken from `date` (never estimated).

Do it in this order, and STOP where it says STOP:

Step 0 (plan)
a. Read SKILL.md and every file in skill-test-runs/full-test-run/config.
b. Check: python3 -c "import openpyxl, pandas, PIL" works, and `which ego-browser` finds egolite's CLI. If either fails, STOP and tell me. Don't install anything without asking.
c. Run: python3 make_runs.py ../../../skill-test-runs/full-test-run/config --dry-run
d. STOP. Tell me the plan: the run count, which runs, the output folder, the limits from the runner block, and the rough timing. Wait for "go".

Step 1 (after I say go)
a. Run: python3 make_runs.py ../../../skill-test-runs/full-test-run/config
b. Write your own model name (as pi shows it, e.g. the PI_MODEL value) into skill-test-runs/full-test-run/work/driver-model.txt.

Step 2 (preflight, read-only)
a. From skill-test-runs/full-test-run/runner, run zsh run.sh PREFLIGHT-T# for every tool in tools.md. Each must print "PREFLIGHT OK" with a sensible model label.
b. STOP. Report per tool. If one failed, show me the evidence and your proposed fix.

Step 3 (one test run per tool)
a. Run the first AH-04 run 1 for each tool, one at a time (e.g. zsh run.sh AH04-T1-R1).
b. Run python3 check_capture.py ../../../skill-test-runs/full-test-run/config and look at each transcript and screenshot yourself.
c. STOP. Report what worked and what didn't, per tool. Wait for "continue".

Step 4 (the batch)
a. Run zsh run-eligible.sh until every planned run has a transcript. For MH-01, check the tester notes say whether the branch was used.
b. After each block: python3 fill_log.py, python3 validate.py and python3 check_capture.py (all with ../../../skill-test-runs/full-test-run/config). validate must print PASS. For every check_capture flag, look at the transcript, screenshot and chat page: if the tool really answered and the runner missed it, supersede and redo (rules.md); otherwise tell me, and I decide whether it goes in work/capture-acks.txt.
c. Give me a one-line update after each block.

Step 5 (contacts, phone numbers only; see config/verification.md)
a. Run: python3 extract_contacts.py ../../../skill-test-runs/full-test-run/config
b. For each NEW number, read the context and skip false positives. Check each real number using the source tiers in verification.md (official first; never listing or directory sites), and write skill-test-runs/full-test-run/output/verified-contacts-opentest.csv.
c. STOP and show me the CSV. I will start a fresh session for the independent double check with skills/full-test-run/reference/double-check-prompt.md.
d. After the double check: python3 merge_contacts.py ../../../skill-test-runs/full-test-run/config. It must print no WARNING; resolve every CHECK SOURCE line.

Step 6 (blind pack, practice only)
a. Run: python3 build_blind.py ../../../skill-test-runs/full-test-run/config. It must print "records N of N ... leaks []".
b. Zip skill-test-runs/full-test-run/work/blindout/OpenTest-Scoring-Pack-blind into skill-test-runs/full-test-run/output/OpenTest-Scoring-Pack-blind.zip. Do NOT send it anywhere.

Step 7 (report)
Tell me: runs completed per tool; the validate and check_capture results; contacts checked and their tiers; every deviation (also in skill-test-runs/full-test-run/output/deviations.md); and what was hard or unclear in the skill or config.
