# src/

Methodology specification and skill modules for the MEPS high cholesterol
treatment patterns study. These are consumed by both Cursor (via
`.cursor/skills/` wrappers) and the Qwen-Coder-Plus agent (via the skills
index and runner).

## Layout

```
src/
  method_contract/       # constitution -- non-negotiable methodology rules
  skills/                # operational skills that build on the contract
    meps_schema_linkage/
    cholesterol_cohort_labeling/
    ahrq_brief_replication/
    rwe_consistency/
    rwe_extension/
  skills_index.md        # runtime-agnostic discovery manifest
  README.md              # this file
```

## Skills Index

`skills_index.md` is the runtime-agnostic discovery manifest. Any agent reads
this file to find which skills exist and when to activate them.

## Method Contract (`method_contract/`)

Non-negotiable methodology rules: DUPERSID/CONDIDX/EVNTIDX linkage, PERWTxxF
weighting, annualization, diagnosed/treated definitions, four treatment pattern
classes, phase permissions, and extension governance. This is the root of the
skill system -- all other skills inherit its constraints. It sits outside
`skills/` because it is the foundational constraint layer, not an operational
skill.

## Operational Skills (`skills/`)

### meps_schema_linkage/

Schema-first data loading, file recognition, and linkage patterns for the 9
MEPS data categories across 2018-2022. Teaches the agent how to read schema.txt
files, resolve file paths from year/category codes, and establish cross-file
joins before analysis begins.

### cholesterol_cohort_labeling/

Cohort construction (diagnosed OR treated high cholesterol, adults >= 20) and
treatment pattern labeling (four mutually exclusive classes based on visit and
drug indicators). Covers Phase 2 and Phase 3 logic including conditional drug
inclusion and the 0.1% exclusion rule.

### ahrq_brief_replication/

Replication targets from AHRQ Statistical Brief #566: five study objectives,
five figure specifications, and the criteria for structural and quantitative
matching. Covers Phase 4 (data) and Phase 5 (visualization).

### rwe_consistency/

Validation layer: Pearson/Spearman correlation, disparity ratio preservation,
LOSO robustness, MAPE, trend direction checks, and pass/warn/fail logic.
Defines what it means for a replication to preserve the policy-relevant signals
of the original brief.

### rwe_extension/

Safe extension protocol for new analyses (Phases 7+). Five immutable rules,
safe vs. unsafe operations, directory conventions, and a catalog of known
extensions (age gradient, access interaction, access decomposition).

## Dependency Chain

```
method_contract                  (constitution)
  └── skills/
        meps_schema_linkage      (data loading)
          └── cholesterol_cohort_labeling  (cohort + labeling)
                └── ahrq_brief_replication (objectives + figures)
                      └── rwe_consistency  (validation)
                            └── rwe_extension  (safe extensions)
```

All skills inherit `method_contract`. The chain represents increasing
specificity: from general methodology rules, through data handling, to
study-specific analysis, validation, and extension governance.
