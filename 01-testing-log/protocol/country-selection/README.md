# Country selection inputs (Objective 1, Oct 21–22, 2026)

These are the files behind the country ranking described in `../../METHODOLOGY.md`, section 2.

| File | What it is |
|---|---|
| `candidates.csv` | The 46 low- and middle-income candidate countries with the four need indicators (maternal mortality 2023, adolescent birth rate 2024, unmet need for family planning, past-12-month intimate partner violence), FGM prevalence, internet use 2024, English use, region and survey years, as pulled on Oct 21, 2026 (World Bank WDI and survey sources). |
| `score.py` | Computes the need score: the mean of the four min-max normalised indicators (a missing value gets the median normalised score) and the rank. |
| `ranked.csv` | The output of `python3 score.py candidates.csv ranked.csv`. Re-running it reproduces this file exactly. |

How the four countries came out of the ranking:

- Filters: English official or widely used (`english` = yes) and internet use of at least about 25%. Ten countries pass. In need order the first three are Liberia (2), Nigeria (9) and Sierra Leone (16).
- Nigeria and Sierra Leone were selected. Sierra Leone is also the high-FGM country (83%). Liberia was kept as an optional fifth country and not tested.
- Kenya (rank 38 here) was chosen by the team from the remaining English-speaking countries. Its rank uses the WDI maternal mortality figure of 149; the verified UN MMEIG figure is 379 (`../country-indicators-verified.csv`), which would rank it higher.
- Kyrgyzstan (Osh Region) is not in the 46-country list. The team added it on Oct 22, 2026 as the one local-language (Russian) subset and the second region.

The values in `candidates.csv` are the Oct 21 pull. The values used in the report and the methodology were re-checked against their sources on Oct 22 and are in `../country-indicators-verified.csv`.
