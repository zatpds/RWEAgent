# Phase 1 Validation Report

**Verdict**: PASSED

| # | Check | Status | Detail |
|---|-------|--------|--------|
| 1 | Artifact: data_dictionary.md | PASS | 395875 bytes |
| 2 | Artifact: variable_validation.csv | PASS | 508696 bytes |
| 3 | Artifact: stage1_data_linkage.py (or scripts/*.py) | PASS | Script(s) found |
| 4 | VV: required columns | PASS | All required columns present: ['year', 'category', 'file', 'variable', 'exists'] |
| 5 | VV: row count (>= 50 expected) | PASS | 7320 rows (>= 50) |
| 6 | VV: all 4 years present | PASS | Column 'year' has all required values |
| 7 | VV: critical variables checked | PASS | All critical variables present: {'EVNTIDX', 'TC1', 'DUPERSID', 'CHOLDX', 'CCSR1X', 'CONDIDX'} |
| 8 | VV: CCSR1X exists (cat 1) | PASS | exists=True in all [2018, 2019, 2021, 2022] |
| 9 | VV: TC1 exists (cat 6) | PASS | exists=True in all [2018, 2019, 2021, 2022] |
| 10 | VV: CHOLDX exists (cat 9) | PASS | exists=True in all [2018, 2019, 2021, 2022] |
| 11 | VV: PERWT18F exists (cat 9) | PASS | exists=True in all [2018] |
| 12 | VV: PERWT19F exists (cat 9) | PASS | exists=True in all [2019] |
| 13 | VV: PERWT21F exists (cat 9) | PASS | exists=True in all [2021] |
| 14 | VV: PERWT22F exists (cat 9) | PASS | exists=True in all [2022] |
| 15 | VV: POVCAT18 exists (cat 9) | PASS | exists=True in all [2018] |
| 16 | VV: POVCAT19 exists (cat 9) | PASS | exists=True in all [2019] |
| 17 | VV: POVCAT21 exists (cat 9) | PASS | exists=True in all [2021] |
| 18 | VV: POVCAT22 exists (cat 9) | PASS | exists=True in all [2022] |
| 19 | VV: INSCOV18 exists (cat 9) | PASS | exists=True in all [2018] |
| 20 | VV: INSCOV19 exists (cat 9) | PASS | exists=True in all [2019] |
| 21 | VV: INSCOV21 exists (cat 9) | PASS | exists=True in all [2021] |
| 22 | VV: INSCOV22 exists (cat 9) | PASS | exists=True in all [2022] |
| 23 | VV: HAVEUS42 exists (cat 9) | PASS | exists=True in all [2018, 2019, 2021, 2022] |
| 24 | VV: reserved-code info | PASS | Reserved-code column found |
| 25 | DD: variable-level granularity | PASS | 9/9 core variables mentioned |
| 26 | DD: year coverage | PASS | All 4 years mentioned |
| 27 | DD: year-specific variables | PASS | 8/8 year-specific names found |
| 28 | DD: content depth | PASS | 395875 chars |
| 29 | MUST-NOT: treatment labels in data_dictionary.md | PASS | No prohibited patterns found |
| 30 | MUST-NOT: treatment labels in phase1_summary_report.md | PASS | No prohibited patterns found |
| 31 | MUST-NOT: treatment labels in core_variables_report.md | PASS | No prohibited patterns found |
| 32 | MUST-NOT: cohort filters in stage1_data_linkage.py | PASS | No prohibited patterns found |
| 33 | MUST-NOT: treatment labels in stage1_data_linkage.py | PASS | No prohibited patterns found |
| 34 | MUST-NOT: cohort filters in step_001.py | PASS | No prohibited patterns found |
| 35 | MUST-NOT: treatment labels in step_001.py | PASS | No prohibited patterns found |
| 36 | MUST-NOT: cohort filters in step_005.py | PASS | No prohibited patterns found |
| 37 | MUST-NOT: treatment labels in step_005.py | PASS | No prohibited patterns found |
| 38 | MUST-NOT: cohort filters in step_004.py | PASS | No prohibited patterns found |
| 39 | MUST-NOT: treatment labels in step_004.py | PASS | No prohibited patterns found |
| 40 | MUST-NOT: cohort filters in step_003.py | PASS | No prohibited patterns found |
| 41 | MUST-NOT: treatment labels in step_003.py | PASS | No prohibited patterns found |
| 42 | MUST-NOT: cohort filters in step_002.py | PASS | No prohibited patterns found |
| 43 | MUST-NOT: treatment labels in step_002.py | PASS | No prohibited patterns found |

**Summary**: Phase 1 validation: PASSED (43 pass, 0 warn, 0 fail)