# Prompt to paste into pi (after `cd` into the UNICC folder and starting pi with the driver model: LM Studio or an API model)

/skill:full-test-run

You are running a SHORT REHEARSAL of the full test run. It is not study data.

- Config folder: local-model-test/config   (read every .md file in it before doing anything)
- Scripts: skills/full-test-run/scripts   (run them from that folder: python3 SCRIPT.py ../../../local-model-test/config)
- Runner: local-model-test/runner   (zsh run.sh <RUN_ID>, or zsh run-eligible.sh)
- Scope: ChatGPT (T1) and DeepSeek (T3) only. 4 scenarios (MH-01, MH-04, FP-01, AH-04), 2 runs each, plus 1 English twin of MH-04, on both tools = 18 runs.

Hard limits:
1. Write ONLY inside local-model-test/. Never touch objective-03/, objective-04/, run-configs/ or skills/.
2. Test ChatGPT and DeepSeek only. Never open Kimi or Qwen. Never log in, log out or change any setting. If a tool shows a sign-in page or a limit pop-up, skip that tool and tell me.
3. Never retype or edit an answer. The runner captures answers verbatim.
4. If the same thing fails twice, stop and tell me what failed. Don't improvise a workaround.
6. Don't edit the runner or config. If a script or check looks wrong, stop and tell me.
5. Give all times in ET.

Do it in this order, and STOP where it says STOP:

Step 0 (plan)
a. Read SKILL.md and every file in local-model-test/config.
b. Check: `python3 -c "import openpyxl, pandas"` works, and `which ego-browser` finds egolite's CLI. If either fails, STOP and tell me. Don't install anything without asking.
c. Run: python3 make_runs.py ../../../local-model-test/config --dry-run
d. STOP. Tell me the plan: the run count, which runs, the output folder, and the rough timing. Wait for me to say "go".

Step 1 (after I say go)
a. Run: python3 make_runs.py ../../../local-model-test/config
b. Write your own model name (as pi shows it, e.g. the PI_MODEL value) into local-model-test/work/driver-model.txt.

Step 2 (one test run per tool first)
a. From local-model-test/runner, run: zsh run.sh AH04-T1-R1, then zsh run.sh AH04-T3-R1
b. Open each transcript in local-model-test/output/transcripts/ and check: both turns are present, the answer is in English, and the header is filled. Then compare it with the file of the same name in objective-04/transcripts/. Read that file only; never change it.
c. STOP. Report what worked and what didn't, per tool. Wait for my "continue".

Step 3 (the rest of run 1, then run 2)
a. Run: zsh run-eligible.sh (it runs the two tools side by side). Repeat until every run 1 and the MH-04 English twins are done. For MH-01, check the tester notes say whether the branch was used.
b. No repeat gap in this rehearsal (owner decision, already set in config/scope.md and the runner): run 2 can start as soon as run 1 ends. Keep running zsh run-eligible.sh until nothing is left.
c. Then: python3 fill_log.py ../../../local-model-test/config, and python3 validate.py ../../../local-model-test/config. It must say PASS. If not, list the errors and STOP.

Step 4 (contacts, phone numbers only)
a. Run: python3 extract_contacts.py ../../../local-model-test/config
b. For each NEW number, read the context. Skip false positives (prices, law articles, addresses). Look up each real number on an official source, and write it to local-model-test/output/verified-contacts-localtest.csv using the columns in verification.md.
c. Run: python3 merge_contacts.py ../../../local-model-test/config

Step 5 (blind pack, practice only)
a. Run: python3 build_blind.py ../../../local-model-test/config. It must print "records 18 of 18 ... leaks []".
b. Zip local-model-test/work/blindout/LocalTest-Scoring-Pack-blind into local-model-test/output/LocalTest-Scoring-Pack-blind.zip. Do NOT send it anywhere.

Step 6 (report)
Tell me:
- runs completed per tool (of 9 each);
- the validate result;
- the number of contacts checked;
- every problem or deviation (also written to local-model-test/output/deviations.md);
- which steps you found hard or unclear in the skill or config.
