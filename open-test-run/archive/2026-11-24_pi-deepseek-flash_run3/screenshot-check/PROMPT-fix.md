# Screenshot fix: prompt for pi (sandboxed)

Start a new pi session in the UNICC folder and paste everything below the line.

---

/skill:full-test-run

Fix the ChatGPT per-answer screenshots. Not study data. Config: open-test-run/screenshot-check/config. Scripts: skills/full-test-run/scripts (python3 SCRIPT.py ../../../open-test-run/screenshot-check/config). Runner: open-test-run/screenshot-check/runner.

Background: the runner's answerShots() saves each ChatGPT answer as normal-viewport screenshots (RUN-a<answer>-<part>.png) because ChatGPT's full-page capture shows blank answers. Two earlier attempts are in screenshot-check/attempt1 and attempt2 (read their screenshots). In attempt 2 the text was cut off at the right edge (the PNG is 1101 px wide, text runs past it), and each answer got only one part, so the end of answer 1 was missing. The runner now records whether each answer's last line was captured (answer_shots_complete in the results JSON) and logs if the page is wider than the viewport; check_capture.py now flags right-edge clipping and missing ends.

Limits: you may edit ONLY the answerShots() function in open-test-run/screenshot-check/runner/runner.mjs. Write only inside open-test-run/screenshot-check/. No logins, no setting changes, never interrupt run.sh (timeout 660 s). Times in ET from `date`. At most 3 runs in total.

1. python3 make_runs.py ../../../open-test-run/screenshot-check/config; write your model name to open-test-run/screenshot-check/work/driver-model.txt.
2. zsh run.sh PREFLIGHT-T1 (must print PREFLIGHT OK), then zsh run.sh AH04-T1-R1.
3. python3 check_capture.py ... --verbose, and look at every -a*-*.png yourself.
4. If check_capture flags the images, find the cause read-only first (e.g. compare innerWidth, the screenshot width, the answer column's getBoundingClientRect, any side panel; and why the parts stop early). Then make the smallest change to answerShots(), move output/ and work/ into a new attemptN/ folder, and repeat from step 1. Stop after 3 runs.
5. Report: what each attempt showed, the cause, and the final diff of answerShots() (so it can be copied into the skill). Don't change anything else.
