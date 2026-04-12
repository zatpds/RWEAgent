# Skills Index

This file is the **runtime-agnostic discovery manifest** for the RWEAgent skill
system. Any agent runtime -- Cursor, Qwen-Coder-Plus via DashScope, or future
systems -- reads this file to find which skills exist and when to activate them.

## How to Use Skills

1. Read this index to identify the relevant skill for your current task.
2. Read the skill's main `SKILL.md` (path listed below). It summarizes the
   rules and links to reference documents.
3. Follow links to reference docs only when you need deeper detail.
4. The **method-contract** skill is always active. All other skills inherit its
   constraints.

## Skill Registry

| Name | Path | Description | Trigger | Dependencies |
|---|---|---|---|---|
| method-contract | `src/method_contract/SKILL.md` | Non-negotiable methodology rules: linkage, weighting, definitions, phase permissions, extension governance | Always active for any analysis task | None |
| meps-schema-linkage | `src/skills/meps_schema_linkage/SKILL.md` | Schema-first data loading, file recognition, MEPS linkage patterns | Loading or inspecting raw MEPS data files | method-contract |
| cholesterol-cohort-and-labeling | `src/skills/cholesterol_cohort_labeling/SKILL.md` | Cohort construction (diagnosed/treated) and four-class treatment pattern assignment | Defining study cohort, filtering population, assigning treatment labels | method-contract, meps-schema-linkage |
| ahrq-brief-replication | `src/skills/ahrq_brief_replication/SKILL.md` | Replication targets for Statistical Brief #566: five objectives, five figures, matching criteria | Computing study objectives, producing figures, comparing to the brief | method-contract, cholesterol-cohort-and-labeling |
| rwe-consistency | `src/skills/rwe_consistency/SKILL.md` | Validation layer: correlation checks, disparity preservation, LOSO, pass/warn/fail logic | Running validation, checking fidelity, assessing replication quality | method-contract, ahrq-brief-replication |
| rwe-extension | `src/skills/rwe_extension/SKILL.md` | Safe extension protocol: new analyses without altering validated backbone | Adding new analyses, sensitivity checks, exploratory studies | method-contract, rwe-consistency |

## Dependency Graph

```
method-contract
  ├── meps-schema-linkage
  │     └── cholesterol-cohort-and-labeling
  │           └── ahrq-brief-replication
  │                 └── rwe-consistency
  │                       └── rwe-extension
  └── (all skills inherit method-contract)
```

## Notes

- All file paths are **project-relative** (relative to the repository root).
- Skills contain methodology rules only, not executable code. The agent
  generates its own Python based on skill instructions.
- The method-contract skill is the root of the system. If any other skill
  conflicts with method-contract, method-contract wins.
