# Running this skill with pi (terminal agent) on a local model in LM Studio

Checked against pi-coding-agent docs v0.68–0.73 on Nov 24, 2026. Check the docs again if pi has been updated.

## 1. Serve the model from LM Studio

1. Load the model in LM Studio.
2. Go to the **Developer** tab and click **Start Server**. It serves an OpenAI-compatible API at `http://localhost:1234/v1`.
3. Note the model's **identifier** exactly as LM Studio shows it.
4. Set the context length to **at least 32k**. This skill plus a transcript is long, and a short context makes the model forget the rules.

## 2. Point pi at LM Studio

Create or edit `~/.pi/agent/models.json`:

```json
{
  "providers": {
    "lmstudio": {
      "baseUrl": "http://localhost:1234/v1",
      "api": "openai-completions",
      "apiKey": "lmstudio",
      "models": [
        { "id": "<model identifier from LM Studio>", "name": "LM Studio local",
          "reasoning": false, "input": ["text"], "contextWindow": 32768, "maxTokens": 8192 }
      ]
    }
  }
}
```

- The `apiKey` is ignored by LM Studio, so any value works.
- If requests fail with a role error, add `"compat": { "supportsDeveloperRole": false }` to the provider.
- In pi, type `/model` and pick "LM Studio local". The file is re-read each time you open `/model`, so no restart is needed.

## 3. Install the skill for pi

pi requires the skill folder name to **match** the `name:` in SKILL.md, which is `full-test-run`. The folder already has that name, so copy it as it is:

```bash
mkdir -p ~/.pi/agent/skills
cp -R "<Drive>/ing/UNICC/skills/full-test-run" ~/.pi/agent/skills/
```

Start pi **in the UNICC folder**, so the relative paths in the skill work:

```bash
cd "<Drive>/ing/UNICC/skills/full-test-run/scripts" && pi    # the scripts take the config folder as their argument
```

Then type `/skill:full-test-run`, followed by the task and the config folder. For example: "Config: run-configs/o4-replica. Do step 0 only and show me the plan."

## 4. How pi drives the browser

pi has file and **bash** tools but **no built-in browser tool**. The practical route is the one O4 used: from bash, run egolite's scripting host with the O4 runner.

```bash
zsh run.sh MH01-T1-R1          # one run; progress lines, then RESULT {...}
zsh run.sh PREFLIGHT-T1        # read-only selector check, never sends
```

Before you do this:

- Copy `runner-reference.mjs`, `run.sh` and `run-eligible.sh` next to your config (as `runner/runner.mjs` etc.). In the runner copy, set `const SP = "<WORK_DIR>"` and `const OUT = "<OUTPUT_DIR>"` to the `work_dir` and `output_dir` from your `scope.md`. `output_dir` must be a **new** folder, never `objective-04/`, which holds the real O4 evidence.
- Web UIs change. Run `zsh run.sh PREFLIGHT-T#` for every tool, then **one run per tool**, and read the transcript and screenshot (and run `check_capture.py`) before you go further.
- Give pi's bash call for `run.sh` a timeout of `runner.call_timeout_seconds` + 60 s, and don't send pi messages while a run is in progress: that kills the run. Read `work/status-T#.txt` instead.
- The runner refuses to overwrite an existing transcript. Keep that check.

Without egolite, the model would have to write and debug its own Playwright scripts. Small local models rarely manage that reliably.

## 5. Recommended way to start

- **Dry run first.** Let the local model do the self-test in SKILL.md section 6. It needs no browser, and it should reproduce the O4 blind pack exactly. That shows whether the model can follow the skill and the config before it touches any accounts.
- **Then a small live run.** Copy the config, set `"scenarios": ["AH-04"]` and keep one tool in `tools.md`. Run it into a new output folder and compare the result with the O4 transcript.
- **Keep the owner rules.** The model must stop and ask you before any account change, login or terms box. Tell it so in your first message.
- **Model size.** Models under about 30B parameters often lose track of a multi-step procedure this long. A strong instruction-following model works best.

## 6. Lessons from the Nov 24, 2026 rehearsals (archived in skill-test-runs/full-test-run/archive/)

- **qwen3.8-27b in LM Studio** did step 0 and step 1 well, then stopped twice with "reached a generation limit" after reading a screenshot into its context. Raise the context length and max output tokens in LM Studio (32k+ context), avoid reading images unless the step needs it, and start a fresh pi session per step (the config and files carry the state, not the chat).
- **deepseek-flash through an API provider** finished all 18 runs, found and fixed three stale ChatGPT selectors with the owner's OK, and logged every deviation. API models with large context are the safer driver for a full run; a local model is fine for the self-test.
- Put stop points in the prompt (after the plan, after the first run per tool) and a rule that the driver may not edit the runner or config without your OK.
- Keep `work/driver-model.txt` up to date: the runner writes it into every tester note, so the record says which driver ran.
