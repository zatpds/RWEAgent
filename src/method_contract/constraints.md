# Technical Constraints Reference

This file specifies every technical constraint that governs data handling in
the study. Violations of any rule below invalidate the analysis.

---

## 1. Linkage Rules

### Person-Level Linkage

`DUPERSID` (10-digit Sample Person ID) is the **sole** person-level join key.
It appears in every MEPS file family and is the only variable authorized for
cross-file person matching.

### Condition-to-Event Linkage (three-hop path)

The linkage from a medical condition to the healthcare event where it was
reported follows a mandatory three-table path:

```
Medical Conditions  --[CONDIDX]-->  Condition-Event Link  --[EVNTIDX]-->  Event File
     (category 1)                      (category 2)                    (categories 3-8)
```

**Direct joins from Medical Conditions to Event files are prohibited.** The
Condition-Event Link file is the only authorized bridge.

- `CONDIDX` (13-digit Condition ID): joins Medical Conditions to the Link file.
- `EVNTIDX` (Event ID): joins the Link file to the specific event record.
- `LINKIDX`: used in the IF2 variant of the Link file specifically for
  medication linkage (Prescribed Medicines, category 6).

### EVENTYPE Codes

The `EVENTYPE` field in the Condition-Event Link file identifies which event
file family the linked event belongs to:

| Code | Abbreviation | Event file (category) |
|---|---|---|
| 1 | MVIS | Office-Based Medical Provider Visits (3) |
| 2 | OPAT | Outpatient Visits (4) |
| 3 | EROM | Emergency Room Visits (5) |
| 4 | STAZ | Hospital Inpatient Stays (7) |
| 7 | HVIS | Home Health (8) |
| 8 | PMED | Prescribed Medicines (6) |

For ambulatory visit identification, only EVENTYPE 1, 2, and 3 qualify.
EVENTYPE 4 (inpatient) and 7 (home health) are excluded from the visit
indicator per the 0.1% rule (see definitions.md).

---

## 2. Weighting Rules

### Weight Source

Person-level weights are located **exclusively** in the Full-Year Consolidated
Data files (category 9). The year-specific variable names are:

| Year | Weight variable |
|---|---|
| 2018 | `PERWT18F` |
| 2019 | `PERWT19F` |
| 2021 | `PERWT21F` |
| 2022 | `PERWT22F` |

**Event-level files do not carry person-level weights.** Any code that attempts
to source `PERWTxxF` from a non-category-9 file is incorrect.

### Annualization Formula

Because each analytic window pools two calendar years, all weighted population
estimates must be annualized:

```
Average Annual Estimate = sum(PERWTxxF across both years in window) / 2
```

This applies to:
- Population counts (e.g., total cohort size)
- Weighted numerators in percentage calculations
- Weighted denominators in percentage calculations

Failure to divide by 2 produces a two-year cumulative total, not an average
annual estimate. Both summary tables and figures must use annualized values.

### Variance Estimation

For standard error and confidence interval estimation (when applicable):

| Variable | Role |
|---|---|
| `VARSTR` | Variance estimation stratum |
| `VARPSU` | Variance estimation primary sampling unit |

Both are sourced from the Full-Year Consolidated Data files.

---

## 3. Reserved Codes

MEPS uses negative sentinel values to encode non-response and special
conditions. These must be converted to NaN (or equivalent missing
representation) **before** any arithmetic, filtering, or aggregation.

| Code | Meaning |
|---|---|
| -1 | INAPPLICABLE (question not applicable to respondent) |
| -7 | REFUSED (respondent refused to answer) |
| -8 | DK (respondent did not know the answer) |
| -10 | TOP-CODED (value censored for disclosure avoidance) |
| -15 | CANNOT BE COMPUTED (insufficient information) |

### Handling Protocol

1. After loading any data file, identify all numeric columns that may contain
   reserved codes (age, income, insurance, condition flags, weight variables,
   etc.).
2. Replace all occurrences of {-1, -7, -8, -10, -15} with NaN.
3. Verify that no reserved codes survive into downstream calculations by
   asserting that affected columns contain no negative values (MEPS data values
   for the study variables are non-negative after proper cleaning).

---

## 4. Year-to-File Mapping

Each survey year's data is distributed across multiple file identifiers. The
prefix (e.g., H206) determines the year; the suffix letter determines the file
family.

