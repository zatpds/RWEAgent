# Pass / Warn / Fail Decision Framework

This document defines the overall decision logic for determining whether a
replication is valid, partially valid, or invalid.

---

## Decision Levels

### PASS

The replication is considered valid if **all** of the following hold:

1. **Structural match**: all five objectives computed, four treatment patterns
   present, correct subgroup dimensions, correct figure types.
2. **Pearson r >= 0.90** for both time windows.
3. **Disparity ratios preserved**: uninsured/private and no-USC/has-USC ratios
   same direction and within 20% relative difference.
4. **Trend direction preserved**: all four major trend checks match.
5. **Macro-level check**: population sizes within ~20% of benchmarks.

### WARN

The replication has acceptable fidelity with noted deviations:

1. Structural match is complete.
2. Pearson r in [0.80, 0.90) for one or both windows, OR
3. One disparity ratio exceeds 20% relative difference (but direction is
   preserved), OR
4. One trend direction does not match, OR
5. LOSO identifies 1-2 fragile subgroups, OR
6. MAPE exceeds 15% but is below 25%.

Warn-level results should be reported with specific notes on which metrics
deviated and likely explanations.

### FAIL

The replication is invalid if **any** of the following hold:

1. **Definition drift**: treatment patterns missing or redefined, subgroups
   altered, population definition changed.
2. **Pearson r < 0.80** for either time window.
3. **Disparity direction reversed**: either key ratio flips from >1 to <1.
4. **Two or more trends reversed**.
5. **Major structural gap**: missing objectives, missing figures, wrong
   chart types.
6. **Population size off by > 30%**: indicates fundamental data loading error.

---

## Known Divergence Catalog

These differences between the replication and the original brief are
**expected and acceptable**. They should be documented but do not count
toward warn/fail determinations.

### Visit Mapping

The brief's definition of "HC-related visit" may include specialist check-up
logic that is difficult to replicate exactly from MEPS public files. The
check-up identification relies on provider type variables that may not be
fully available or may require approximation.

**Expected impact**: slight differences in `visits_and_drugs` vs.
`drugs_no_visits` split. The total medication use rate should be less
affected.

### Drug Class Scope

The method contract uses `TC1 = 27` (full antihyperlipidemic class). The
original brief and code_v1 implementation may have used narrower definitions
(e.g., `TC1 = 358` for statins only).

**Expected impact**: broader drug class captures more drug users, potentially
reducing `no_treatment` percentages and increasing `drugs_no_visits`.

### Weight Implementation

Minor differences in how reserved codes are handled before applying weights,
or in how individuals with zero weights are treated, can produce small
population estimate differences.

**Expected impact**: population totals may differ by 1-3% from benchmarks.

### Specialist Check-up Approximation

The check-up identification logic (Condition 3 of the "treated" definition)
requires provider specialty information that may be approximated rather than
directly available. Different approximation strategies will produce slightly
different cohort sizes.

**Expected impact**: affects the boundary between diagnosed-only and treated
individuals. Downstream effect on treatment pattern percentages is small.

---

## Reporting Template

The validation summary should follow this structure:

```
## Consistency Validation Summary

### Macro-Level Check
- Total population 2018-19: [value] (benchmark: ~76.4M) -- [pass/warn/fail]
- Total population 2021-22: [value] (benchmark: ~84.2M) -- [pass/warn/fail]

### Quantitative Metrics
- Pearson r (2018-19): [value] -- [pass/warn/fail]
- Pearson r (2021-22): [value] -- [pass/warn/fail]
- Spearman rho (2018-19): [value]
- Spearman rho (2021-22): [value]
- MAPE: [value] -- [pass/warn/fail]
- Max absolute deviation: [value] pp -- [pass/warn/fail]

### Disparity Preservation
- Uninsured/Private ratio: replicated [value] vs. reference [value] -- [pass/warn/fail]
- No-USC/Has-USC ratio: replicated [value] vs. reference [value] -- [pass/warn/fail]

### Trend Direction
- Overall no_treatment: [increased/decreased] -- [match/mismatch]
- Nonelderly no_treatment: [increased/decreased] -- [match/mismatch]
- Elderly no_treatment: [increased/decreased] -- [match/mismatch]
- Total population: [increased/decreased] -- [match/mismatch]

### LOSO Robustness
- Confidence tier: [High/Moderate/Low]
- Fragile subgroups: [list or "none"]

### Known Divergences
- [list documented divergences]

### Overall Determination: [PASS / WARN / FAIL]
```

---

## Escalation

- **PASS**: proceed to findings (Phase 6) or extensions.
- **WARN**: proceed but document all warn-level deviations in the findings.
  Consider whether the deviations affect policy conclusions.
- **FAIL**: do not proceed. Investigate the root cause. Common causes:
  - Wrong file loaded or wrong year
  - Reserved codes not filtered
  - Weights sourced from wrong file
  - Treatment pattern logic error
  - Cohort inclusion criteria incorrect
