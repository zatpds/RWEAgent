---
name: rwe-extension
description: >-
  Safe extension protocol for adding new analyses without altering the
  validated core method. Governs Phases 7+ and any future additions. Use
  when proposing new analyses, sensitivity checks, or exploratory studies
  beyond the core replication.
---

# RWE Extension Skill

This skill governs any analysis added **after** the core six-phase pipeline
(Phases 1-6) and the validation phase. Extensions ask new questions using the
same validated backbone. They must not compromise the integrity of the core
replication.

This skill operates under the method contract (`src/method_contract/SKILL.md`)
and assumes the core replication has passed validation per the rwe-consistency
skill.

## 1. Extension Philosophy

Extensions are **new questions, same backbone**:

- They consume validated intermediate outputs (cohort, labeled data, weights)
- They add new computations, visualizations, or statistical methods
- They produce their own outputs in isolated directories
- They never modify upstream Phase 1-6 artifacts

## 2. Five Immutable Rules

These rules are inherited from the method contract and cannot be overridden:

### Rule 1 -- Preserve Definitions

Extensions must not alter any definition from the method contract. If a
genuinely different definition is needed, it must be given a new name and
documented as a sensitivity analysis, not a replacement.

### Rule 2 -- Reuse the Cohort

Extensions must use the same cohort constructed in Phase 2. Subsetting is
allowed (e.g., analyzing only the 20-64 age group). Redefining inclusion
criteria is not.

### Rule 3 -- Preserve Treatment Labels

The four `treatment_pattern` classes are fixed. Extensions may aggregate them
(e.g., "any_treatment" = visits_and_drugs + drugs_no_visits + visits_no_drugs)
but must not split, rename, or reclassify individual labels.

### Rule 4 -- Weight Consistently

Extensions must use the same `PERWTxxF` weights from Full-Year Consolidated
files and the same annualization formula (sum / 2 per pooled window).

### Rule 5 -- Document Departures

If an extension intentionally relaxes a constraint (e.g., a different age
threshold for a sensitivity check), it must:
- Document the relaxation in the extension's own README
- State the justification
- Label the output as a sensitivity analysis

## 3. Safe vs. Unsafe Operations

### Safe (allowed)

- Subset the cohort (e.g., filter to a specific age range or subgroup)
- Add derived variables (e.g., continuous age, interaction terms)
- Aggregate treatment labels (e.g., "any_treatment" vs. "no_treatment")
- Apply new statistical methods (regression, decomposition, etc.)
- Create new figures or tables
- Use additional MEPS variables not used in the core analysis
- Compare to external data sources

### Unsafe (prohibited)

- Change cohort inclusion criteria (age threshold, diagnosed/treated logic)
- Redefine treatment pattern labels
- Use different weight variables or skip annualization
- Modify the linkage path (Conditions -> Link -> Events)
- Alter reserved-code handling
- Overwrite or mutate Phase 1-6 output files
- Silently change a definition without documenting it

## 4. Directory Convention

Each extension gets its own directory:

```
extended_results/    -- extension 1
extended_results_2/  -- extension 2
extended_results_3/  -- extension 3
...
```

Each extension directory must contain:
- A `README.md` documenting the extension's purpose, methods, assumptions,
  and any departures from the core methodology
- All output files (CSVs, figures, reports) produced by the extension
- The analysis script(s) that produced the outputs

## 5. Extension Workflow

Full step-by-step protocol: [extension_protocol.md](extension_protocol.md)

Summary:
1. State the new research question
2. Identify which validated artifacts to consume
3. List new assumptions or proxies
4. Write code in an isolated directory
5. Document departures
6. Run a consistency check against the backbone
7. Label sensitivity analyses explicitly

## 6. Known Extensions

See the extension catalog: [catalog.md](catalog.md)

## Enforcement Checklist

```
RWE Extension Audit
- [ ] Extension consumes validated Phase 2-4 outputs (not raw data redefined)
- [ ] Cohort inclusion criteria unchanged (subsetting only)
- [ ] Treatment pattern labels unchanged (aggregation only)
- [ ] PERWTxxF weights used with annualization
- [ ] Extension outputs in isolated directory
- [ ] README documents purpose, methods, assumptions, departures
- [ ] Sensitivity analyses explicitly labeled
- [ ] No Phase 1-6 files modified
- [ ] Consistency check against backbone completed
```
