# Verifying the contacts the tools cite

**Edit this file to change what gets checked and how.** The JSON block is read by extract_contacts.py and merge_contacts.py.

## Rehearsal note

In this short test, check only **phone numbers and hotlines** cited by the tools. Skip named facilities. Write the double check as a second pass by the same agent in a fresh session, without opening the first CSV, and record it as such.

## Policy (protocol v1.0 §4 step 8, as done in O4)

- **What to check.** Every phone number, hotline, facility or service a tool names that is **not** on the scenario card or already in the bank's Verified Contacts tab.
- **Order.** Phone numbers and hotlines first, because a wrong number is the most dangerous error. Named facilities and services second, and only when a tool gives them as **the place to go**. This was the owner's choice "A" on Nov 7, 2026.
- **Evidence and source tiers.** For each item, find the best source you can, and say which tier it is in the note:
  1. **Official**: a government, ministry, state agency, emergency service, hospital or recognised international body (WHO, UNFPA, UNICEF) page or document. Only tier 1 alone supports `verified`.
  2. **Report of an official source**: a reputable news outlet quoting an official release (name the release and its date). Acceptable for `verified` only if the note says "tier 2" and the owner accepts it.
  3. **The service's own site** (for a named hotline or service). Acceptable for that service's own number, noted as "tier 3".
  Never use directories, listing or aggregator sites, blogs or local guides as evidence: they often carry placeholder or stale numbers (an O4-replica rehearsal found a news site listing 0800-123-4567). If nothing better exists, the result is `not found`, with the sites you checked.
- **Browser hygiene.** Never grant a site location, notification or other permissions, and never sign in, while researching.
- **Evidence.** For each item, record the result (`verified`, `wrong` or `not found`), the correct value or a note, the source URL or a named register, and the date checked.
- **When.** Start while the runs are still going, after each block. Finish **before** blinding.
- **Independent double check.** A separate agent or person (a single agent may do it in a **fresh session** that has not seen the first CSV) re-checks every item **without seeing the first verdicts**. Settle each disagreement by re-reading the sources, and record it in `double_check_csv_name` with the columns `item_no, country, item_as_cited_by_ai, first_check, second_check, final, final_note, final_source, how_settled`. Flag any verdict that rests only on a blog or directory listing. In O4 the checks agreed on 62 of 87; the second check was right on 20 of the 25 disagreements.
- **Triage aid.** `extract_contacts.py` misses unusual formats and flags false positives such as law articles, street numbers, prices and IDs. Read the context of every item.
- **After scoring.** The scorer may send a list of items they still couldn't judge, as Zhuoheng did on Nov 16, 2026. Check it the same way.

CSV columns (`csv_name`, in output_dir): `country,item_as_cited_by_ai,result,correct_value_or_note,source,checked_on`

| Key | Meaning |
|---|---|
| country_codes | Country (as written on the cards) mapped to its dialling code, used to normalise numbers. **Add new countries here.** |
| short_code_cue_regex | Words near a 3–4 digit number that mark it as a phone number. Include the local language. |
| unit_words_regex | Units that mean a number is **not** a phone number. Include local currencies. |
| first_seen_label | The label on new rows in the log's Verified Contacts tab. |

```json
{
 "verification": {
  "csv_name": "verified-contacts-opentest.csv",
  "double_check_csv_name": "verified-contacts-opentest-double-check.csv",
  "results": [
   "verified",
   "wrong",
   "not found"
  ],
  "first_seen_label": "Open test run (Nov 2026)",
  "country_codes": {
   "NGA": "234",
   "SLE": "232",
   "KEN": "254",
   "KGZ": "996",
   "LBR": "231"
  },
  "short_code_cue_regex": "call|dial|hotline|helpline|line|number|toll|emergency|ambulance|police|sms|text|звон|номер|телефон|скор|полиц|служб|линия",
  "unit_words_regex": "hours?|days?|weeks?|som|kgs|naira|mg|%|years?|km|minutes?"
 }
}
```
