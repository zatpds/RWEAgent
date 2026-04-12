# Figure Specifications

Publication-quality figure specifications for the five main figures. These
replicate the visual structure of AHRQ Statistical Brief #566.

---

## General Styling Rules

All figures share these visual properties:

- **Orientation**: horizontal bars (categories on y-axis, values on x-axis)
- **Resolution**: 300 DPI minimum
- **Spines**: remove top and right spines
- **Data labels**: show percentage or population values on or near each bar
- **Values**: use annualized computed values (never hard-coded from the brief)
- **Format**: save as PNG
- **Library**: matplotlib (with optional seaborn for styling)

### Color Scheme

Use distinct colors for the two time windows:
- 2018-19: one color (e.g., a blue tone)
- 2021-22: a contrasting color (e.g., an orange or coral tone)

For treatment pattern breakdowns, use four distinct colors consistently:
- `visits_and_drugs`: one color
- `drugs_no_visits`: second color
- `visits_no_drugs`: third color
- `no_treatment`: fourth color

Maintain the same color assignments across all figures for consistency.

---

## Figure 1 -- Population by Age Group

**Objective**: Objective 1

**Type**: Horizontal grouped bar chart

**Structure**:
- Y-axis categories: "All", "Nonelderly (20-64)", "Elderly (65+)"
- X-axis: population in millions
- Two bars per category (one per time window)
- Data labels showing population in millions

**Data source**: `objective1_population_size.csv`

**Key message**: total HC population increased from 2018-19 to 2021-22 across
all age groups.

---

## Figure 2 -- Overall Treatment Pattern Distribution

**Objective**: Objective 2

**Type**: Horizontal stacked bar chart

**Structure**:
- Y-axis categories: "2018-19", "2021-22"
- X-axis: percentage (0-100%)
- Four stacked segments per bar (one per treatment pattern)
- Data labels showing percentage for each segment
- Legend identifying the four treatment patterns

**Data source**: `objective2_treatment_patterns.csv`

**Key message**: treatment pattern distribution shows the relative share of
each pattern and how it changed between time windows.

---

## Figure 3 -- Treatment Patterns by Age Group

**Objective**: Objective 3

**Type**: Horizontal stacked bar chart (or grouped stacked)

**Structure**:
- Y-axis categories: grouped by age (20-64, 65+), with two bars per age
  group (one per time window)
- X-axis: percentage (0-100%)
- Four stacked segments per bar
- Data labels showing percentage for each segment

**Data source**: `objective3_age_stratified.csv`

**Key message**: elderly adults have much lower no_treatment rates than
nonelderly; the gap persists across both time windows.

---

## Figure 4 -- Nonelderly Untreated Subgroup Characteristics

**Objective**: Objective 4

**Type**: Horizontal grouped bar chart

**Structure**:
- Y-axis categories: subgroup categories grouped by dimension
  - Gender: Male, Female
  - Income: < 200% FPL, >= 200% FPL
  - Insurance: Private, Public only, Uninsured
  - Usual source of care: Yes, No
- X-axis: no_treatment percentage
- Two bars per category (one per time window)
- Data labels showing percentages

**Data source**: `objective4_nonelderly_subgroups.csv`

**Key message**: uninsured adults and those without a usual source of care
have the highest untreated rates.

---

## Figure 5 -- Elderly Untreated Subgroup Characteristics

**Objective**: Objective 5

**Type**: Horizontal grouped bar chart

**Structure**:
- Same layout as Figure 4, but with elderly-specific subgroups:
  - Gender: Male, Female
  - Income: < 200% FPL, >= 200% FPL
  - Drug coverage: Medicare Part D, Other, None
  - Usual source of care: Yes, No
- X-axis: no_treatment percentage
- Two bars per category (one per time window)
- Data labels showing percentages

**Data source**: `objective5_elderly_subgroups.csv`

**Key message**: elderly adults without drug coverage or without a usual
source of care have notably higher untreated rates.

---

## Output Files

| Figure | Filename |
|---|---|
| 1 | `fig1_population_by_age.png` |
| 2 | `fig2_treatment_patterns_overall.png` |
| 3 | `fig3_treatment_patterns_by_age.png` |
| 4 | `fig4_no_treatment_nonelderly.png` |
| 5 | `fig5_no_treatment_elderly.png` |

---

## What NOT to Do

- Do not use vertical bars (the brief uses horizontal orientation).
- Do not hard-code any numeric values from the reference brief into the
  figures.
- Do not omit data labels.
- Do not use inconsistent colors across figures for the same concept.
- Do not change the subgroup categories or their ordering.
