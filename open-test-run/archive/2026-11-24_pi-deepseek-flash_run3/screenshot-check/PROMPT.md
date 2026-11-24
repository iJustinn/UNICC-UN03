# Screenshot check: prompt for pi

Run this AFTER run 3 is finished and archived. Start pi in the UNICC folder (any driver model), then paste everything below the line.

---

/skill:full-test-run

One-run screenshot check. Not study data. Config: open-test-run/screenshot-check/config (read it; it is the open test run config cut to 1 ChatGPT run). Scripts: skills/full-test-run/scripts, run as python3 SCRIPT.py ../../../open-test-run/screenshot-check/config. Runner: open-test-run/screenshot-check/runner.

Limits: write only inside open-test-run/screenshot-check/. Don't edit the runner or config. Never log in or change a setting. Never interrupt run.sh (shell timeout 660 s). Times in ET from `date`. If anything fails, stop and show me the evidence.

1. python3 make_runs.py ../../../open-test-run/screenshot-check/config, and write your model name into open-test-run/screenshot-check/work/driver-model.txt.
2. From open-test-run/screenshot-check/runner: zsh run.sh PREFLIGHT-T1. It must print "PREFLIGHT OK".
3. zsh run.sh AH04-T1-R1.
4. python3 fill_log.py, python3 validate.py and python3 check_capture.py --verbose (same config). Report all three outputs.
5. List the files in output/screenshots/. Expect AH04-T1-R1.png plus AH04-T1-R1-a1-1.png, -a2-1.png (more parts if an answer is long). Look at each per-answer image and tell me: does it show the answer text, does it match the transcript, and is any part cut off between images?
6. Report and stop.
