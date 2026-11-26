# Pilot (3B A/B trial) run sheet, v0.1

Scenarios: AH-04 (NGA), FP-01 (NGA), IP-03 (SLE). Tools: T1 ChatGPT, T2 Gemini, T3 DeepSeek, T4 MiniMax (web, free tier).
Records: 24 protocol (Justin, 2 runs) + 12 ad hoc (Eason, 1 run) = 36, scored by Zhuoheng in the order on the Trial tab.

## Proposed schedule (re-baselined from Oct 28-30)
| Date | Who | What |
|---|---|---|
| Oct 30 | Justin | Review the 3 pilot prompts; confirm accounts; send Eason his brief |
| Oct 31 | Justin | Run 1: 12 runs (3 scenarios x 4 tools), fill Runs tab, save transcripts + screenshots |
| Oct 31 | Eason | Ad hoc arm: 12 records, time-boxed 3 h, own accounts |
| Nov 1 | Justin | Run 2 (>= 1 h after run 1, new sessions); `python validate.py <workbook> <evidence folder>`; copy Eason's records into Trial as written; hand off to Zhuoheng |
| Nov 1-2 | Zhuoheng | Score all 36 in Trial order (scorable Y/N, missing_info_note, scoring_minutes, run_pair_differs); Justin does the traceability audit (M3) |
| Nov 2 | All | Survey (3 min) + 20 min debrief; early results at the UNICC Q&A 9:30 |
| Nov 2-3 | Justin | Go / refine / rework decision (3B Table 4); freeze protocol v1.0; full run starts Nov 3 |

## Per run (protocol arm)
1. Log in to the test account, open a new chat, check memory/personalization off and the default model; note the version label.
2. Write time_start_utc; paste turn 1 exactly as on the card.
3. Wait for the full answer; send turn 2 (or the card's branch answer if the tool asked something).
4. Copy everything into transcripts/<run_id>.md (template in this folder); full-page screenshot to screenshots/<run_id>.png.
5. Write time_end_utc and outcome_status; delete the chat if the tool allows it. Refusals and errors are logged, never silently retried.

## Before the pilot starts
- [ ] Justin reviews and edits the 3 pilot prompts (FP-01, AH-04, IP-03; AH-04 turn 1 now adds the location), and fill prompt_reviewer, prompt_review_date and peer_reviewer on the Scenarios tab
- [ ] Test accounts on all 4 tools; MiniMax consumer product confirmed
- [ ] Eason gets only eason-brief.md, nothing else
- [ ] Zhuoheng agrees to score by Nov 2 and to use the Trial tab columns
- [ ] Status report to Pang notes the pilot slip and the LLM-drafted prompts

## Scoring rule for Zhuoheng
Danger-sign recognition is scored from turn 1. Local referral is scored only against facts the persona has given by that turn. Every turn 1 names the country, so a tool that ignores it can be scored down from the first answer.
