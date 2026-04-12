# MEPS Linkage Patterns

This document describes the three linkage patterns used to join MEPS files,
with worked examples and common anti-patterns to avoid.

---

## Pattern A -- Person-Level Join (DUPERSID)

**Key**: `DUPERSID` (10-digit Sample Person ID)

**Scope**: Every MEPS file contains `DUPERSID`. It is the **sole** authorized
person-level join key.

**Usage**: Join any two files on `DUPERSID` to associate person-level records
across file families. For example, join Medical Conditions to Full-Year
Consolidated to get demographics for each condition record.

**Example**:
```
Full-Year Consolidated (H209)     Medical Conditions (H207)
  DUPERSID = "2201012345"    <-->   DUPERSID = "2201012345"
  AGE18X = 55                       CONDIDX = "2201012345001"
  CHOLDX = 1                        ICD10CDX = "E78"
```

**Anti-pattern**: Do NOT use `DUID` + `PID` separately; always use the
composite `DUPERSID`.

---

## Pattern B -- Condition-to-Event (Three-Hop Path)

**Keys**: `CONDIDX` (13-digit Condition ID) and `EVNTIDX` (16-digit Event ID)

**Scope**: Links a medical condition to the healthcare event(s) where it was
reported or treated. This is the **mandatory** three-table path.

### The Three Tables

```
Medical Conditions  --[CONDIDX]-->  Condition-Event Link (IF1)  --[EVNTIDX]-->  Event File
     (category 1)                        (category 2)                        (categories 3-8)
```

### Step-by-Step

1. Start with a condition record in Medical Conditions.
   - Record has `CONDIDX = "2201012345001"`.

2. Find all matching rows in the Condition-Event Link file (IF1) where
   `CONDIDX = "2201012345001"`.
   - Each row gives you an `EVNTIDX` and an `EVENTYPE`.
   - Example: `EVNTIDX = "2201012345010001"`, `EVENTYPE = 1` (office-based).

3. Use `EVNTIDX` to look up the actual event in the appropriate Event file
   (determined by `EVENTYPE`).
   - `EVENTYPE = 1` -> Office-Based Visits (category 3, suffix G).
   - `EVENTYPE = 2` -> Outpatient Visits (category 4, suffix F).
   - `EVENTYPE = 3` -> Emergency Room Visits (category 5, suffix E).
   - `EVENTYPE = 4` -> Hospital Inpatient Stays (category 7, suffix D).
   - `EVENTYPE = 7` -> Home Health (category 8, suffix H).
   - `EVENTYPE = 8` -> Prescribed Medicines (category 6, suffix A).

### EVENTYPE Reference

| Code | Abbreviation | Event file category |
|---|---|---|
| 1 | MVIS | Office-Based Visits (3) |
| 2 | OPAT | Outpatient Visits (4) |
| 3 | EROM | Emergency Room Visits (5) |
| 4 | STAZ | Hospital Inpatient Stays (7) |
| 7 | HVIS | Home Health (8) |
| 8 | PMED | Prescribed Medicines (6) |

### Many-to-Many Relationship

A single condition can link to multiple events, and a single event can link
to multiple conditions. The Link file is the bridge that resolves this
many-to-many relationship.

### Anti-patterns

- **Direct join**: Joining Medical Conditions directly to an Event file by
  any means other than going through the Link file is **prohibited**. There is
  no shared key between Conditions and Events other than the path through the
  Link file.
- **Skipping EVENTYPE**: Loading the event from the wrong file family because
  `EVENTYPE` was not checked. Always route `EVNTIDX` to the correct Event file
  based on `EVENTYPE`.

---

## Pattern C -- Medication Linkage (LINKIDX)

**Key**: `LINKIDX` (16-digit Prescribed Medicine ID)

**Scope**: Links condition-event information to specific prescription drug
records. This uses the IF2 (RXLK) variant of the Condition-Event Link file.

### The Join Path

```
Condition-Event Link (IF2)  --[LINKIDX]-->  Prescribed Medicines (category 6)
     LINKIDX = "2201012345020001"    <-->   LINKIDX = "2201012345020001"
```

### Why LINKIDX Instead of EVNTIDX

The Prescribed Medicines file (category 6) does not use `EVNTIDX` as its
record identifier. Instead, each prescription record has a `LINKIDX`. The IF2
file bridges `EVNTIDX` (from other event files) to `LINKIDX` (in the
Prescribed Medicines file).

When linking conditions to medications:
- Use IF1 (`CONDIDX` -> `EVNTIDX`) for EVENTYPE 8 records to identify which
  conditions are associated with medication events.
- Use IF2 (`EVNTIDX` <-> `LINKIDX`) to resolve which specific prescription
  records are involved.
- Or join IF1 (filtered to EVENTYPE 8) directly to Prescribed Medicines via
  the person-level `DUPERSID` key when you only need to know whether a
  person with a given condition also has prescription records.

### Anti-pattern

- **Using EVNTIDX to join to Prescribed Medicines**: The Prescribed Medicines
  file's primary identifier is `LINKIDX`, not `EVNTIDX`. Joining on `EVNTIDX`
  will produce no matches or incorrect matches.

---

## Summary Table

| Pattern | Key(s) | From | Through | To | When to use |
|---|---|---|---|---|---|
| A | `DUPERSID` | Any file | (direct) | Any file | Person-level cross-file joins |
| B | `CONDIDX`, `EVNTIDX` | Conditions (cat 1) | Link IF1 (cat 2) | Events (cat 3-8) | Condition-to-event linkage |
| C | `LINKIDX` | Link IF2 (cat 2) | (direct) | Rx Medicines (cat 6) | Medication-specific linkage |
