# Consistency Metrics Reference

Detailed definitions for each quantitative metric used in replication
validation. Each metric has a formula, inputs, interpretation, and
threshold rationale.

---

## Pearson Correlation Coefficient (r)

**Purpose**: Measures linear association between the replication's subgroup
percentages and the brief's published values.

**Formula**:
```
r = cov(X, Y) / (std(X) * std(Y))
```

where X = vector of replicated subgroup percentages, Y = vector of reference
brief percentages.

**Inputs**: Paired vectors of subgroup untreated percentages (one pair per
time window). Include all subgroup categories from Objectives 4 and 5.

**Interpretation**:
- r = 1.0: perfect linear agreement
- r >= 0.90: strong agreement (pass)
- r in [0.80, 0.90): moderate agreement (warn)
- r < 0.80: weak agreement (fail)

**Threshold rationale**: The brief and replication use the same survey data
but potentially different operational definitions. A Pearson r >= 0.90
indicates that rank ordering and relative magnitudes are preserved despite
methodological differences.

---

## Spearman Rank Correlation (rho)

**Purpose**: Measures rank-order agreement, robust to nonlinear
transformations. Captures whether the "worst" and "best" subgroups are
identified consistently.

**Formula**:
```
rho = 1 - (6 * sum(d_i^2)) / (n * (n^2 - 1))
```

where d_i = rank difference for the i-th subgroup pair, n = number of
subgroups.

**Inputs**: Same paired vectors as Pearson r.

**Interpretation**:
- rho >= 0.85: strong rank agreement (pass)
- rho in [0.75, 0.85): moderate (warn)
- rho < 0.75: weak rank agreement (fail)

**Threshold rationale**: Policy conclusions depend on which subgroups are
most and least affected. Spearman captures this ordering even if absolute
values differ.

---

## Mean Absolute Percentage Error (MAPE)

**Purpose**: Average magnitude of percentage-point deviations across all
subgroup comparisons.

**Formula**:
```
MAPE = (1/n) * sum(|replicated_i - reference_i| / reference_i) * 100
```

**Inputs**: Same paired subgroup percentage vectors.

**Interpretation**:
- MAPE <= 15%: acceptable deviation (pass)
- MAPE in (15%, 25%]: notable deviation (warn)
- MAPE > 25%: excessive deviation (fail)

**Note**: MAPE can be distorted by subgroups with very small reference values.
When a reference value is near zero, use absolute difference instead.

---

## Maximum Absolute Deviation

**Purpose**: Identifies the single worst-case point of disagreement.

**Formula**:
```
max_dev = max(|replicated_i - reference_i|)
```

measured in percentage points.

**Inputs**: Same paired vectors.

**Interpretation**:
- max_dev <= 10 pp: acceptable (pass)
- max_dev in (10, 15] pp: concerning (warn)
- max_dev > 15 pp: investigate (fail)

**Threshold rationale**: A single subgroup deviating by more than 10
percentage points likely indicates a systematic definition difference for
that subgroup, not random variation.

---

## Disparity Ratio Preservation

**Purpose**: Ensures that the key access-barrier disparities identified by
the brief are maintained in the replication.

### Ratios to Check

**Uninsured / Private ratio** (nonelderly):
```
ratio = no_treatment_pct(uninsured) / no_treatment_pct(private)
```

**No-USC / Has-USC ratio** (both age groups):
```
ratio = no_treatment_pct(no_usc) / no_treatment_pct(has_usc)
```

### Assessment

For each ratio, compute both the reference value (from the brief) and the
replicated value.

- **Pass**: Same direction (ratio > 1 in both) AND relative difference
  <= 20%. That is: `|replicated_ratio - reference_ratio| / reference_ratio <= 0.20`.
- **Warn**: Same direction but relative difference in (20%, 40%].
- **Fail**: Direction reversed (ratio flipped from >1 to <1 or vice versa),
  or relative difference > 40%.

**Rationale**: These ratios are the policy headline. If the replication shows
that uninsured adults have a lower untreated rate than privately insured
adults, the entire policy narrative is wrong.

---

## Temporal Trend Direction

**Purpose**: Verifies that the direction of change from 2018-19 to 2021-22
matches the brief for major metrics.

### Metrics to Check

- Overall no_treatment percentage (expected: increase)
- Nonelderly no_treatment percentage (expected: increase)
- Elderly no_treatment percentage (expected: increase)
- Total population size (expected: increase)

### Assessment

- **Pass**: All four trends match direction.
- **Warn**: Three of four match.
- **Fail**: Two or fewer match.

---

## Macro-Level Comparison

**Purpose**: Quick sanity check of population-level estimates before diving
into subgroup comparisons.

### Checks

1. Total population within ~20% of benchmark (~76.4M for 2018-19, ~84.2M
   for 2021-22).
2. Overall no_treatment rate within ~5 percentage points of benchmark.
3. Overall medication use rate within ~5 percentage points of benchmark.

These are coarse checks. Failure here usually indicates a fundamental data
loading or filtering error, not a subtle methodological difference.
