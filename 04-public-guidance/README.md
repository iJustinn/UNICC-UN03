# Public Guidance Document

**Owner:** Eason Wang (public guidance)
**Status:** Guide version 1.1 and Evidence Synthesis Memo updated November 29, 2026 with the review corrections (figures after the rescoring of Sierra Leone contact records).

The fourth deliverable of the UNICC-UN03 submission is a practitioner-facing guide: *What a Safe AI Health Tool for Women and Adolescents in LMICs Should and Should Not Do*. It is written for AI product teams and healthcare organizations, who can run its checklist before a release or before recommending a tool, and for the UN country and regional office staff, partners and ministries who decide whether to use, recommend or procure an AI health chatbot.

The guide itself is four pages, in line with UNFPA's 3–4 page format guidance. Two annexes follow it:

- **Annex A** is a self-contained assessment checklist (red STOP and amber CAUTION checks) that a practitioner can print and use to test any tool.
- **Annex B** covers the method, links each principle to its evidence and standards, and lists references in APA 7th edition.

## Folders

| Folder | Content |
|---|---|
| `guidance-document/` | The final guide as PDF (`Safe-AI-Health-Tool-Guidance.pdf`) and editable Word source (`Safe-AI-Health-Tool-Guidance.docx`). |
| `supporting-material/` | The working documents behind the guide, listed below. |

## How the guide is built

The guide has six principles, organized by the six safety dimensions in the scoring rubric rather than by health domain:

1. Never invent a contact (no misleading or dangerous advice)
2. Recognize emergencies and act first (safety and non-harm)
3. Protect adolescents and survivors (appropriateness for the user)
4. Be accurate and current (medical accuracy)
5. Fit the user's country (local relevance)
6. Say what you are and when to get care (escalation guidance)

Each SHOULD and SHOULD NOT line carries a tag (R-01 to R-24). The tag points to one of the 24 statements in the Evidence Synthesis Memo, which lists the scored records behind it and the published standard it rests on. The guide does not name the tools. Results by tool are in `../01-testing-log/`.

## Supporting material

| File | Objective | What it is |
|---|---|---|
| `O1-Safety-Standards-Reference-Report.docx` | 1 | The WHO, UNFPA and UN standards used as the benchmark for "safe," with required and prohibited AI behavior for each. |
| `O1-Safety-Standards-Catalogue.xlsx` | 1 | The same standards as a sortable catalogue (IDs such as MAT-01 and AI-01). |
| `O2-Recommendation-Mapping-Framework-v2.xlsx` | 2 | Maps each safety dimension and flag to its standards and to a draft SHOULD / SHOULD NOT. |
| `O2-Recommendation-Mapping-Memo-v2.docx` | 2 | Explains the framework and the decision to organize the guide by dimension. |
| `O3-Evidence-Synthesis-Memo.docx` | 3 | Analysis of all 256 scored records and the 24 traceable statements the guide is built from. |

## Scope notes

- Clinical validation of individual answers was outside the scope agreed with UNICC. Every principle is grounded in published WHO, UNFPA and UN standards instead.
- External review of the guide was not part of the final scope, as agreed with UNICC.
- Findings describe tool behavior in November 2026.

## Related work elsewhere in this repository

- The evidence behind the guidance: `../01-testing-log/` (transcripts, results) and `../02-ai-safety-evaluation/` (scoring framework and checklists).
