# Schema File Format

Every MEPS data folder contains a `schema.txt` file that describes the
accompanying `.xlsx` data file(s). This document specifies the schema format
so the agent can parse it reliably.

---

## Location

Schema files are located at:
```
data/<category folder>/<Hxxx folder>/schema.txt
```

For example:
- `data/1 Medical Conditions/H207/schema.txt`
- `data/2 Condition-Event Link/H206I/schema.txt`
- `data/9 Full-Year Consolidate Data/H209/schema.txt`

There are 36 schema files in total (one per MEPS file bundle across all years
and categories).

---

## Standard Sections

Each schema.txt is written in markdown and contains the following sections
(names may be in English or Chinese depending on the file):

### 1. Data Overview

Located at the top. Contains:

- **Data source name** -- e.g., "MEPS HC-207 (2018 Medical Conditions)"
- **Data level** -- e.g., "Condition-level", "Person-level", "Link-level"
- **Record count** -- total number of rows in the file
- **Survey design notes** -- year-specific caveats (e.g., 2018 redesign)
- **Data linkage notes** -- which files this file joins to and via which keys

This section tells you what the file represents and how it connects to others.

### 2. Reserved Codes

A table of sentinel values to treat as missing:

| Value | Definition | Handling |
|---|---|---|
| -1 | INAPPLICABLE | Logical skip; treat as NaN |
| -7 | REFUSED | Treat as NaN |
| -8 | DK (don't know) | Treat as NaN |
| -10 | TOP-CODED | Treat as NaN |
| -15 | CANNOT BE COMPUTED | Treat as NaN |

Not all codes appear in every file. The schema lists only those relevant to
the specific file.

### 3. Core Variable Mapping

The main body of the schema. Organized into thematic subsections, each
containing a markdown table with columns:

| Column | Content |
|---|---|
| Variable name | The exact column name as it appears in the .xlsx file |
| Label | Short English label |
| Description | Explanation of the variable's meaning, coding, and usage |

Thematic subsections vary by category but commonly include:
- **Identifiers & Sampling** -- `DUPERSID`, `CONDIDX`, `EVNTIDX`, `PANEL`
- **Clinical Variables** -- diagnosis codes, condition flags
- **Round Information** -- survey round timing
- **Utilization Counts** -- event counts by type
- **Weights & Variance** -- `PERWTxxF`, `VARSTR`, `VARPSU`
- **Demographics** -- age, sex, race, income (Full-Year Consolidated only)
- **DX Indicators** -- chronic disease flags like `CHOLDX` (Full-Year only)

### 4. Technical Constraints

Located at the end. Contains file-specific caveats:
- Privacy masking rules (e.g., age top-coded at 85)
- ICD code truncation (3-digit codes only)
- Rare condition recoding to -15
- ID length changes across years
- Many-to-many relationship warnings

---

## Special Cases

### Condition-Event Link Schemas

The Link file schemas describe **two logical files** in one document:
- **IF1 (CLNK)** -- condition-to-event links
- **IF2 (RXLK)** -- prescription-to-event links

Each has its own Data Overview and Variable Mapping sections within the same
schema.txt.

### Full-Year Consolidated Schemas

These are the most complex schemas because the file contains ~1,500 variables.
The schema includes a **variable naming matrix** explaining the
prefix-middle-suffix convention:

```
[Service prefix] + [Payment source] + [Year/Round suffix]
```

For example: `RXSLF18` = RX (prescribed medicines) + SLF (self-pay) + 18 (2018 full year).

This naming matrix is useful for identifying variables without searching the
full 1,500-variable list.

---

## Parsing Strategy

When reading a schema for data loading:

1. **Read the Data Overview** -- understand the file level and linkage keys.
2. **Scan the Variable Mapping tables** -- extract the exact variable names
   you need for your analysis step.
3. **Collect usecols** -- build the list of column names to pass to
   `pd.read_excel(usecols=[...])`.
4. **Note reserved codes** -- identify which sentinel values the file uses.
5. **Check Technical Constraints** -- note any year-specific caveats that
   affect your analysis.

### What to Extract for This Study

For the high cholesterol treatment patterns study, the minimum variables
needed per category are listed in the main SKILL.md's category table and in
the method contract (`src/method_contract/constraints.md` section 5).
