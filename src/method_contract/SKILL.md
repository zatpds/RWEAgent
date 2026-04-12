---
name: method-contract
description: >-
  Non-negotiable methodology specification for the MEPS high cholesterol
  treatment patterns study (AHRQ Statistical Brief #566 replication). Governs
  DUPERSID/CONDIDX/EVNTIDX linkage, PERWTxxF weighting, annualization,
  diagnosed vs treated definitions, the four treatment_pattern classes, phase
  permissions, and extension rules. Use when writing or reviewing any analysis
  code, defining cohorts, classifying treatment patterns, computing weighted
  estimates, or extending the study with new analyses.
---

# Method Contract

This document is the **single source of truth** for the project's methodology.
Every phase, script, and extension must conform to the rules below. If a rule
here conflicts with ad-hoc code or commentary elsewhere in the repository, this
contract wins.

## 1. Global Constraints (summary)

Full detail: [constraints.md](constraints.md)

- **Linkage path**: Medical Conditions --(`CONDIDX`)--> Condition-Event Link
  --(`EVNTIDX`)--> Events. Never link Conditions directly to Events.
- **Person key**: `DUPERSID` is the sole person-level join key across all
  files.
- **Weights**: person-level `PERWTxxF` from Full-Year Consolidated files
  (category 9) only. Event-level files do not carry usable weights.
- **Annualization**: `Average Annual Estimate = sum(PERWTxxF) / 2` for each
  pooled two-year window (2018-19, 2021-22).
- **Variance estimation**: `VARSTR` (stratum) and `VARPSU` (PSU) from
  Full-Year Consolidated files.
- **Reserved codes**: values -1, -7, -8, -10, -15 must be converted to NaN
  before any computation.
- **Year-to-file mapping**: H206/H207/H209 = 2018; H213/H214/H216 = 2019;
  H229/H231/H233 = 2021; H239/H241/H243 = 2022.

## 2. Core Definitions (summary)

Full detail: [definitions.md](definitions.md)

- **Study population**: civilian noninstitutionalized adults >= 20 years with
  diagnosed OR treated high cholesterol.
- **Diagnosed**: `CHOLDX = 1` (ever told by doctor/health professional).
- **Treated**: meets ANY of three criteria (drug purchase, HC-linked medical
  event, diagnosed + specialist check-up). See definitions.md for exact logic.
- **Condition identification**: CCSR `END010` or ICD-10-CM `E78*`.
- **Drug identification**: Multum Lexicon therapeutic class `TC1 = 27`.
  Conditional inclusion applies to statins, bile sequestrants, and PCSK9
  inhibitors (require linked HC diagnosis); other subclasses are unconditional.
- **Age groups**: nonelderly 20-64, elderly 65+.
- **Treatment patterns** (mutually exclusive, exhaustive):

  | Label | Condition |
  |---|---|
  | `visits_and_drugs` | has_visit AND has_drug |
  | `drugs_no_visits` | NOT has_visit AND has_drug |
  | `visits_no_drugs` | has_visit AND NOT has_drug |
  | `no_treatment` | NOT has_visit AND NOT has_drug |

- **Visit indicator**: ambulatory visits (EVENTYPE 1, 2, 3) linked to HC via
  the Condition-Event Link, OR specialist check-ups (PCP / cardiologist /
  endocrinologist if diabetic). Hospital-stay-only and home-health-only cases
  (0.1% rule) are excluded.
- **Drug indicator**: any antihyperlipidemic drug per the conditional inclusion
  rules above.
- **Time windows**: 2018-2019 pooled, 2021-2022 pooled.

## 3. Phase Permissions

Full detail: [phases.md](phases.md)

| Phase | MAY | MUST NOT |
|---|---|---|
| 1 -- Data Linkage | Load data, validate schemas, build data dictionary | Filter cohort, define treatment patterns |
| 2 -- Cohort Construction | Define diagnosed/treated, build cohort, assign age groups | Label treatment patterns, run statistical tests |
| 3 -- Treatment Labeling | Classify visit/drug indicators, assign four-class labels | Modify cohort definition or drug inclusion rules |
| 4 -- Study Objectives | Run weighted analyses, produce summary tables | Modify treatment labels or redefine subgroups |
| 5 -- Visualization | Produce publication-quality figures | Modify underlying data or statistics |
| 6 -- Findings | Synthesize narrative, highlights, limitations | Introduce new analyses or redefine methodology |

**Cross-cutting invariants** (apply to every phase):
- Annualize all weighted population estimates (divide by 2).
- Filter reserved codes before any calculation.
- Respect the three-hop linkage path (Conditions -> Link -> Events).
- Use `PERWTxxF` from Full-Year Consolidated files only.

## 4. Extension Rules

Extensions are analyses added after the core six phases (e.g., age-gradient
studies, access-interaction models, decomposition analyses).

1. **Preserve definitions** -- extensions MUST NOT alter any definition in
   section 2 above. If a genuinely different definition is needed, it must be
   given a new name and documented as a sensitivity analysis, not a replacement.
2. **Reuse the cohort** -- extensions MUST use the same cohort constructed in
   Phase 2. Subsetting is allowed; redefining inclusion criteria is not.
3. **Preserve treatment labels** -- the four `treatment_pattern` classes are
   fixed. Extensions may aggregate them (e.g., "any treatment" vs
   "no_treatment") but must not split, rename, or reclassify them.
4. **Weight consistently** -- extensions must use the same `PERWTxxF` weights
   and annualization logic.
5. **Document departures** -- if an extension intentionally relaxes a
   constraint (e.g., using a different age threshold for a sensitivity check),
   it must document the relaxation and its justification in the extension's own
   README, and the output must be clearly labeled as a sensitivity analysis.

## 5. Enforcement Checklist

Copy this checklist into your working notes before producing output. Every box
must be checked before the output is considered valid.

```
Method Contract Audit
- [ ] DUPERSID used as sole person-level join key
- [ ] Condition-Event linkage goes through Link File (not direct)
- [ ] Weights sourced from Full-Year Consolidated files (PERWTxxF)
- [ ] Weighted estimates annualized (divided by 2)
- [ ] Reserved codes (-1, -7, -8, -10, -15) filtered to NaN
- [ ] Diagnosed defined as CHOLDX = 1
- [ ] Treated defined per three-criterion OR logic
- [ ] Drug inclusion uses TC1 = 27 with conditional inclusion rules
- [ ] Condition ID uses CCSR END010 or ICD-10 E78*
- [ ] Treatment patterns are the four mutually-exclusive classes
- [ ] Visit indicator excludes hospital-only / home-health-only
- [ ] Age groups are 20-64 (nonelderly) and 65+ (elderly)
- [ ] Phase boundaries respected (no out-of-scope operations)
- [ ] Extension rules followed (definitions preserved, cohort reused)
```
