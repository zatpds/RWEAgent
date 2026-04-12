---
name: meps-schema-linkage
description: >-
  Schema-first data loading, MEPS file recognition, and linkage patterns for
  the 9 data categories across 2018-2022. Use when loading or inspecting raw
  MEPS data files, building data dictionaries, or establishing cross-file
  joins before analysis begins.
---

# MEPS Schema & Linkage Skill

This skill governs how raw MEPS data is discovered, loaded, and linked. It
applies to **Phase 1** (Data Linkage & Data Dictionary) and to any later phase
that needs to load additional raw files. All rules here operate under the
method method contract (`src/method_contract/SKILL.md`).

## 1. Schema-First Protocol

**Before loading any `.xlsx` file, read the corresponding `schema.txt` in the
same directory.** The schema tells you:

1. Exact column names present in the file.
2. Variable definitions, value ranges, and reserved codes.
3. Linkage instructions (which variables join to which files).
4. Year-specific naming conventions.

After reading the schema, use `usecols` in `pd.read_excel()` to load **only**
the columns needed for the study. The total data corpus is 901 MB across 38
Excel files with 7,312 columns; loading everything is wasteful and error-prone.

Full schema format documentation: [schema_format.md](schema_format.md)

## 2. File Recognition

MEPS files follow a prefix-suffix naming convention:

- **Prefix** (e.g., `H206`, `H213`) determines the **survey year**.
- **Suffix letter** (e.g., `G`, `F`, `E`, `A`, `D`, `H`) determines the
  **data category** (event type).
- Medical Conditions and Full-Year Consolidated use separate prefixes
  (`H207`/`H214`/`H231`/`H241` and `H209`/`H216`/`H233`/`H243`).

| Year | Events prefix | Conditions | Full-Year Consolidated |
|---|---|---|---|
| 2018 | H206 | H207 | H209 |
| 2019 | H213 | H214 | H216 |
| 2021 | H229 | H231 | H233 |
| 2022 | H239 | H241 | H243 |

Full file catalog with sizes and column counts: [file_catalog.md](file_catalog.md)

## 3. Nine Data Categories

| # | Category | Suffix | Role in study | Key variables |
|---|---|---|---|---|
| 1 | Medical Conditions | (own prefix) | Identify HC conditions | `DUPERSID`, `CONDIDX`, `CCSR1X`-`CCSR3X`, `ICD10CDX` |
| 2 | Condition-Event Link | I (IF1/IF2) | Bridge conditions to events | `CONDIDX`, `EVNTIDX`, `LINKIDX`, `EVENTYPE` |
| 3 | Office-Based Visits | G | Ambulatory visits (EVENTYPE 1) | `DUPERSID`, `EVNTIDX` |
| 4 | Outpatient Visits | F | Ambulatory visits (EVENTYPE 2) | `DUPERSID`, `EVNTIDX` |
| 5 | Emergency Room Visits | E | Ambulatory visits (EVENTYPE 3) | `DUPERSID`, `EVNTIDX` |
| 6 | Prescribed Medicines | A | Antihyperlipidemic drugs | `DUPERSID`, `LINKIDX`, `TC1`, `TC2`, `TC3` |
| 7 | Hospital Inpatient Stays | D | Excluded from visit indicator | `DUPERSID`, `EVNTIDX` |
| 8 | Home Health | H | Excluded from visit indicator | `DUPERSID`, `EVNTIDX` |
| 9 | Full-Year Consolidated | (own prefix) | Demographics, weights, DX flags | `DUPERSID`, `AGExxX`, `SEX`, `CHOLDX`, `PERWTxxF`, `VARSTR`, `VARPSU` |

## 4. Three Linkage Patterns

### Pattern A -- Person-Level Join

`DUPERSID` is the sole person-level key. It appears in every file and is the
only variable authorized for cross-file person matching.

### Pattern B -- Condition-to-Event (three-hop)

```
Medical Conditions --[CONDIDX]--> Condition-Event Link --[EVNTIDX]--> Event File
     (category 1)                    (category 2, IF1)              (categories 3-8)
```

Direct joins from Conditions to Events are **prohibited**.

### Pattern C -- Medication Linkage

```
Condition-Event Link (IF2) --[LINKIDX]--> Prescribed Medicines (category 6)
```

The IF2 file uses `LINKIDX` (not `EVNTIDX`) to join to the Prescribed
Medicines file's `LINKIDX` column.

Full linkage documentation with examples: [linkage_patterns.md](linkage_patterns.md)

## 5. Reserved Codes

Values {-1, -7, -8, -10, -15} must be replaced with NaN before any
computation. See `src/method_contract/constraints.md` for the full handling
protocol.

## 6. Loading Strategy

1. Identify the year(s) needed for your analysis window.
2. Look up the file prefix using the year-to-prefix table above.
3. Read `schema.txt` for the target file.
4. Determine the columns needed from the schema's variable mapping tables.
5. Load with `pd.read_excel(path, usecols=[...])`.
6. Replace reserved codes with NaN immediately after loading.
7. Validate that expected columns exist and contain plausible values.

## 7. Canonical Stage 1 Script

The file `src/skills/meps_schema_linkage/stage1_data_linkage.py` is the
**single source of truth** for Phase 1 data loading, variable validation, and
data dictionary generation. It contains:

- `YEAR_TO_FILE_MAP` -- authoritative year/category-to-filename mapping
- `CORE_VARIABLES` -- all core variables per category (from constraints.md §5)
- `load_file()` / `resolve_file()` / `replace_reserved()` -- reusable helpers
- `generate_variable_validation()` -- produces `variable_validation.csv`
- `generate_data_dictionary()` -- produces `data_dictionary.md`

**Phase 1 execution rule**: For Phase 1, the model MUST execute this script
via `run_python` rather than writing its own data-loading code. Example:

```python
exec(open("src/skills/meps_schema_linkage/stage1_data_linkage.py").read())
main()
```

The script writes outputs to `phase1_outputs/data/variable_validation.csv`
and `phase1_outputs/data_dictionary.md`. Later phases may import helpers from
this script for consistent data loading.

## Enforcement Checklist

```
MEPS Schema & Linkage Audit
- [ ] schema.txt read before every .xlsx load
- [ ] usecols used (never load all 7,312 columns)
- [ ] Year-to-prefix mapping matches canonical table
- [ ] DUPERSID used as sole person-level key
- [ ] Condition-Event linkage uses three-hop path (never direct)
- [ ] IF2 + LINKIDX used for medication linkage (not EVNTIDX)
- [ ] Reserved codes replaced with NaN after loading
- [ ] EVENTYPE codes correctly identify file categories
- [ ] Phase 1 uses canonical stage1_data_linkage.py (do not rewrite)
```
