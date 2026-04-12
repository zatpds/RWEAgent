# Cohort Construction Reference

Full specification for building the analytic cohort. This corresponds to
Phase 2 of the study workflow. All rules here are derived from AHRQ
Statistical Brief #566 and the method contract.

---

## Study Population

The study population consists of **civilian, noninstitutionalized adults aged
20 years and older** who satisfy the diagnosed OR treated criterion.

An individual enters the cohort if:
```
(age >= 20) AND (diagnosed OR treated)
```

---

## Diagnosed High Cholesterol

An individual is classified as diagnosed if:

```
CHOLDX = 1
```

`CHOLDX` is sourced from the Full-Year Consolidated Data file (category 9).
It records: "Have you ever been told by a doctor or other health professional
that you had high cholesterol?"

| Value | Meaning |
|---|---|
| 1 | Yes (diagnosed) |
| 2 | No |
| -1, -7, -8 | Reserved codes -- treat as missing |

---

## Treated High Cholesterol

An individual is classified as treated if they meet **any one** of three
conditions during the calendar year:

### Condition 1 -- Antihyperlipidemic Drug Purchase

The person purchased or obtained at least one antihyperlipidemic medication,
identified in the Prescribed Medicines files (category 6) using `TC1 = 27`
with the conditional inclusion rules detailed below.

### Condition 2 -- HC-Linked Medical Event

The person had at least one healthcare event where high cholesterol was
reported. Identification:

1. Find conditions in Medical Conditions files where any of `CCSR1X`,
   `CCSR2X`, `CCSR3X` equals `END010`, or `ICD10CDX` begins with `E78`.
2. Link those conditions through the Condition-Event Link file (IF1) to
   events using the `CONDIDX` -> `EVNTIDX` path.

Any event type qualifies for the "treated" determination (this is broader
than the "has_visit" indicator used in Phase 3, which restricts to ambulatory
events).

### Condition 3 -- Diagnosed + Specialist Check-up

The person satisfies `CHOLDX = 1` AND had a check-up during the year with:

- **Primary care provider**: family practice, general practice, or internal
  medicine (without subspecialty)
- **Cardiologist**
- **Endocrinologist**: included only if the person also has diabetes
  (`DIABDX_M18 = 1` or the year-appropriate diabetes variable)

---

## Condition Identification

High cholesterol conditions in the Medical Conditions files are identified
using two coding systems:

| System | Variable(s) | Match criterion |
|---|---|---|
| CCSR | `CCSR1X`, `CCSR2X`, `CCSR3X` | Value equals `END010` |
| ICD-10-CM | `ICD10CDX` | Value begins with `E78` |

CCSR is preferred. ICD-10-CM is the fallback for cross-validation.

Both systems should be checked. A condition qualifies if either system
matches.

---

## Antihyperlipidemic Drug Identification

Drugs are identified via Multum Lexicon therapeutic class 1:

```
TC1 = 27  (antihyperlipidemic agents)
```

### Subclass Conditional Inclusion

| Subclass | Inclusion rule |
|---|---|
| Fibric acid derivatives | Unconditional |
| Cholesterol absorption inhibitors | Unconditional |
| Miscellaneous antihyperlipidemic agents | Unconditional |
| Antihyperlipidemic combinations | Unconditional |
| Statins | Conditional -- require linked HC diagnosis |
| Bile sequestrants | Conditional -- require linked HC diagnosis |
| PCSK9 inhibitors | Conditional -- require linked HC diagnosis |

**Conditional inclusion logic**: A drug purchase for a conditional subclass
counts as treatment only if the person:
- Has a high cholesterol condition (`CCSR END010` or `ICD10CDX` starting
  with `E78`) in the Medical Conditions file, OR
- Has `CHOLDX = 1` in the Full-Year Consolidated file, OR
- Has a reason-for-use code associated with high cholesterol

**Rationale**: Statins, bile sequestrants, and PCSK9 inhibitors have clinical
uses beyond lipid management (e.g., cardiovascular prevention, bile acid
malabsorption). Conditional inclusion prevents misclassification.

---

## Age Determination

Age is determined from the Full-Year Consolidated file using the year-specific
variable:

| Year | Variable |
|---|---|
| 2018 | `AGE18X` |
| 2019 | `AGE19X` |
| 2021 | `AGE21X` |
| 2022 | `AGE22X` |

These represent age at the end of the calendar year. The `X` suffix indicates
the value has been edited/imputed and should be preferred over raw values.

### Age Groups

| Group | Label | Range |
|---|---|---|
| Nonelderly | `20-64` | 20 <= age <= 64 |
| Elderly | `65+` | age >= 65 |

Individuals under 20 are excluded from the study entirely.

---

## Pooled Time Windows

| Window | Calendar years | Use |
|---|---|---|
| 2018-19 | 2018 + 2019 | Pre-pandemic baseline |
| 2021-22 | 2021 + 2022 | Post-pandemic comparison |

Year 2020 is excluded (pandemic disruption).

Pool by appending person records from both years in a window. The same
individual may appear in both years of a window; this is by design (MEPS
uses a rotating panel).

---

## Weighting

Person-level weights come from Full-Year Consolidated files only:

| Year | Weight variable |
|---|---|
| 2018 | `PERWT18F` |
| 2019 | `PERWT19F` |
| 2021 | `PERWT21F` |
| 2022 | `PERWT22F` |

**Annualization**: `Average Annual Estimate = sum(PERWTxxF) / 2` for each
pooled window.

---

## Phase 2 Outputs

Phase 2 produces:
- A cohort dataset with one row per person-year, including:
  - `DUPERSID`, year, `age_group`, `diagnosed`, `treated`, weight
- Annualized weighted population sizes by window and age group
- Figure 1 data (population by age group and time window)

Phase 2 **must not** assign treatment pattern labels. That is Phase 3's job.
