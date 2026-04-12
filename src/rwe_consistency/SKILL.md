---
name: rwe-consistency
description: >-
  Validation layer for RWE replication: correlation checks, disparity
  preservation, LOSO robustness, and pass/warn/fail logic. Use when running
  validation, checking fidelity, or assessing replication quality against the
  reference brief.
---

# RWE Consistency Validation Skill

This skill governs the validation phase (after Phase 5). It teaches the agent
how to assess whether a replication preserves the policy-relevant signals of
the original AHRQ Statistical Brief #566. It operates under the method
contract and assumes the replication objectives have been computed per the
ahrq-brief-replication skill.

## 1. Validation Philosophy

The goal is **not** exact numerical replication. Methodological differences
(visit mapping, drug class scope, weight edge cases) make exact matches
unlikely. The goal is to verify that:

- The same **policy-relevant conclusions** hold
- The same **subgroup disparities** are preserved
- The same **temporal trends** appear
- The **magnitude** of estimates is in a reasonable range

## 2. Three Consistency Tiers

### Tier 1 -- Narrative Consistency

Do the high-level conclusions from your replication match the brief?

- Untreated HC increased over time
- Nonelderly are more likely untreated than elderly
- Uninsured and no-USC subgroups have worst untreated rates
- Medication-without-visits is a common pattern

### Tier 2 -- Structural Consistency

Does your output have the same analytic structure?

- Four treatment pattern categories present
- Two time windows (2018-19, 2021-22)
- Two age groups (20-64, 65+)
- Correct subgroup dimensions for Objectives 4-5
- Five figures with correct chart types

### Tier 3 -- Quantitative Consistency

Are the numbers close enough?

| Metric | What it measures | Threshold | Tier |
|---|---|---|---|
| Pearson r | Linear correlation of subgroup percentages | >= 0.90 (pass), 0.80-0.90 (warn) | Quantitative |
| Spearman rho | Rank-order preservation | >= 0.85 (pass), 0.75-0.85 (warn) | Quantitative |
| MAPE | Mean absolute percentage error | <= 15% (pass), 15-25% (warn) | Quantitative |
| Max absolute deviation | Worst single-point error | <= 10 pp (pass), 10-15 pp (warn) | Quantitative |
| Disparity ratio preservation | Key disparities maintained | Same direction and within 20% relative (pass) | Quantitative |
| Trend direction | Temporal trends match | All trends same direction (pass) | Structural |

Full metric definitions: [metrics.md](metrics.md)

## 3. Disparity Ratios

Two critical disparity ratios must be preserved:

- **Uninsured / Private**: untreated rate among uninsured divided by
  untreated rate among privately insured (nonelderly)
- **No-USC / Has-USC**: untreated rate among those without a usual source
  of care divided by untreated rate among those with one

These ratios capture the policy signal: access barriers drive untreated HC.
If the replication reverses or dramatically shrinks these ratios, something
is wrong.

## 4. LOSO Robustness

Leave-One-Subgroup-Out (LOSO) checks whether the overall correlation is
robust to removing any single subgroup. If removing one subgroup causes a
large drop in correlation, that subgroup is "fragile" and warrants scrutiny.

Full LOSO protocol: [loso.md](loso.md)

## 5. Known Divergences

Some differences between the replication and the brief are expected and
documented:

- **Visit mapping**: the brief may define HC-related visits differently
- **Drug class scope**: `TC1 = 27` vs. potentially narrower definitions
- **Weight implementation**: edge cases in reserved-code handling

These are **acceptable** divergences. They should be noted but do not trigger
a fail.

**Unacceptable** divergences: reversed trends, missing treatment categories,
dramatically different population sizes, altered subgroup definitions.

Full decision framework: [pass_warn_fail.md](pass_warn_fail.md)

## 6. Validation Outputs

The validation phase should produce:

- A consistency summary report (markdown or CSV)
- Metric values for each time window
- LOSO results with confidence tiers
- Disparity ratio comparisons
- An overall pass/warn/fail determination

## Enforcement Checklist

```
RWE Consistency Audit
- [ ] Narrative consistency verified (key conclusions match)
- [ ] Structural consistency verified (categories, groupings, figure types)
- [ ] Pearson r computed for both time windows
- [ ] Spearman rho computed for both time windows
- [ ] MAPE computed
- [ ] Disparity ratios compared (uninsured/private, no-USC/has-USC)
- [ ] Trend direction verified for all major metrics
- [ ] LOSO robustness check completed
- [ ] Known divergences documented
- [ ] Overall pass/warn/fail determination made
```
