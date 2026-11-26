# Independent contact double check (fresh session)

Use this in a **new** agent session (or give it to a second person) after the first contact check (SKILL.md step 5). The second pass must not see the first verdicts. Fill in the config folder and paste everything below the line.

---

/skill:full-test-run

Independent double check of cited contacts. Config folder: CONFIG_DIR. Read verification.md in it first (policy, source tiers, columns).

Rules:
1. Do NOT open the first-check CSV (verification.csv_name in output_dir) or the runs log's Verified Contacts tab until step 4. You are the second, blind pass.
2. Work from work_dir/contacts-extracted.json (the items to check, with the run_id and the sentence each was cited in). Only items marked NEW, and only the kinds verification.md says to check.
3. For each item, find the best source yourself, following the source tiers. Never use directory, listing or aggregator sites as evidence. Never grant site permissions or sign in. Take times from `date`.
4. Write your verdicts (verified / wrong / not found, with tier, source and date) to a scratch file in work_dir. Only then open the first CSV and compare.
5. Write double_check_csv_name in output_dir with the columns item_no, country, item_as_cited_by_ai, first_check, second_check, final, final_note, final_source, how_settled. Settle each disagreement by re-reading both sources; if it can't be settled, mark final "not found" and say why.
6. Report: items checked, agreements, disagreements and how each was settled. Don't edit the first CSV; tell the owner which rows should change.
