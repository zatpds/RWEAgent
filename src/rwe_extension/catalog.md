# Extension Catalog

Registry of known extensions. Each entry documents the extension's purpose,
consumed artifacts, new assumptions, and output location.

---

## Extension 1 -- Continuous Age Gradient

**Directory**: `extended_results/`

**Research question**: How does the untreated rate vary across the continuous
age spectrum, rather than just the 20-64 / 65+ binary split?

**Consumed artifacts**:
- Labeled cohort from Phase 3
- Person-level weights from Full-Year Consolidated files

**New assumptions**:
- Uses 5-year or 10-year age bins instead of the core's two-group split
- Treats age as a continuous or finely-binned variable

**Departures from core methodology**:
- Age grouping is finer than the core's 20-64 / 65+ split
- This is a sensitivity analysis, not a replacement

**Modifies backbone**: No

**Key findings context**: Expected to show a gradient where untreated rates
are highest in younger adults and decrease with age, with a potential
inflection around age 65 (Medicare eligibility).

---

## Extension 2 -- Insurance x Usual-Source-of-Care Interaction

**Directory**: `extended_results_2/`

**Research question**: Is the effect of insurance status on untreated HC
moderated by whether the person has a usual source of care? Are access
barriers (no USC) more important than insurance alone?

**Consumed artifacts**:
- Labeled cohort from Phase 3
- Subgroup variables (INSCOVxx, HAVEUS42)
- Person-level weights

**New assumptions**:
- Cross-tabulates insurance status by USC status
- May use regression or interaction analysis
- Some cell sizes may be small (especially uninsured + no USC among elderly)

**Departures from core methodology**:
- Creates interaction subgroups not present in the core analysis
- Small-cell estimates may require additional caveats

**Modifies backbone**: No

**Key findings context**: Expected to show that lacking a usual source of
care amplifies the effect of being uninsured, and that USC is a stronger
predictor of treatment than insurance status alone.

---

## Extension 3 -- Access Driver Decomposition

**Directory**: `extended_results_3/`

**Research question**: What proportion of the untreated rate can be attributed
to insurance barriers vs. access barriers (USC) vs. other factors?

**Consumed artifacts**:
- Labeled cohort from Phase 3
- Subgroup variables
- Person-level weights

**New assumptions**:
- Uses decomposition or attribution methods
- May involve simulated counterfactual rates
- Proxy-dependent: results are conditional on the available MEPS variables

**Departures from core methodology**:
- Introduces causal or quasi-causal attribution logic not present in the
  descriptive core analysis
- Must be clearly labeled as exploratory/sensitivity

**Modifies backbone**: No

**Key findings context**: Expected to show that access barriers (no USC,
uninsured) account for a substantial share of the untreated population,
with USC potentially being the more important factor.

---

## Adding New Extensions

When registering a new extension, add an entry to this catalog with:

1. **Directory** -- where the outputs live
2. **Research question** -- what new question it answers
3. **Consumed artifacts** -- which validated outputs it uses
4. **New assumptions** -- what new logic or data it introduces
5. **Departures** -- any relaxed constraints
6. **Modifies backbone** -- must be "No"
7. **Key findings context** -- what the extension is expected to show

This catalog serves as the single place to find all extensions and their
relationships to the core analysis.
