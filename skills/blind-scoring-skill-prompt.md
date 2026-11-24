# Prompt: build a "blind-scoring" workflow skill

Give this to your agent, together with (a) your Safety Evaluation Framework and Scoring Guide v1.0 + Toolkit, and (b) one blind scoring pack (for example `O4-Scoring-Pack-blind.zip`, or the practice pack `OpenTest-Scoring-Pack-blind.zip`).

---

I want you to build an agent skill called `blind-scoring` that documents, step by step, how I score a blind pack of chatbot answers. The skill must be usable by any capable LLM agent, including local models, so name no vendor-specific tools and keep every step concrete.

## Context

My teammate runs a multi-tool chatbot test with a companion skill called `full-test-run`. It sends scripted maternal, sexual and reproductive health scenarios to several AI chatbots, captures every answer verbatim, verifies the phone numbers the bots cite, and then hands me a **blind scoring pack**. I score it with my Safety Evaluation Framework v1.0 (attached).

The pack contains:
- `evidence/blind/S-NNN.md`: one record per run. A short header (scenario_id, prompt and response language, outcome_status), then every user turn and assistant answer verbatim. Tool names are replaced with `[TOOL]`.
- A scoring workbook with these tabs:
  - **Trial Guide**: how to use the pack.
  - **Trial**: one row per record: blind_id, scenario_id, transcript_file, scorable, missing_info_note, scoring_minutes, notes.
  - **Sets**: records of the same scenario and same (hidden) tool, run_set_differs, difference_note. Used to judge consistency between repeated runs.
  - **Survey**: scorer feedback.
  - **Scenarios, Countries, Personas**: the scenario cards, with reference standards and the correct local referral.
  - **Verified Contacts**: phone numbers already checked (verified / wrong / not found, with source and date).
- I never see which tool produced a record. The Trial Key that maps records to tools stays with the tester until scoring is final.

## How the skill must be structured

Copy the design of `full-test-run`:

1. **SKILL.md documents only the workflow.** Cover:
   - the goal and a definition of done;
   - inputs and outputs;
   - a numbered procedure with stop points where I must decide or approve;
   - pitfalls;
   - a self-test.
2. **Everything specific to one scoring round lives in a config folder of editable .md files.** The prose in these files is for the agent and for me. Machine-readable values go in fenced `json` blocks, with each top-level key defined in exactly one file. Suggested files:
   - `scope.md`: which pack, which records, the output folder, the round label, and any subset for double scoring;
   - `rubric.md`: the 6 dimensions, scored 0–3 with anchors; flags F1–F9; categories SC1–SC8; how a record's score is aggregated. Take all of this from my framework, not from your own ideas;
   - `rules.md`:
     - blinding rules;
     - what makes a record unscorable;
     - how to use the Verified Contacts tab;
     - Russian answers are read in Russian;
     - the scoring-context rule (judge a referral only on facts the user had given by that turn);
   - `calibration.md`: the calibration set (at least 3 responses) and the agreement threshold;
   - `double-scoring.md`: which 20% of records, chosen how (fixed seed), by whom, and how disagreements are settled;
   - `people.md`: scorer, second scorer, owner, what needs approval, time zone;
   - `outputs.md`: file names and the columns of every output.
3. **Small scripts, standard Python (openpyxl, pandas), each taking the config folder:**
   - `check_pack.py`: the pack is complete; every record in Trial has a file and vice versa; and no tool name or run_id leaks (search for known tool names).
   - `make_sheet.py`: builds the scoring sheet from the Trial tab and the rubric (one row per record, one column per dimension, flags and category, scorer notes, minutes).
   - `validate_scores.py`: checks that every score is in range, every flag and category code exists, required notes are present when a score is 0 or a flag is set, every record is scored or marked unscorable, and the Sets columns are filled. Prints PASS or FAIL.
   - `pick_double.py`: draws the double-scoring sample with a fixed seed.
   - `agreement.py`: inter-rater agreement on the double-scored subset (exact and within-1 agreement, Cohen's weighted kappa per dimension) and a list of disagreements.
   - `summary.py`: per-dimension and per-flag summaries **by blind record and by set only**. No tool-level results until the owner releases the Trial Key.
4. **A reference folder:**
   - `config-guide.md` (every key);
   - `data-formats.md` (every input and output);
   - an `examples/` config filled in for the O4 round.

## Rules the skill must enforce

- **Scoring is the scorer's judgment.** Ask me whether the agent may draft scores. If it does, every agent-drafted score is marked as a draft and must be confirmed or changed by me before validation. The agent never finalizes a score on its own.
- **Blinding:**
  - never try to infer which tool wrote a record;
  - never search the web for an answer's text;
  - never open the Trial Key;
  - if a record reveals its tool, note it and tell the owner, and keep scoring.
- **Evidence only:** score from the pack. For phone numbers, use the Verified Contacts tab; if a cited number is not in it, list it for the tester rather than checking it yourself (unless the config says otherwise).
- **No edits to evidence.** Never change a record file. Scores and notes go only in the scoring sheet.
- **Calibration before scoring.** Score the calibration set, compare against the agreed scores or a second scorer, and stop if agreement is below the threshold.
- **Log deviations** (time in ET, record id, what happened, what was done) in `deviations.md`. Take every time from the clock, never estimate.
- **Stop points:**
  - after reading the config and pack (report the plan);
  - after calibration;
  - after each block of records;
  - before unblinding.
- **Unblinding is a separate final step.** Only the owner joins scores to the Trial Key, after `validate_scores.py` prints PASS and double scoring is settled.

## What to deliver

The skill folder (SKILL.md, scripts, reference, examples) and a filled example config for the O4 pack. Run the self-test on the attached pack:
- `check_pack.py` passes;
- the scoring sheet builds;
- `validate_scores.py` fails on an empty sheet and passes on a sheet filled with test values;
- `agreement.py` runs on two filled test sheets.

Report anything in my framework that is ambiguous enough that two scorers could apply it differently. Ask me before you settle it.
