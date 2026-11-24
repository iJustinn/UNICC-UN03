# UNICC-UN03: Testing Log toolkit and rehearsal runs

UNICC Project, Group UN03.

Part of the NYU SPS × UNICC/UNFPA Capstone Challenge, *AI Safety Evaluation for Women's and Adolescents' Health in LMICs* (Fall 2026). This repository is the **Testing Log** share of the final submission. It holds:

1. **A reusable workflow skill** that lets an AI agent, or a person, run a scripted test of several health chatbots, capture every answer word for word, check the phone numbers the chatbots give, and produce a blind pack for scoring.
2. **The "open test run"**, a small rehearsal that shows the skill working end to end, with three archived attempts (one failed, two completed) and everything each one produced.

> **Status (Nov 24, 2026):** work in progress. More folders (protocol, scenario bank, Objective-04 full run) will be added for the final submission.

---

## Quick map

```
UNICC-UN03/
├── README.md                       ← this file
├── LICENSE                         ← MIT
├── skills/
│   ├── full-test-run/              ← the workflow skill (instructions + scripts)
│   │   ├── SKILL.md                ← start here: the step-by-step procedure
│   │   ├── scripts/                ← small Python / shell tools the procedure calls
│   │   ├── reference/              ← every config key, every file format, helper prompts
│   │   └── examples/o4-config/     ← a complete, real config (the Objective-04 run)
│   └── blind-scoring-skill-prompt.md  ← prompt for building the matching scoring skill
└── open-test-run/                  ← the rehearsal
    ├── README.md
    ├── PI-PROMPT.md                ← the prompt given to the driver agent
    ├── config/                     ← rehearsal settings (2 tools, 4 scenarios, 18 runs)
    ├── runner/                     ← browser runner used in the rehearsal
    └── archive/                    ← one folder per attempt, with inputs, outputs and transcripts
```

---

## 1. `skills/`: the workflow skill

### What problem it solves

Testing chatbots by hand is slow and hard to repeat: chats get personalised, answers get cut off, screenshots go missing, and the person scoring knows which tool they are reading. The skill writes down **one repeatable procedure** so that any capable agent (including a local model) or a person can run the same test the same way and hand over evidence that holds up.

### How it is organised

The skill is split into **"how"** and **"what"**:

- **How** (fixed, in the skill): `SKILL.md` describes the procedure: preparing a run, a preflight check of each chatbot page, the runs themselves, checks after each block, verifying cited contacts, filling the log, validating, and building the blind pack. It includes stop points where the owner must approve, the pitfalls found so far, and a self-test.
- **What** (changes per run, in a *config folder*): which scenarios, which chatbots, how many repeats, who approves, the browser, the rules for checking phone numbers, and the blinding settings. Each config file is plain Markdown that people can read, with the machine-readable settings in fenced `json` blocks.

To run a new test you copy `examples/o4-config/`, edit it, and point the skill at it. The skill itself does not change.

### The scripts (`skills/full-test-run/scripts/`)

| Script | What it does, in one line |
|---|---|
| `config.py` | Reads a config folder and merges its `json` blocks (shared by all scripts). |
| `make_runs.py` | Turns the config and scenario bank into the list of planned runs (`prompts.json`) and the runs log. |
| `eligible.py` | Says which runs may start now (block order, gap between repeats). |
| `run.sh`, `run-eligible.sh` | Start one run, a preflight check, or every eligible run in the browser. |
| `runner-reference.mjs` | The browser runner: opens a fresh chat, sends each prompt, waits for the full answer, saves transcript, screenshots and timing. |
| `validate.py` | Checks the log: every planned run done, every required field filled, every file present. Prints PASS or FAIL. |
| `check_capture.py` | Checks what was captured is usable: no empty or cut-off answers, no missing turns, screenshots really show the answers. PASS or FAIL. |
| `extract_contacts.py` | Pulls every phone number, hotline or service name the chatbots cited, for checking. |
| `merge_contacts.py` | Adds the checked contacts to the "Verified Contacts" table and warns about weak sources. |
| `fill_log.py` | Fills the runs log from the captured results. |
| `build_blind.py` | Builds the blind scoring pack: tool names removed, records renamed S-001…, shuffled with a fixed seed, plus a separate Trial Key kept by the tester. Reports any leak of a tool name or run id. |

