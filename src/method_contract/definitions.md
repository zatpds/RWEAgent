# Definitions Reference

This file contains the canonical, citable definitions for every methodological
concept in the study. All definitions are derived from AHRQ Statistical Brief
#566 and the MEPS data documentation.

---

## Study Population

The study population consists of **civilian, noninstitutionalized adults aged 20
years and older** who satisfy the "diagnosed OR treated" criterion defined
below.

**Inclusion rule**: an individual enters the analytic cohort if they meet the
`diagnosed` definition OR the `treated` definition (or both) for high
cholesterol during the calendar year.

---

## Diagnosed High Cholesterol

An individual is classified as **diagnosed** if:

```
CHOLDX = 1
```

where `CHOLDX` is sourced from the Full-Year Consolidated Data file (category
9) and records: "Have you ever been told by a doctor or other health
professional that you had high cholesterol?"

Values of `CHOLDX`:
- `1` = Yes (diagnosed)
- `2` = No
- Negative values (-1, -7, -8) = reserved codes, treated as missing

---

## Treated High Cholesterol

An individual is classified as **treated** if they meet **any one** of the
following three conditions during the calendar year:

### Condition 1 -- Antihyperlipidemic Drug Purchase

The person purchased or otherwise obtained at least one antihyperlipidemic
medication during the calendar year, identified via the Prescribed Medicines
files (category 6) using the drug identification rules below.

### Condition 2 -- HC-Linked Medical Event

The person had at least one healthcare event (office-based visit, hospital
outpatient visit, emergency room visit, inpatient stay, or home health visit)
where high cholesterol was reported as a reason for the visit or was discovered
during the visit. This is identified by:

1. Finding conditions in the Medical Conditions file where any of `CCSR1X`,
   `CCSR2X`, `CCSR3X` equals `END010`, or `ICD10CDX` begins with `E78`.
2. Linking those conditions through the Condition-Event Link file to events
   using the `CONDIDX` -> `EVNTIDX` path.

### Condition 3 -- Diagnosed + Specialist Check-up

The person satisfies `CHOLDX = 1` (diagnosed) **and** had a check-up during
the calendar year with any of:

- **Primary care provider**: family practice, general practice, or internal
  medicine (without subspecialty)
- **Cardiologist**
- **Endocrinologist** (included only if the person also has diabetes, identified
  by `DIABDX_M18 = 1` or the year-appropriate diabetes variable)

---

## Condition Identification

High cholesterol conditions in the Medical Conditions files are identified
using either of two coding systems:

| System | Variable(s) | Match criterion |
|---|---|---|
| CCSR | `CCSR1X`, `CCSR2X`, `CCSR3X` | Value equals `END010` (disorders of lipid metabolism) |
| ICD-10-CM | `ICD10CDX` | Value begins with `E78` (disorders of lipoprotein metabolism and other lipidemias) |

CCSR is the preferred system. ICD-10-CM is the fallback when CCSR codes are
unavailable or need cross-validation.

---

## Antihyperlipidemic Drug Identification

Antihyperlipidemic agents are identified via **Multum Lexicon therapeutic class
1** in the Prescribed Medicines files:

```
TC1 = 27  (antihyperlipidemic agents)
```

### Drug Subclasses

| Subclass | Inclusion rule |
|---|---|
| Fibric acid derivatives | **Unconditional** -- always included |
| Cholesterol absorption inhibitors | **Unconditional** -- always included |
| Miscellaneous antihyperlipidemic agents | **Unconditional** -- always included |
| Antihyperlipidemic combinations | **Unconditional** -- always included |
| Statins | **Conditional** -- include only if person has linked HC diagnosis (`CCSR END010`, `CHOLDX=1`) or a reason-for-use code associated with high cholesterol |
| Bile sequestrants | **Conditional** -- same rule as statins |
| PCSK9 inhibitors | **Conditional** -- same rule as statins |

**Rationale for conditional inclusion**: statins, bile sequestrants, and PCSK9
inhibitors have clinical uses beyond lipid management (e.g., primary
cardiovascular prevention, bile acid malabsorption). Conditional inclusion
prevents misclassification of preventive or non-lipid use as "treatment for
high cholesterol."

---

## Age Groups

Age is determined from the year-specific age variable in the Full-Year
Consolidated Data file (`AGE18X`, `AGE19X`, `AGE21X`, `AGE22X`), representing
age at the end of the calendar year.

