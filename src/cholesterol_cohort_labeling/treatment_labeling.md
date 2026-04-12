# Treatment Pattern Labeling Reference

Full specification for assigning treatment pattern labels to the analytic
cohort. This corresponds to Phase 3 of the study workflow. All rules here
are derived from AHRQ Statistical Brief #566 and the method contract.

---

## Prerequisites

Phase 3 consumes the cohort dataset produced by Phase 2. It must not add or
remove individuals from the cohort, change age groups, or modify inclusion
criteria.

---

## Two Boolean Indicators

Every cohort member is evaluated on two indicators:

### has_visit

`True` if the person had at least one **qualifying visit** during the
calendar year. A qualifying visit is either:

**Type 1 -- HC-linked ambulatory visit**:
- The person has a high cholesterol condition (`CCSR END010` or `ICD10CDX`
  starting with `E78`) in Medical Conditions.
- That condition links through the Condition-Event Link file (IF1) to an
  event with `EVENTYPE` in {1, 2, 3}:
  - 1 = Office-Based Visit (MVIS)
  - 2 = Outpatient Visit (OPAT)
  - 3 = Emergency Room Visit (EROM)

**Type 2 -- Specialist check-up**:
- A check-up visit with:
  - Primary care provider (family practice, general practice, internal
    medicine without subspecialty)
  - Cardiologist
  - Endocrinologist (only if the person has diabetes, identified by
    `DIABDX_M18 = 1` or year-appropriate equivalent)

**Excluded from has_visit**:
- Hospital inpatient stays (EVENTYPE 4)
- Home health visits (EVENTYPE 7)
- Prescribed medicine events (EVENTYPE 8) -- these contribute to has_drug,
  not has_visit

### has_drug

`True` if the person obtained at least one antihyperlipidemic drug during the
calendar year, using `TC1 = 27` with the conditional inclusion rules:

- **Unconditional subclasses** (always counted): fibrates, absorption
  inhibitors, miscellaneous, combinations
- **Conditional subclasses** (require linked HC diagnosis): statins, bile
  sequestrants, PCSK9 inhibitors

See `cohort_construction.md` for the full conditional inclusion logic.

---

## Classification Function

```
classify_treatment(has_visit, has_drug) -> str:
    if has_visit and has_drug:      return "visits_and_drugs"
    if not has_visit and has_drug:  return "drugs_no_visits"
    if has_visit and not has_drug:  return "visits_no_drugs"
    else:                           return "no_treatment"
```

The four labels are **mutually exclusive** and **collectively exhaustive**.
Every cohort member receives exactly one label.

---

## Label Definitions

| Label | Meaning |
|---|---|
| `visits_and_drugs` | Obtained antihyperlipidemic medications AND had ambulatory visits for HC or qualifying check-ups |
| `drugs_no_visits` | Obtained medications but had no HC-linked ambulatory visits or check-ups |
| `visits_no_drugs` | Had HC-linked ambulatory visits or check-ups but did not obtain medications |
| `no_treatment` | No HC-linked ambulatory visits, no check-ups, no antihyperlipidemic medications |

---

## 0.1% Exclusion Rule

Individuals whose **only** HC-related healthcare utilization consists of:
- Hospital inpatient stays (EVENTYPE 4), OR
- Home health visits (EVENTYPE 7)

...with no ambulatory visits (EVENTYPE 1, 2, 3) and no medications, are
classified as `no_treatment`.

This affects approximately 0.1% of the cohort. These individuals have HC
conditions in the system but their utilization pattern does not fit the
ambulatory treatment framework.

---

## Subgroup Definitions

Subgroups are used in Objectives 4 and 5 to characterize the untreated
(`no_treatment`) population.

### Common Subgroups (both age groups)

| Dimension | Categories | Variable | Logic |
|---|---|---|---|
| Gender | Male, Female | `SEX` | 1 = Male, 2 = Female |
| Income | < 200% FPL, >= 200% FPL | `POVCATxx` | 1-2 = < 200% FPL; 3-5 = >= 200% FPL |
| Usual source of care | Yes, No | `HAVEUS42` | 1 = Yes; 2 = No (after reserved-code filtering) |

### Nonelderly-Only Subgroups (ages 20-64)

| Dimension | Categories | Variable | Logic |
|---|---|---|---|
| Insurance | Private, Public only, Uninsured all year | `INSCOVxx` | 1 = Private; 2 = Public only; 3 = Uninsured |

### Elderly-Only Subgroups (ages 65+)

| Dimension | Categories | Variable | Logic |
|---|---|---|---|
| Drug coverage | Medicare Part D, Other drug coverage, No drug coverage | Derived from plan-level variables | Per MEPS documentation for elderly Rx coverage |

---

## Validation Benchmarks

These ranges from Statistical Brief #566 serve as sanity checks. Report
actual calculated values even when they differ.

| Metric | 2018-19 | 2021-22 |
|---|---|---|
| Total HC population (millions) | ~76.4 | ~84.2 |
| Overall no_treatment % | ~19.3% | ~21.6% |
| Nonelderly no_treatment % | ~28.5% | ~31.1% |
| Elderly no_treatment % | ~7.5% | ~10.6% |
| Overall medication use % | ~56.7% | ~56.6% |

---

## Phase 3 Outputs

Phase 3 produces:
- A labeled cohort dataset: one row per person-year, including all Phase 2
  columns plus `has_visit`, `has_drug`, `treatment_pattern`
- A treatment pattern summary CSV: weighted counts and percentages by window,
  age group, and treatment pattern

Phase 3 **must not** modify the cohort definition, change drug inclusion
rules, or redefine what constitutes a visit.
