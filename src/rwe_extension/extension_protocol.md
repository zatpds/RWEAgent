# Extension Protocol

Step-by-step procedure for safely adding a new analysis to the project
without compromising the validated core methodology.

---

## Step 1 -- State the Research Question

Before writing any code, clearly articulate:

- **What** new question does this extension answer?
- **Why** can't the core Phases 1-6 already answer it?
- **How** does this relate to the policy narrative (treatment gaps, access
  barriers)?

Write this as 1-3 sentences in the extension's README.

---

## Step 2 -- Identify Consumed Artifacts

List which validated outputs this extension will use as inputs:

| Artifact | Source phase | Typical file |
|---|---|---|
| Cohort dataset | Phase 2 | `stage2_cohort_data.csv` |
| Labeled cohort | Phase 3 | `labeled_cohort_data.csv` |
| Treatment summary | Phase 3 | `treatment_pattern_summary.csv` |
| Objective CSVs | Phase 4 | `objective1_population_size.csv` etc. |
| Validation metrics | Validation | consistency summary outputs |

Extensions should consume these as **read-only inputs**. Do not re-derive
the cohort or re-label treatment patterns.

---

## Step 3 -- List New Assumptions

Every extension introduces at least one new element not present in the core
analysis. Document each one:

- New variables used (e.g., continuous age instead of age groups)
- New statistical methods (e.g., logistic regression, decomposition)
- Proxy variables or approximations (e.g., simulated interaction effects)
- Subgroup definitions that differ from the core (must be clearly labeled)

For each assumption, note whether it is:
- **Conservative** (likely underestimates the effect)
- **Liberal** (likely overestimates the effect)
- **Neutral** (direction of bias unclear)

---

## Step 4 -- Write Code in Isolated Directory

Create the extension directory:

```
extended_results_N/
  README.md          -- documentation (required)
  analysis.py        -- main analysis script
  *.csv              -- output data
  *.png              -- output figures
```

The analysis script should:
- Load validated artifacts from their original locations (read-only)
- Perform the new computations
- Save all outputs to the extension directory
- Not modify any file outside the extension directory

---

## Step 5 -- Document Departures

In the extension's README, include a "Departures from Core Methodology"
section listing any rules that were intentionally relaxed:

```markdown
## Departures from Core Methodology

1. **Age threshold**: This extension uses 5-year age bins instead of the
   standard 20-64 / 65+ split. Justification: continuous age gradient
   analysis requires finer granularity.
   - This is a **sensitivity analysis**, not a replacement for the core
     age groups.
```

If there are no departures, state explicitly: "This extension introduces no
departures from the core methodology."

---

## Step 6 -- Consistency Check

After running the extension, verify that it does not contradict the core
results:

1. **Population check**: if the extension computes population totals, they
   should be consistent with (or a subset of) the Phase 4 totals.
2. **Direction check**: if the extension finds effects in a particular
   direction, verify they align with the core analysis's findings.
3. **Weight check**: confirm that annualized weighted estimates match the
   core analysis when applied to the same population.

If any inconsistency is found, investigate before publishing the extension.

---

## Step 7 -- Label Sensitivity Analyses

If the extension produces results that use non-standard definitions or
relaxed constraints, every output must be clearly labeled:

- In filenames: prefix with `sensitivity_` (e.g., `sensitivity_age_bins.csv`)
- In figures: include "Sensitivity Analysis" in the title or subtitle
- In the README: section header "Sensitivity Analysis"

This prevents downstream consumers from confusing sensitivity results with
core replication results.

---

## Anti-Patterns

| What NOT to do | Why |
|---|---|
| Modify `labeled_cohort_data.csv` in place | Corrupts Phase 3 output |
| Redefine `no_treatment` to include hospital-only cases | Violates treatment pattern fixity |
| Use `PERWT` from event files instead of Full-Year Consolidated | Wrong weight source |
| Put extension outputs in Phase 4 or Phase 5 directories | Contaminates core outputs |
| Skip the README | No documentation = no reproducibility |
| Run the extension before validation passes | Extension on unvalidated backbone |