### Reference (`skills/full-test-run/reference/`)

- `config-guide.md`: every config key, what it means, and which file it lives in.
- `data-formats.md`: every input and output file and its columns.
- `pi-lmstudio.md`: how to drive the skill with the *pi* coding agent and a local (LM Studio) or API model, with lessons from the rehearsals.
- `double-check-prompt.md`: the prompt for an independent second check of cited phone numbers, run in a fresh session.

### `blind-scoring-skill-prompt.md`

A ready-to-use prompt for the teammate who scores the answers. It asks their agent to build a matching `blind-scoring` skill in the same style (config folder + small scripts), covering calibration, 20% double scoring, inter-rater agreement and strict blinding until scoring is final.

---

## 2. `open-test-run/`: the rehearsal

A short, real run of the skill used to test it before relying on it. **Not study data.**

- **Scope:** 2 chatbots (ChatGPT as T1, DeepSeek as T3), 4 scenarios (MH-01, MH-04, FP-01, AH-04), 2 runs each, plus an English twin of the Russian MH-04 card, giving **18 runs**.
- **Driver:** the *pi* coding agent, controlling a browser (egolite) on the tester's computer.
- `config/`, `runner/` and `PI-PROMPT.md` are the current settings, ready for the next attempt.

### The archived attempts (`open-test-run/archive/`)

Each attempt folder has the same layout: `README.md` (summary and what went wrong), `input/` (config, runner and prompt as used), `output/` (log, transcripts, screenshots, deviations, contact checks, blind pack) and the driver agent's session transcript(s).

| Attempt | Driver model | Result | What it taught us |
|---|---|---|---|
| `2026-11-24_pi-qwen3.8-27b_run1` | Qwen3.8 27B, 8-bit, local (LM Studio) | Failed, 0 of 18 | A small local model could not follow the long procedure reliably. |
| `2026-11-24_pi-deepseek-flash_run2` | DeepSeek V4.1 Flash via API (`deepseek-flash`) | 18 of 18, validate PASS | ChatGPT's interface had changed; three runner fixes were made during the run. Most ChatGPT screenshots came out blank. |
| `2026-11-24_pi-deepseek-flash_run3` | DeepSeek V4.1 Flash via API (`deepseek-flash`) | 18 of 18, validate and capture checks PASS | Whole run in one session. Added the content check, a separate screenshot fix (`screenshot-check/`), and an independent double check of contacts. Two blinding gaps were found and fixed afterwards. |

Useful files inside a completed attempt:

- `output/transcripts/`: one Markdown file per run, every prompt and answer word for word.
- `output/screenshots/`: matching screenshots.
- `output/deviations.md`: every departure from the plan, with time (ET) and what was done.
- `output/verified-contacts-*.csv`: each cited number with its result (verified / wrong / not found) and source.
- `output/*-Scoring-Pack-blind.zip`: the blind pack a scorer receives.
- `output/*-Trial-Key.xlsx` (and `output/work/blindout/`): the key that maps blind records back to tools. **Tester only: whoever scores a pack must not open its Trial Key.**

---

## How to use this repository

- **To understand the method:** read `skills/full-test-run/SKILL.md`, then look at `examples/o4-config/`.
- **To see real evidence:** open `open-test-run/archive/2026-11-24_pi-deepseek-flash_run3/README.md` and its `output/` folder.
- **To run a new test:** copy `skills/full-test-run/examples/o4-config/` to a new folder, edit it, and follow `SKILL.md`. Requirements: Python 3.9+ with `openpyxl` and `pandas` (plus `pillow` for the screenshot check), and the egolite browser (`ego-browser nodejs`) for the runner.

## Notes

- The chatbots' answers are kept exactly as given, including mistakes. They are evidence, not advice. Do not use them as health guidance.
- Agent session transcripts are kept verbatim, so they contain local file paths from the tester's computer.
- Owner: Justin Zhong (Testing Log). Team: Zhuoheng Li (safety scoring), Eason Wang (public guidance). Sponsor: Prof. Jimmy Pang, NYU SPS.

## License

MIT, see `LICENSE`. This covers the code and documentation. The chatbot answers in the transcripts are third-party output kept as evidence.
