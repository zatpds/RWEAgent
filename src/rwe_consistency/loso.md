# Leave-One-Subgroup-Out (LOSO) Protocol

LOSO is a robustness check that tests whether the overall replication
correlation is driven by a single dominant subgroup. If removing one subgroup
causes a large drop in correlation, that subgroup is "fragile."

---

## Purpose

High overall correlation (e.g., Pearson r = 0.95) can mask a poor fit for
individual subgroups. LOSO identifies:

- Which subgroups contribute most to the correlation
- Which subgroups are fragile (poorly replicated)
- Whether the correlation is robust or artificially inflated

---

## Procedure

1. Start with the full paired vector of subgroup untreated percentages
   (replicated vs. reference), as used for the Pearson r calculation.

2. For each subgroup i (i = 1 to n):
   a. Remove the i-th pair from both vectors.
   b. Recompute Pearson r on the remaining (n-1) pairs.
   c. Record the leave-one-out correlation: `r_(-i)`.

3. Compute the drop for each subgroup:
   ```
   drop_i = r_full - r_(-i)
   ```
   A positive drop means removing that subgroup decreased the correlation
   (the subgroup was well-fit and contributing positively). A negative drop
   means removing it increased the correlation (the subgroup was poorly fit).

4. Flag subgroups where `drop_i < -0.03` (removing the subgroup improves
   correlation by more than 0.03) as fragile.

---

## Interpretation

### Stable Result

All `r_(-i)` values remain close to `r_full` (within +/- 0.03). No single
subgroup dominates. The correlation is robust.

### Fragile Subgroup

One or more subgroups show `drop_i < -0.03`. Investigate:

- Is the definition of that subgroup different between the replication and
  the brief?
- Is the subgroup small enough that noise dominates?
- Does the subgroup have a known methodological divergence (e.g., specialist
  check-up logic)?

### Dominated Result

One subgroup shows `drop_i > 0.05` while others are near zero. The overall
correlation is disproportionately driven by one data point. The correlation
is less informative than it appears.

---

## Confidence Tiers

Based on LOSO results, assign a confidence tier to the overall correlation:

| Tier | Criterion |
|---|---|
| High | No subgroup has `|drop_i|` > 0.03 |
| Moderate | 1-2 subgroups have `|drop_i|` in (0.03, 0.05] |
| Low | Any subgroup has `|drop_i|` > 0.05, or 3+ subgroups have `|drop_i|` > 0.03 |

---

## Reporting

LOSO results should be reported as:

1. A table showing each subgroup, `r_(-i)`, and `drop_i`.
2. The confidence tier (High / Moderate / Low).
3. A list of fragile subgroups with brief explanations of likely causes.

Example output format:

| Subgroup | r_(-i) | drop_i | Flag |
|---|---|---|---|
| Male | 0.94 | +0.01 | -- |
| Female | 0.95 | 0.00 | -- |
| Uninsured | 0.92 | +0.03 | -- |
| No USC | 0.97 | -0.02 | -- |
| ... | ... | ... | ... |

---

## When to Run LOSO

Run LOSO after computing the main Pearson r for each time window. It is a
mandatory part of the validation phase, not optional.

LOSO should be run separately for:
- 2018-19 subgroup comparisons
- 2021-22 subgroup comparisons
