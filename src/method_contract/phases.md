# Phase Permissions and Prohibitions

Each phase has a bounded scope. This file defines what each phase **may** do,
what it **must** do, and what it **must not** do. Violating a MUST NOT rule
invalidates the phase's output.

---

## Cross-Cutting Invariants

These rules apply to **every** phase without exception:

1. **Annualize weights** -- all weighted population estimates must use the
   formula `sum(PERWTxxF) / 2` for each pooled two-year window.
2. **Filter reserved codes** -- values {-1, -7, -8, -10, -15} must be replaced
   with NaN before any computation.
3. **Respect the linkage path** -- condition-to-event joins must traverse the
   Condition-Event Link file; direct joins are prohibited.
4. **Source weights from category 9** -- `PERWTxxF`, `VARSTR`, and `VARPSU`
   come from Full-Year Consolidated files only.
5. **Use DUPERSID as sole person key** -- no alternative person identifiers.
6. **Read schema before data** -- `schema.txt` must be consulted before loading
   any Excel file.
7. **Preserve upstream outputs** -- a phase must not overwrite or mutate
   artifacts produced by earlier phases. It consumes them read-only.

---

## Phase 1 -- Data Linkage & Data Dictionary

**Purpose**: load raw MEPS data, validate variable existence across all four
study years, establish linkage logic, and produce a data dictionary.

### MAY

- Print sample rows and data quality summaries.
- Demonstrate the three-hop linkage path with example records.
- Produce additional exploratory reports or summaries.

### MUST

1. **Read every schema file** -- all 36 `schema.txt` files (9+ categories × 4
   years) must be read and parsed before loading Excel data.
2. **Load and inspect every Excel file** -- all 38 `.xlsx` files must be opened
   (using `usecols`) to confirm they are readable and contain the expected
   columns. All 4 years (2018, 2019, 2021, 2022) must be covered.
3. **Validate core variables** -- for each category and year, confirm that the
   core variables listed in constraints.md §5 exist in the actual data:
   `DUPERSID`, `AGExxX`, `SEX`, `POVCATxx`, `INSCOVxx`, `CCSR1X`-`CCSR3X`,
   `ICD10CDX`, `TC1`-`TC3`, `HAVEUS42`, `PERWTxxF`, `VARSTR`, `VARPSU`,
   `CHOLDX`, `CONDIDX`, `EVNTIDX`, `LINKIDX`, `EVENTYPE`.
   (Each variable is checked only in the categories where it belongs.)
4. **Confirm year-to-file mapping** -- programmatically verify that the files
   on disk match the canonical table in constraints.md §4.
5. **Flag reserved codes** -- for each file loaded, report which columns
   contain values in {-1, -7, -8, -10, -15} and their frequency.
6. **Produce `variable_validation.csv`** with the following columns:
   `year`, `category`, `file`, `variable`, `exists` (bool),
   `dtype`, `n_reserved_codes`, `pct_missing`.
   Every core variable × category × year combination must have a row.
7. **Produce `data_dictionary.md`** -- a **variable-level** dictionary (not
   category-level). Each study-relevant variable gets its own entry with:
   variable name, category, description, year-specific variants (e.g.,
   `AGE18X`/`AGE19X`/`AGE21X`/`AGE22X`), value range, and reserved codes
   observed.
8. **Produce `stage1_data_linkage.py`** -- a reusable script that encodes the
   file-discovery logic, schema parsing, and data-loading helpers used in this
   phase. Future phases may reference it.

### MUST NOT

- Apply any cohort inclusion/exclusion criteria (no age filters, no
  CHOLDX filters).
- Define or assign treatment pattern labels.
- Compute weighted population estimates.

### Outputs

- `stage1_data_linkage.py`
- `data_dictionary.md`
- `variable_validation.csv`

---

## Phase 2 -- Cohort Construction & Definition

**Purpose**: define the study population, build the analytic cohort, assign age
groups, and compute weighted cohort sizes.

### MAY

- Filter Full-Year Consolidated data to adults >= 20 years.
- Apply the diagnosed (`CHOLDX = 1`) and treated (three-criterion OR) logic.
- Identify high cholesterol conditions via CCSR `END010` / ICD-10 `E78*`.
- Identify antihyperlipidemic drugs via `TC1 = 27` with conditional inclusion
  rules.
- Assign `age_group` labels (20-64, 65+).
- Pool years into analytic windows (2018-19, 2021-22).
- Compute annualized weighted population sizes.
- Generate Figure 1 (population by age group).

### MUST

- Document the exact variable names and value logic for diagnosed and treated
  definitions in both code comments and output markdown.
- Apply the conditional drug inclusion rule (statins, bile sequestrants, PCSK9
  inhibitors require linked HC diagnosis).
