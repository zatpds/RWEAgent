# MEPS File Catalog

Complete mapping of survey years to file identifiers, data categories, and
file metadata. This is the authoritative reference for resolving any MEPS
file path.

---

## Year-to-Prefix Mapping

| Survey year | Events prefix | Conditions prefix | Full-Year prefix | Analytic window |
|---|---|---|---|---|
| 2018 | H206 | H207 | H209 | 2018-19 |
| 2019 | H213 | H214 | H216 | 2018-19 |
| 2021 | H229 | H231 | H233 | 2021-22 |
| 2022 | H239 | H241 | H243 | 2021-22 |

Year 2020 is excluded from the study design (pandemic disruption year).

---

## Category-to-Suffix Mapping

| # | Category | Suffix | Example (2018) | Example (2022) |
|---|---|---|---|---|
| 1 | Medical Conditions | (own prefix) | H207 | H241 |
| 2a | Condition-Event Link (CLNK) | IF1 | H206IF1 | H239IF1 |
| 2b | Condition-Event Link (RXLK) | IF2 | H206IF2 | H239IF2 |
| 3 | Office-Based Visits | G | H206G | H239G |
| 4 | Outpatient Visits | F | H206F | H239F |
| 5 | Emergency Room Visits | E | H206E | H239E |
| 6 | Prescribed Medicines | A | H206A | H239A |
| 7 | Hospital Inpatient Stays | D | H206D | H239D |
| 8 | Home Health | H | H206H | H239H |
| 9 | Full-Year Consolidated | (own prefix) | H209 | H243 |

---

## Detailed File-to-Category Matrix

| Category | 2018 | 2019 | 2021 | 2022 |
|---|---|---|---|---|
| 1 -- Medical Conditions | H207 | H214 | H231 | H241 |
| 2 -- Condition-Event Link (IF1) | H206IF1 | H213IF1 | H229IF1 | H239IF1 |
| 2 -- Condition-Event Link (IF2) | H206IF2 | H213IF2 | H229IF2 | H239IF2 |
| 3 -- Office-Based Visits | H206G | H213G | H229G | H239G |
| 4 -- Outpatient Visits | H206F | H213F | H229F | H239F |
| 5 -- Emergency Room Visits | H206E | H213E | H229E | H239E |
| 6 -- Prescribed Medicines | H206A | H213A | H229A | H239A |
| 7 -- Hospital Inpatient Stays | H206D | H213D | H229D | H239D |
| 8 -- Home Health | H206H | H213H | H229H | H239H |
| 9 -- Full-Year Consolidated | H209 | H216 | H233 | H243 |

---

## Directory Layout

Files are stored under `data/` using numbered category folders:

```
data/
  1 Medical Conditions/H207/    -> h207.xlsx, schema.txt, h207doc.pdf
  2 Condition-Event Link/H206I/ -> h206if1.xlsx, h206if2.xlsx, schema.txt
  3 Office-Based Medical Provider Visits/H206G/ -> h206g.xlsx, schema.txt
  4 Outpatient Visits/H206F/    -> h206f.xlsx, schema.txt
  5 Emergency Room Visits/H206E/ -> h206e.xlsx, schema.txt
  6 Internal versions of the Prescribed Medicines/H206A/ -> h206a.xlsx, schema.txt
  7 Hospital Inpatient Stays/H206D/ -> h206d.xlsx, schema.txt
  8 Home Health/H206H/          -> h206h.xlsx, schema.txt
  9 Full-Year Consolidate Data/H209/ -> h209.xlsx, schema.txt
```

Each folder contains:
- One or two `.xlsx` data files
- A `schema.txt` describing the file's variables
- An optional `.pdf` documentation file

---

## Corpus Statistics

| Metric | Value |
|---|---|
| Total files | 38 Excel files |
| Total size | ~901 MB |
| Total columns (across all files) | 7,312 |
| Years covered | 2018, 2019, 2021, 2022 |
| Categories | 9 |

---

## Key Variables by Category

| Category | Key variables for this study |
|---|---|
| 1 -- Medical Conditions | `DUPERSID`, `CONDIDX`, `CCSR1X`, `CCSR2X`, `CCSR3X`, `ICD10CDX` |
| 2 -- Condition-Event Link | `DUPERSID`, `CONDIDX`, `EVNTIDX`, `LINKIDX`, `EVENTYPE`, `CLNKIDX` |
| 3 -- Office-Based Visits | `DUPERSID`, `EVNTIDX` |
| 4 -- Outpatient Visits | `DUPERSID`, `EVNTIDX` |
| 5 -- Emergency Room Visits | `DUPERSID`, `EVNTIDX` |
| 6 -- Prescribed Medicines | `DUPERSID`, `LINKIDX`, `RXNAME`, `TC1`, `TC2`, `TC3` |
| 7 -- Hospital Inpatient Stays | `DUPERSID`, `EVNTIDX` |
| 8 -- Home Health | `DUPERSID`, `EVNTIDX` |
| 9 -- Full-Year Consolidated | `DUPERSID`, `AGExxX`, `SEX`, `RACETHX`, `MARRYxxX`, `POVCATxx`, `INSCOVxx`, `CHOLDX`, `DIABDX_M18`, `HAVEUS42`, `PERWTxxF`, `VARSTR`, `VARPSU` |

(`xx` denotes the year-specific suffix: 18, 19, 21, or 22.)
