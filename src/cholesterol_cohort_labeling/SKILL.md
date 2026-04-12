---
name: cholesterol-cohort-and-labeling
description: >-
  Defines cohort construction (diagnosed/treated high cholesterol) and the
  four-class treatment pattern assignment. Use when building the study cohort,
  filtering the population, assigning treatment labels, or reviewing
  inclusion/exclusion logic.
---

# Cholesterol Cohort & Labeling Skill

This skill governs **Phase 2** (Cohort Construction) and **Phase 3**
(Treatment Pattern Labeling). It operates under the method contract
(`src/method_contract/SKILL.md`) and assumes data has been loaded per the
schema-linkage skill (`src/meps_schema_linkage/SKILL.md`).

## 1. Cohort Construction (Phase 2)

### Inclusion Criterion

An individual enters the analytic cohort if they are a **civilian,
noninstitutionalized adult aged >= 20** who meets either:

- **Diagnosed**: `CHOLDX = 1` in the Full-Year Consolidated file, OR
- **Treated**: meets any one of three treatment conditions (see below)

### Three Treatment Conditions

| # | Condition | How to identify |
|---|---|---|
| 1 | Antihyperlipidemic drug purchase | `TC1 = 27` in Prescribed Medicines, with conditional inclusion rules |
| 2 | HC-linked medical event | Condition with CCSR `END010` or ICD-10 `E78*` linked through Condition-Event Link to any event |
| 3 | Diagnosed + specialist check-up | `CHOLDX = 1` AND check-up with PCP, cardiologist, or endocrinologist (if diabetic) |

### Condition Identification

High cholesterol conditions are identified in Medical Conditions files:
- **CCSR**: any of `CCSR1X`, `CCSR2X`, `CCSR3X` equals `END010`
- **ICD-10-CM**: `ICD10CDX` begins with `E78`

### Drug Identification

Antihyperlipidemic agents: `TC1 = 27` in Prescribed Medicines.

**Conditional inclusion** applies to three subclasses:
- Statins, bile sequestrants, PCSK9 inhibitors: include **only if** the person
  has a linked HC diagnosis (`CCSR END010`, `CHOLDX = 1`) or an HC-related
  reason-for-use code.
- All other subclasses (fibrates, absorption inhibitors, combinations,
  miscellaneous): unconditionally included.

### Age Groups

| Group | Age range | Source variable |
|---|---|---|
| Nonelderly | 20 <= age <= 64 | `AGExxX` from Full-Year Consolidated |
| Elderly | age >= 65 | `AGExxX` from Full-Year Consolidated |

Individuals under age 20 are excluded.

Full cohort construction detail: [cohort_construction.md](cohort_construction.md)

## 2. Treatment Pattern Labeling (Phase 3)

### Two Boolean Indicators

**has_visit**: person had at least one qualifying visit during the year:
- Ambulatory visit (EVENTYPE 1, 2, or 3) linked to an HC condition through
  the Condition-Event Link file, OR
- Check-up with a qualifying specialist (PCP, cardiologist, endocrinologist
  if diabetic)

**has_drug**: person obtained at least one antihyperlipidemic drug per the
conditional inclusion rules above.

### Four Treatment Patterns

| Label | Condition |
|---|---|
| `visits_and_drugs` | has_visit AND has_drug |
| `drugs_no_visits` | NOT has_visit AND has_drug |
| `visits_no_drugs` | has_visit AND NOT has_drug |
| `no_treatment` | NOT has_visit AND NOT has_drug |

These four labels are **fixed**. They must not be renamed, split, merged, or
reclassified.

### 0.1% Exclusion Rule

Individuals whose only HC-related utilization consists of hospital inpatient
stays (EVENTYPE 4) or home health visits (EVENTYPE 7) -- with no ambulatory
visits and no medications -- are classified as `no_treatment`.

Full labeling detail: [treatment_labeling.md](treatment_labeling.md)

## 3. Phase Boundaries

| Phase | MAY | MUST NOT |
|---|---|---|
| Phase 2 (Cohort) | Filter to adults >= 20, apply diagnosed/treated logic, identify conditions and drugs, assign age groups, compute weighted cohort sizes | Assign treatment pattern labels, run statistical tests |
| Phase 3 (Labeling) | Construct has_visit and has_drug indicators, assign four-class labels, compute weighted statistics, validate against benchmarks | Modify cohort inclusion criteria, change drug rules, add/remove individuals |

## 4. Time Windows

| Window | Years pooled |
|---|---|
| 2018-19 | 2018 + 2019 |
| 2021-22 | 2021 + 2022 |

All weighted estimates are annualized: `sum(PERWTxxF) / 2` per window.

## Enforcement Checklist

```
Cohort & Labeling Audit
- [ ] Adults >= 20 only (younger excluded)
- [ ] Diagnosed = CHOLDX = 1
- [ ] Treated = three-criterion OR logic applied
- [ ] Condition ID uses CCSR END010 or ICD-10 E78*
- [ ] Drug ID uses TC1 = 27 with conditional inclusion
- [ ] Conditional inclusion applied to statins, bile sequestrants, PCSK9
- [ ] Age groups: 20-64 (nonelderly), 65+ (elderly)
- [ ] Treatment patterns: exactly four mutually exclusive classes
- [ ] has_visit uses EVENTYPE 1, 2, 3 only (not 4, 7, 8)
- [ ] 0.1% exclusion rule applied
- [ ] Phase 2 did not assign labels; Phase 3 did not redefine cohort
- [ ] Weighted estimates annualized (divided by 2)
```
