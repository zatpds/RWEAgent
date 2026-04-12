---
name: ahrq-brief-replication
description: >-
  Defines the five replication targets from AHRQ Statistical Brief #566,
  figure specifications, and what "matching the brief" means at structural
  and quantitative levels. Use when computing study objectives, producing
  figures, or comparing results to the reference brief.
---

# AHRQ Brief Replication Skill

This skill governs **Phase 4** (Study Objectives) and **Phase 5**
(Visualization). It operates under the method contract and assumes the labeled
cohort from the cholesterol-cohort-and-labeling skill is available.

The gold standard is **AHRQ Statistical Brief #566** (`papers/stat566.pdf`):
"Treatment Patterns for High Cholesterol Among Adults Aged 20 and Over."

## 1. The Five Study Objectives

| # | Description | Input | Output artifact |
|---|---|---|---|
| 1 | Total HC population size by time window and age group | Cohort with weights | `objective1_population_size.csv` |
| 2 | Overall treatment pattern distribution | Labeled cohort with weights | `objective2_treatment_patterns.csv` |
| 3 | Age-stratified treatment pattern distribution | Labeled cohort with weights | `objective3_age_stratified.csv` |
| 4 | Nonelderly (20-64) untreated subgroup characteristics | no_treatment subset, nonelderly | `objective4_nonelderly_subgroups.csv` |
| 5 | Elderly (65+) untreated subgroup characteristics | no_treatment subset, elderly | `objective5_elderly_subgroups.csv` |

Full objective specifications: [objectives.md](objectives.md)

## 2. The Five Figures

| # | Title | Type | Corresponds to |
|---|---|---|---|
| 1 | Population by age group | Horizontal grouped bars | Objective 1 |
| 2 | Overall treatment patterns | Horizontal stacked bars | Objective 2 |
| 3 | Treatment patterns by age | Horizontal stacked bars | Objective 3 |
| 4 | Nonelderly untreated subgroups | Horizontal grouped bars | Objective 4 |
| 5 | Elderly untreated subgroups | Horizontal grouped bars | Objective 5 |

Full figure specifications: [figure_specs.md](figure_specs.md)

## 3. What "Matching the Brief" Means

Replication fidelity is assessed at two levels:

### Structural Match

The replication must reproduce the **same analytic structure** as the brief:

- Same population definition (diagnosed OR treated, age >= 20)
- Same treatment pattern categories (four-class)
- Same age stratification (20-64, 65+)
- Same subgroup dimensions (gender, income, USC, insurance/drug coverage)
- Same time windows (2018-19, 2021-22)
- Same figure types (horizontal bars, grouped or stacked as appropriate)

### Quantitative Match

The brief's published numbers serve as **sanity-check benchmarks**, not exact
targets. Differences are expected because:

- Visit mapping: the brief may define "HC-related visit" slightly differently
- Drug class scope: `TC1 = 27` captures the full antihyperlipidemic class;
  the brief may use narrower or broader definitions
- Weight implementation: minor differences in reserved-code handling or
  edge-case treatment

**Acceptable**: results that preserve the same rank ordering of subgroups,
the same direction of temporal trends, and population estimates within a
reasonable range of the benchmarks.

**Not acceptable**: reversed trends, missing subgroups, dramatically different
population sizes (off by more than ~20%), or treatment pattern distributions
that violate known epidemiological patterns.

## 4. Phase Boundaries

| Phase | MAY | MUST NOT |
|---|---|---|
| Phase 4 (Objectives) | Compute all five objectives, produce summary CSVs | Modify treatment labels, redefine subgroups, re-run labeling |
| Phase 5 (Visualization) | Produce Figures 1-5, apply styling | Modify data, hard-code values from the brief, introduce new analyses |

## 5. Key Rules

- **Use calculated values**: never hard-code numbers from the reference brief
  into figures or tables. All values must come from your own computation.
- **Annualize**: all weighted estimates are divided by 2 (pooled two-year
  windows).
- **Report actual values**: even when they differ from benchmarks, report what
  your analysis produces. Note discrepancies in findings.

## Enforcement Checklist

```
AHRQ Brief Replication Audit
- [ ] Five objectives computed (population, overall patterns, age-stratified, nonelderly subgroups, elderly subgroups)
- [ ] Five output CSVs produced with correct structure
- [ ] Five figures produced matching the brief's visual structure
- [ ] All values computed from data (nothing hard-coded from the brief)
- [ ] All weighted estimates annualized
- [ ] Subgroup definitions match the method contract
- [ ] Structural match confirmed (categories, groupings, figure types)
- [ ] Quantitative benchmarks checked (within reasonable range)
- [ ] Phase 4 did not modify labels; Phase 5 did not modify data
```
