# Study Objectives Reference

Full specification of the five study objectives that replicate AHRQ
Statistical Brief #566. Each objective maps to one figure and one output CSV.

---

## Objective 1 -- Total Population Size

**Question**: How many adults aged 20+ were diagnosed with or treated for
high cholesterol, overall and by age group, in each time window?

**Input**: Cohort dataset from Phase 2 with person-level weights.

**Computation**:
1. For each time window (2018-19, 2021-22) and age group (all, 20-64, 65+):
2. Sum `PERWTxxF` across all cohort members in that window and group.
3. Annualize: divide by 2.
4. Report in millions.

**Output CSV structure** (`objective1_population_size.csv`):

| Column | Description |
|---|---|
| `time_window` | "2018-19" or "2021-22" |
| `age_group` | "all", "20-64", or "65+" |
| `weighted_population` | Annualized weighted count |
| `weighted_population_millions` | Same, divided by 1,000,000 |

**Benchmark ranges**:

| Group | 2018-19 | 2021-22 |
|---|---|---|
| All | ~76.4M | ~84.2M |

---

## Objective 2 -- Overall Treatment Pattern Distribution

**Question**: What is the distribution of the four treatment patterns among
all adults with diagnosed/treated high cholesterol, in each time window?

**Input**: Labeled cohort from Phase 3 with weights.

**Computation**:
1. For each time window and each treatment pattern:
2. Sum `PERWTxxF` for cohort members with that pattern.
3. Annualize each sum.
4. Compute percentage: `(pattern_sum / total_sum) * 100`.

**Output CSV structure** (`objective2_treatment_patterns.csv`):

| Column | Description |
|---|---|
| `time_window` | "2018-19" or "2021-22" |
| `treatment_pattern` | One of the four labels |
| `weighted_count` | Annualized weighted count |
| `percentage` | Percentage of total cohort |

**Benchmark ranges**:

| Pattern | 2018-19 | 2021-22 |
|---|---|---|
| no_treatment | ~19.3% | ~21.6% |

---

## Objective 3 -- Age-Stratified Treatment Pattern Distribution

**Question**: How does the treatment pattern distribution differ between
nonelderly (20-64) and elderly (65+) adults?

**Input**: Labeled cohort from Phase 3 with weights.

**Computation**:
Same as Objective 2, but stratified by age group. Percentages are computed
within each age group (denominator = total within age group, not overall
total).

**Output CSV structure** (`objective3_age_stratified.csv`):

| Column | Description |
|---|---|
| `time_window` | "2018-19" or "2021-22" |
| `age_group` | "20-64" or "65+" |
| `treatment_pattern` | One of the four labels |
| `weighted_count` | Annualized weighted count |
| `percentage` | Percentage within age group |

**Benchmark ranges**:

| Group | no_treatment 2018-19 | no_treatment 2021-22 |
|---|---|---|
| 20-64 | ~28.5% | ~31.1% |
| 65+ | ~7.5% | ~10.6% |

---

## Objective 4 -- Nonelderly Untreated Subgroup Characteristics

**Question**: Among nonelderly adults (20-64) classified as `no_treatment`,
how does the untreated rate vary by gender, income, insurance, and usual
source of care?

**Input**: Labeled cohort filtered to age_group = "20-64".

**Computation**:
For each subgroup dimension and category:
1. Compute the `no_treatment` percentage within the category.
   - Numerator: weighted count of `no_treatment` in the category.
   - Denominator: weighted count of all cohort members in the category (within
     the 20-64 age group).
2. Annualize both numerator and denominator before dividing.
3. Report percentage.

**Subgroup dimensions**:

| Dimension | Categories | Variable | Logic |
|---|---|---|---|
| Gender | Male, Female | `SEX` | 1 = Male, 2 = Female |
| Income | < 200% FPL, >= 200% FPL | `POVCATxx` | 1-2 = low; 3-5 = high |
| Insurance | Private, Public only, Uninsured | `INSCOVxx` | 1, 2, 3 |
| Usual source of care | Yes, No | `HAVEUS42` | 1 = Yes, 2 = No |

**Output CSV structure** (`objective4_nonelderly_subgroups.csv`):

| Column | Description |
|---|---|
| `time_window` | "2018-19" or "2021-22" |
| `dimension` | "gender", "income", "insurance", or "usc" |
| `category` | Category label within dimension |
| `no_treatment_pct` | Percentage classified as no_treatment |
| `total_weighted` | Annualized weighted denominator |
| `no_treatment_weighted` | Annualized weighted numerator |

---

## Objective 5 -- Elderly Untreated Subgroup Characteristics

**Question**: Among elderly adults (65+) classified as `no_treatment`, how
does the untreated rate vary by gender, income, drug coverage, and usual
source of care?

**Input**: Labeled cohort filtered to age_group = "65+".

**Computation**: Same logic as Objective 4, with elderly-specific subgroups.

**Subgroup dimensions**:

| Dimension | Categories | Variable | Logic |
|---|---|---|---|
| Gender | Male, Female | `SEX` | 1 = Male, 2 = Female |
| Income | < 200% FPL, >= 200% FPL | `POVCATxx` | 1-2 = low; 3-5 = high |
| Drug coverage | Medicare Part D, Other, None | Derived | Per MEPS elderly Rx coverage docs |
| Usual source of care | Yes, No | `HAVEUS42` | 1 = Yes, 2 = No |

**Output CSV structure** (`objective5_elderly_subgroups.csv`):
Same structure as Objective 4, with `insurance` replaced by `drug_coverage`.

---

## Cross-Cutting Rules

- All weighted estimates must be annualized (divide by 2).
- Percentages must use annualized numerators and denominators.
- Reserved codes must be filtered before computation.
- Missing subgroup values (after reserved-code filtering) exclude the
  individual from that subgroup's calculation but not from the overall cohort.