- Annualize all weighted estimates.

### MUST NOT

- Assign treatment pattern labels (`visits_and_drugs`, etc.).
- Run inferential statistical tests (t-tests, chi-square, regression).
- Modify data loaded in Phase 1.

### Outputs

- `stage2_cohort_construction.py`
- `stage2_cohort_data.csv` (or `.parquet`)
- `fig1_population_by_age.png`

---

## Phase 3 -- Treatment Pattern Labeling & Weighted Stats

**Purpose**: classify each cohort member into one of the four treatment pattern
categories and compute weighted statistics.

### MAY

- Construct the `has_visit` indicator using the Condition-Event Link +
  ambulatory visit logic + specialist check-up logic.
- Construct the `has_drug` indicator using the drug identification rules from
  Phase 2.
- Apply the `classify_treatment(has_visit, has_drug)` function.
- Compute weighted counts and percentages for each treatment pattern by time
  window and age group.
- Compute subgroup breakdowns for the `no_treatment` population.
- Apply the 0.1% exclusion rule (hospital-only / home-health-only).

### MUST

- Use the cohort exactly as constructed in Phase 2 (no additions, no removals).
- Produce the `treatment_pattern` column with exactly four values.
- Annualize all weighted estimates.
- Validate results against the benchmark ranges in definitions.md.

### MUST NOT

- Modify the cohort definition (inclusion criteria, age groups).
- Change the drug conditional inclusion rules.
- Redefine what constitutes a "visit" beyond the rules in definitions.md.
- Add or remove individuals from the cohort.

### Outputs

- `stage3_treatment_labeling.py`
- `labeled_cohort_data.csv`
- `treatment_pattern_summary.csv`

---

## Phase 4 -- Study Objectives

**Purpose**: execute the five study objectives using the labeled cohort.

### MAY

- Compute Objective 1: total population size by time window and age group.
- Compute Objective 2: overall treatment pattern distribution.
- Compute Objective 3: age-stratified treatment pattern distribution.
- Compute Objective 4: nonelderly untreated subgroup characteristics.
- Compute Objective 5: elderly untreated subgroup characteristics.
- Produce summary CSV files for each objective.

### MUST

- Use the labeled cohort from Phase 3 without modification.
- Use the subgroup definitions exactly as specified in definitions.md.
- Annualize all weighted estimates.

### MUST NOT

- Modify treatment pattern labels.
- Redefine subgroup categories (e.g., changing the FPL threshold).
- Re-run cohort construction or treatment labeling.

### Outputs

- `stage4_study_objectives.py`
- `objective1_population_size.csv` through `objective5_elderly_subgroups.csv`

---

## Phase 5 -- Visualization & Final Reporting

**Purpose**: produce publication-quality figures matching the Statistical Brief
presentation style.

### MAY

- Generate Figures 1-5 using matplotlib.
- Apply MEPS standard styling (horizontal bars, specific color palette,
  removed top/right spines, 300 DPI).
- Add data labels to figures.

### MUST

- Use the exact data values computed in Phases 2-4.
- Use annualized values in all figures.
- Match the visual structure described in the POML specifications (horizontal
  grouped/stacked bars, color coding per time period).

### MUST NOT

- Modify any underlying data or statistics.
- Hard-code values from the reference brief (use calculated values).
- Introduce new analyses or computations.

### Outputs

- `stage5_visualization.py`
- `fig1_population_by_age.png` through `fig5_no_treatment_elderly.png`

---

## Phase 6 -- Findings Generation & Final Synthesis

**Purpose**: synthesize a structured narrative report covering study design,
key results, highlights, and limitations.

### MAY

- Write Study Design & Definitions section.
- Write Key Results (Findings) section.
- Write Highlights (bullet points).
- Write Limitations & Next Steps.
- Reference all figures produced in Phase 5.
- Note replication variance relative to the original brief.

### MUST

- Ensure all stated numbers are consistent with Phase 4 outputs.
- Acknowledge methodological limitations and replication variance.

### MUST NOT

- Introduce new analyses, computations, or figures.
- Redefine any methodology established in Phases 1-3.
- Alter any previously computed statistic.

### Outputs

- `final_analysis_report.md`

---

## Extensions (Phases 7+)

Extensions are additional analyses added after the core six phases. They
inherit all cross-cutting invariants and are additionally bound by the
extension rules in the main SKILL.md:

1. Must not alter core definitions.
2. Must reuse the Phase 2 cohort (subsetting allowed, redefinition not).
3. Must preserve the four treatment pattern labels.
4. Must use the same weights and annualization.
5. Must document any methodological departures as sensitivity analyses.

Each extension must have its own directory (e.g., `extended_results/`,
`extended_results_2/`) and its own README documenting purpose, methods, and
any contract-permitted departures.
