# MEPS Data Linkage Patterns - Phase 1 Documentation

## Overview
This document describes the linkage patterns required for the high cholesterol treatment patterns study. All linkages follow the schema-first approach and adhere to the method contract.

## Core Linkage Rules

### 1. Person-Level Join
- **Variable**: `DUPERSID` (Sample Person ID)
- **Usage**: The sole person-level key for cross-file matching
- **Note**: Present in all MEPS files

### 2. Condition-to-Event Linkage (Three-Hop Path)
- **Path**: Medical Conditions → Condition-Event Link → Event Files
- **Step 1**: Medical Conditions (`CONDIDX`) → Condition-Event Link (`CONDIDX`)
- **Step 2**: Condition-Event Link (`EVNTIDX`) → Event Files (`EVNTIDX`)
- **Prohibition**: Direct joins from Conditions to Events are NOT allowed

### 3. Medication Linkage
- **Path**: Condition-Event Link (IF2) → Prescribed Medicines
- **Step 1**: Condition-Event Link IF2 (`LINKIDX`) → Prescribed Medicines (`LINKIDX`)
- **Note**: Uses `LINKIDX` (not `EVNTIDX`) for medication linkage

## Data Categories and Linkage Roles

### Category 1: Medical Conditions
- **Files**: H207, H214, H231, H241
- **Primary Keys**: `DUPERSID`, `CONDIDX`
- **Role**: Identify high cholesterol conditions
- **Target for Linkage**: Linked to Condition-Event Link via `CONDIDX`

### Category 2: Condition-Event Link
- **Files**: H206I, H213I, H229I, H239I
- **Primary Keys**: `CONDIDX`, `EVNTIDX`, `LINKIDX`
- **Role**: Bridge between conditions and events
- **Sub-files**: 
  - IF1: Condition-Event links (used with EVNTIDX)
  - IF2: Rx-Event links (used with LINKIDX)

### Category 3-5: Ambulatory Care (Office-Based, Outpatient, ER)
- **Files**: H206G/F/E, H213G/F/E, H229G/F/E, H239G/F/E
- **Primary Keys**: `DUPERSID`, `EVNTIDX`
- **Role**: Capture ambulatory visits (EVENTYPE 1, 2, 3)
- **EVENTYPE Values**:
  - 1: Office-based visits (MVIS)
  - 2: Outpatient visits (OPAT) 
  - 3: Emergency room visits (EROM)

### Category 6: Prescribed Medicines
- **Files**: H206A, H213A, H229A, H239A
- **Primary Keys**: `DUPERSID`, `LINKIDX`
- **Role**: Identify antihyperlipidemic drugs (TC1 = 27)
- **Link Target**: Connected via IF2 file using `LINKIDX`

### Category 7-8: Inpatient and Home Health
- **Files**: H206D/H, H213D/H, H229D/H, H239D/H
- **Primary Keys**: `DUPERSID`, `EVNTIDX`
- **Role**: Excluded from visit indicator
- **EVENTYPE Values**:
  - 4: Inpatient stays (STAZ)
  - 7: Home health visits (HVIS)

### Category 9: Full-Year Consolidated
- **Files**: H209, H216, H233, H243
- **Primary Keys**: `DUPERSID`
- **Role**: Demographics, weights, diagnosed flag
- **Critical Variables**:
  - `CHOLDX`: Diagnosed high cholesterol flag
  - `PERWTxxF`: Person-level weights
  - `AGExxX`: Age variables
  - `VARSTR`, `VARPSU`: Variance estimation

## Study-Specific Linkage Logic

### High Cholesterol Condition Identification
- **Source**: Medical Conditions files
- **Codes**: 
  - CCSR: `END010`
  - ICD-10-CM: `E78*` (starts with E78)

### High Cholesterol Visit Identification
- **Path**: Medical Conditions → Condition-Event Link → Ambulatory Events
- **Filter**: Only ambulatory visits (EVENTYPE 1, 2, 3)
- **Exclude**: Hospital stays (EVENTYPE 4) and home health (EVENTYPE 7)

### High Cholesterol Drug Identification
- **Source**: Prescribed Medicines
- **Code**: `TC1 = 27` (Antihyperlipidemic Agents)
- **Conditional Inclusion**: 
  - Statins, bile acid sequestrants, PCSK9 inhibitors: require linked HC diagnosis
  - Other subclasses: unconditional inclusion

## Reserved Codes Handling
Values {-1, -7, -8, -10, -15} must be converted to NaN before any computation.

## Time Windows
- **2018-19**: H206/H207/H209 + H213/H214/H216
- **2021-22**: H229/H231/H233 + H239/H241/H243
- **Annualization**: All weighted estimates divided by 2 for pooled windows