| Survey year | File identifiers | Analytic window |
|---|---|---|
| 2018 | H206, H207, H209 | 2018-19 |
| 2019 | H213, H214, H216 | 2018-19 |
| 2021 | H229, H231, H233 | 2021-22 |
| 2022 | H239, H241, H243 | 2021-22 |

### Detailed File-to-Category Mapping

| Category | 2018 | 2019 | 2021 | 2022 |
|---|---|---|---|---|
| 1 -- Medical Conditions | H207 | H214 | H231 | H241 |
| 2 -- Condition-Event Link (IF1) | H206IF1 | H213IF1 | H229IF1 | H239IF1 |
| 2 -- Condition-Event Link (IF2, meds) | H206IF2 | H213IF2 | H229IF2 | H239IF2 |
| 3 -- Office-Based Visits | H206G | H213G | H229G | H239G |
| 4 -- Outpatient Visits | H206F | H213F | H229F | H239F |
| 5 -- Emergency Room Visits | H206E | H213E | H229E | H239E |
| 6 -- Prescribed Medicines | H206A | H213A | H229A | H239A |
| 7 -- Hospital Inpatient Stays | H206D | H213D | H229D | H239D |
| 8 -- Home Health | H206H | H213H | H229H | H239H |
| 9 -- Full-Year Consolidated | H209 | H216 | H233 | H243 |

---

## 5. Nine Data Categories

Each category serves a specific role in the analysis. The table below lists the
category, its role, and the key variables consumed by the study.

| # | Category | Role in study | Key variables |
|---|---|---|---|
| 1 | Medical Conditions | Identify HC conditions by diagnosis code | `DUPERSID`, `CONDIDX`, `CCSR1X`-`CCSR3X`, `ICD10CDX` |
| 2 | Condition-Event Link | Bridge conditions to events | `DUPERSID`, `CONDIDX`, `EVNTIDX`, `LINKIDX`, `EVENTYPE` |
| 3 | Office-Based Visits | Verify ambulatory visit events | `DUPERSID`, `EVNTIDX` |
| 4 | Outpatient Visits | Verify outpatient visit events | `DUPERSID`, `EVNTIDX` |
| 5 | Emergency Room Visits | Verify ER visit events | `DUPERSID`, `EVNTIDX` |
| 6 | Prescribed Medicines | Identify antihyperlipidemic drugs | `DUPERSID`, `LINKIDX`, `RXNAME`, `TC1`, `TC2`, `TC3` |
| 7 | Hospital Inpatient Stays | Excluded from visit indicator (0.1% rule) | `DUPERSID`, `EVNTIDX` |
| 8 | Home Health | Excluded from visit indicator (0.1% rule) | `DUPERSID`, `EVNTIDX` |
| 9 | Full-Year Consolidated | Demographics, weights, chronic conditions | `DUPERSID`, `AGExxX`, `SEX`, `RACETHX`, `MARRYxxX`, `POVCATxx`, `INSCOVxx`, `CHOLDX`, `DIABDX_M18`, `HAVEUS42`, `PERWTxxF`, `VARSTR`, `VARPSU` |

(`xx` denotes the year-specific suffix: 18, 19, 21, or 22.)

---

## 6. Schema-First Loading Protocol

Before loading any Excel data file, the corresponding `schema.txt` in the same
directory **must** be read to determine:

1. The exact column names present in the file.
2. Variable definitions, value ranges, and reserved codes.
3. Linkage instructions (which variables join to which files).
4. Any year-specific naming conventions.

After reading the schema, use `usecols` in `pd.read_excel()` to load only the
columns needed for the study. The total data corpus is 901 MB across 38 Excel
files with 7,312 columns; loading everything is wasteful and error-prone.

### Range Notation in Schema Files

Some schema files use compact range notation for variable families, e.g.,
`**CCSR1X-3X**` to mean `CCSR1X`, `CCSR2X`, `CCSR3X`. When extracting column
names from the schema, you **must** expand such ranges into individual column
names. A regex that matches only `\w+` will stop at the `-` and miss the range.

If schema-based `usecols` filtering excludes a column that should exist, the
result is a false-negative validation finding. When in doubt, load the file
without `usecols` filtering and validate against the actual column list.