| Group | Label | Age range |
|---|---|---|
| Nonelderly | `20-64` | 20 <= age <= 64 |
| Elderly | `65+` | age >= 65 |

Individuals under age 20 are excluded from the study population.

---

## Treatment Pattern Classification

Every individual in the analytic cohort receives exactly one of four mutually
exclusive, collectively exhaustive labels based on two boolean indicators:

### Indicators

**has_visit** = `True` if the person had at least one qualifying visit during
the calendar year:

- Ambulatory visits (EVENTYPE 1 = office-based, 2 = outpatient, 3 = ER) that
  are linked to a high cholesterol condition through the Condition-Event Link
  file, **OR**
- Check-up visits with qualifying specialists (PCP, cardiologist,
  endocrinologist for diabetic patients).

**Exclusion** (0.1% rule): individuals whose only HC-related healthcare
utilization consists of hospital inpatient stays (EVENTYPE 4) or home health
visits (EVENTYPE 7) -- with no ambulatory visits and no medications -- are
classified as `no_treatment`.

**has_drug** = `True` if the person obtained at least one antihyperlipidemic
drug per the conditional inclusion rules above.

### Classification Function

```
classify_treatment(has_visit, has_drug) -> str:
    if has_visit and has_drug:     return "visits_and_drugs"
    if not has_visit and has_drug: return "drugs_no_visits"
    if has_visit and not has_drug: return "visits_no_drugs"
    else:                          return "no_treatment"
```

### Label Definitions

| Label | Meaning |
|---|---|
| `visits_and_drugs` | Obtained antihyperlipidemic medications AND had ambulatory visits for HC or qualifying check-ups |
| `drugs_no_visits` | Obtained medications but had no HC visits or check-ups |
| `visits_no_drugs` | Had HC visits or check-ups but did not obtain medications |
| `no_treatment` | No HC visits, no check-ups, no antihyperlipidemic medications |

These four labels are **fixed**. They must not be renamed, split, merged, or
reclassified by any phase or extension (though extensions may aggregate them
for higher-level analyses, e.g., "any_treatment" vs "no_treatment").

---

## Subgroup Definitions

Subgroups are used in Objectives 4 and 5 (Figures 4 and 5) to characterize
the untreated (`no_treatment`) population.

### Common Subgroups (both age groups)

| Dimension | Categories | Variable(s) | Logic |
|---|---|---|---|
| Gender | Male, Female | `SEX` | 1 = Male, 2 = Female |
| Income | < 200% FPL, >= 200% FPL | `POVCATxx` | 1-2 = < 200% FPL; 3-5 = >= 200% FPL |
| Usual source of care | Yes, No | `HAVEUS42` | 1 = Yes; 2 = No (after reserved-code filtering) |

### Nonelderly-Only Subgroups (ages 20-64)

| Dimension | Categories | Variable(s) | Logic |
|---|---|---|---|
| Insurance | Private, Public only, Uninsured all year | `INSCOVxx` | 1 = Private (any private coverage); 2 = Public only; 3 = Uninsured |

### Elderly-Only Subgroups (ages 65+)

| Dimension | Categories | Variable(s) | Logic |
|---|---|---|---|
| Drug coverage | Medicare Part D, Other drug coverage, No drug coverage | Derived from plan-level variables | Per MEPS documentation for elderly prescription coverage |

---

## Time Windows

| Window label | Calendar years pooled | Purpose |
|---|---|---|
| `2018-19` | 2018 + 2019 | Pre-pandemic baseline |
| `2021-22` | 2021 + 2022 | Post-pandemic comparison |

Year 2020 is excluded from the study design (pandemic disruption year).

All population estimates for a window are **annualized**: the sum of
person-level weights across the two pooled years is divided by 2 to produce an
average annual figure.

---

## Validation Benchmarks

The following ranges (from Statistical Brief #566) serve as sanity checks, not
hard-coded targets. Actual calculated values should be reported even when they
differ slightly.

| Metric | 2018-19 | 2021-22 |
|---|---|---|
| Total population (millions) | ~76.4 | ~84.2 |
| Overall no_treatment % | ~19.3% | ~21.6% |
| Nonelderly no_treatment % | ~28.5% | ~31.1% |
| Elderly no_treatment % | ~7.5% | ~10.6% |
| Overall medication use % | ~56.7% | ~56.6% |
