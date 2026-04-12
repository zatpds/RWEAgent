#!/usr/bin/env python3
"""
Stage 1 -- Data Linkage & Data Dictionary

Reusable module for loading MEPS data files, validating core variables,
and producing the Phase 1 artifacts.

Usage:
    python phase1_outputs/stage1_data_linkage.py          # regenerate all outputs
    from phase1_outputs.stage1_data_linkage import load_file, CORE_VARIABLES  # import helpers
"""

import csv
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "phase1_outputs"

RESERVED_CODES = {-1, -7, -8, -10, -15}

YEAR_SUFFIXES = {"2018": "18", "2019": "19", "2021": "21", "2022": "22"}

YEAR_TO_FILE_MAP: dict[int, dict[int, dict[str, str]]] = {
    2018: {
        1: {"dir": "1 Medical Conditions/H207",       "files": ["h207.xlsx"]},
        2: {"dir": "2 Condition-Event Link/H206I",     "files": ["h206if1.xlsx", "h206if2.xlsx"]},
        3: {"dir": "3 Office-Based Medical Provider Visits/H206G", "files": ["h206g.xlsx"]},
        4: {"dir": "4 Outpatient Visits/H206F",        "files": ["h206f.xlsx"]},
        5: {"dir": "5 Emergency Room Visits/H206E",    "files": ["h206e.xlsx"]},
        6: {"dir": "6 Internal versions of the Prescribed Medicines/H206A", "files": ["h206a.xlsx"]},
        7: {"dir": "7 Hospital Inpatient Stays/H206D",  "files": ["h206d.xlsx"]},
        8: {"dir": "8 Home Health/H206H",               "files": ["h206h.xlsx"]},
        9: {"dir": "9 Full-Year Consolidate Data/H209",  "files": ["h209.xlsx"]},
    },
    2019: {
        1: {"dir": "1 Medical Conditions/H214",       "files": ["h214.xlsx"]},
        2: {"dir": "2 Condition-Event Link/H213I",     "files": ["h213if1.xlsx", "h213if2.xlsx"]},
        3: {"dir": "3 Office-Based Medical Provider Visits/H213G", "files": ["h213g.xlsx"]},
        4: {"dir": "4 Outpatient Visits/H213F",        "files": ["h213f.xlsx"]},
        5: {"dir": "5 Emergency Room Visits/H213E",    "files": ["h213e.xlsx"]},
        6: {"dir": "6 Internal versions of the Prescribed Medicines/H213A", "files": ["h213a.xlsx"]},
        7: {"dir": "7 Hospital Inpatient Stays/H213D",  "files": ["h213d.xlsx"]},
        8: {"dir": "8 Home Health/H213H",               "files": ["h213h.xlsx"]},
        9: {"dir": "9 Full-Year Consolidate Data/H216",  "files": ["h216.xlsx"]},
    },
    2021: {
        1: {"dir": "1 Medical Conditions/H231",       "files": ["h231.xlsx"]},
        2: {"dir": "2 Condition-Event Link/H229I",     "files": ["h229if1.xlsx"]},
        3: {"dir": "3 Office-Based Medical Provider Visits/H229G", "files": ["h229g.xlsx"]},
        4: {"dir": "4 Outpatient Visits/H229F",        "files": ["H229F.xlsx"]},  # uppercase on disk
        5: {"dir": "5 Emergency Room Visits/H229E",    "files": ["H229E.xlsx"]},  # uppercase on disk
        6: {"dir": "6 Internal versions of the Prescribed Medicines/H229A", "files": ["h229a.xlsx"]},
        7: {"dir": "7 Hospital Inpatient Stays/H229D",  "files": ["h229d.xlsx"]},
        8: {"dir": "8 Home Health/H229H",               "files": ["h229h.xlsx"]},
        9: {"dir": "9 Full-Year Consolidate Data/H233",  "files": ["h233.xlsx"]},
    },
    2022: {
        1: {"dir": "1 Medical Conditions/H241",       "files": ["h241.xlsx"]},
        2: {"dir": "2 Condition-Event Link/H239I",     "files": ["h239if1.xlsx"]},
        3: {"dir": "3 Office-Based Medical Provider Visits/H239G", "files": ["h239g.xlsx"]},
        4: {"dir": "4 Outpatient Visits/H239F",        "files": ["h239f.xlsx"]},
        5: {"dir": "5 Emergency Room Visits/H239E",    "files": ["h239e.xlsx"]},
        6: {"dir": "6 Internal versions of the Prescribed Medicines/H239A", "files": ["h239a.xlsx"]},
        7: {"dir": "7 Hospital Inpatient Stays/H239D",  "files": ["h239d.xlsx"]},
        8: {"dir": "8 Home Health/H239H",               "files": ["h239h.xlsx"]},
        9: {"dir": "9 Full-Year Consolidate Data/H243",  "files": ["h243.xlsx"]},
    },
}

CATEGORY_NAMES = {
    1: "Medical Conditions",
    2: "Condition-Event Link",
    3: "Office-Based Medical Provider Visits",
    4: "Outpatient Visits",
    5: "Emergency Room Visits",
    6: "Prescribed Medicines",
    7: "Hospital Inpatient Stays",
    8: "Home Health",
    9: "Full-Year Consolidate Data",
}

# Core variables per category (from constraints.md §5).
# Year-templated patterns use "xx" which expands to 18/19/21/22.
CORE_VARIABLES: dict[int, list[str]] = {
    1: ["DUPERSID", "CONDIDX", "CCSR1X", "CCSR2X", "CCSR3X", "ICD10CDX"],
    2: ["DUPERSID", "CONDIDX", "EVNTIDX", "LINKIDX", "EVENTYPE", "CLNKIDX"],
    3: ["DUPERSID", "EVNTIDX"],
    4: ["DUPERSID", "EVNTIDX"],
    5: ["DUPERSID", "EVNTIDX"],
    6: ["DUPERSID", "LINKIDX", "RXNAME", "TC1", "TC2", "TC3"],
    7: ["DUPERSID", "EVNTIDX"],
    8: ["DUPERSID", "EVNTIDX"],
    9: [
        "DUPERSID", "AGExxX", "SEX", "RACETHX", "MARRYxxX",
        "POVCATxx", "INSCOVxx", "CHOLDX", "DIABDX_M18", "HAVEUS42",
        "PERWTxxF", "VARSTR", "VARPSU",
    ],
}


def expand_var(pattern: str, year: int) -> str:
    yy = str(year)[-2:]
    return pattern.replace("xx", yy)


def expand_core_vars(category: int, year: int) -> list[str]:
    return [expand_var(v, year) for v in CORE_VARIABLES[category]]


def resolve_file(year: int, category: int, file_idx: int = 0) -> Path:
    entry = YEAR_TO_FILE_MAP[year][category]
    return DATA_DIR / entry["dir"] / entry["files"][file_idx]


def load_file(
    year: int, category: int, file_idx: int = 0,
    usecols: list[str] | None = None, nrows: int | None = None,
) -> pd.DataFrame:
    """Load a MEPS Excel file. Always reads the full column set if usecols is
    None, to avoid the schema-parsing false-negative problem."""
    path = resolve_file(year, category, file_idx)
    kwargs: dict[str, Any] = {}
    if usecols is not None:
        kwargs["usecols"] = usecols
    if nrows is not None:
        kwargs["nrows"] = nrows
    return pd.read_excel(path, **kwargs)


def replace_reserved(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in df.select_dtypes(include="number").columns:
        mask = df[col].isin(RESERVED_CODES)
        if mask.any():
            df.loc[mask, col] = np.nan
    return df


def count_reserved(series: pd.Series) -> int:
    if not pd.api.types.is_numeric_dtype(series):
        num = pd.to_numeric(series, errors="coerce")
    else:
        num = series
    return int(num.isin(RESERVED_CODES).sum())


# ---------------------------------------------------------------------------
# Phase 1 artifact generation
# ---------------------------------------------------------------------------

def generate_variable_validation() -> pd.DataFrame:
    """Validate every core variable across all years/categories/files.
    Also records every column found in each file for the full data dictionary."""
    rows: list[dict] = []

    for year in sorted(YEAR_TO_FILE_MAP):
        for cat in sorted(YEAR_TO_FILE_MAP[year]):
            entry = YEAR_TO_FILE_MAP[year][cat]
            for fname in entry["files"]:
                path = DATA_DIR / entry["dir"] / fname
                if not path.exists():
                    for fglob in path.parent.glob("*.xlsx"):
                        if fglob.name.lower() == fname.lower():
                            path = fglob
                            fname = fglob.name
                            break

                print(f"  {year} cat{cat} {fname}...", end=" ", flush=True)

                try:
                    df = pd.read_excel(path, nrows=200)
                except Exception as e:
                    print(f"ERROR: {e}")
                    for var in expand_core_vars(cat, year):
                        rows.append(dict(
                            year=year, category=CATEGORY_NAMES[cat],
                            category_num=cat, file=fname, variable=var,
                            exists=False, dtype="ERROR",
                            n_reserved_codes=0, pct_missing=100.0,
                        ))
                    continue

                actual_cols = set(df.columns)
                core = expand_core_vars(cat, year)

                for var in core:
                    exists = var in actual_cols
                    rows.append(dict(
                        year=year, category=CATEGORY_NAMES[cat],
                        category_num=cat, file=fname, variable=var,
                        exists=exists,
                        dtype=str(df[var].dtype) if exists else "N/A",
                        n_reserved_codes=count_reserved(df[var]) if exists else 0,
                        pct_missing=round(
                            float(df[var].isna().mean() * 100), 2
                        ) if exists else 100.0,
                    ))

                for col in sorted(actual_cols):
                    if col not in core:
                        rows.append(dict(
                            year=year, category=CATEGORY_NAMES[cat],
                            category_num=cat, file=fname, variable=col,
                            exists=True,
                            dtype=str(df[col].dtype),
                            n_reserved_codes=count_reserved(df[col]),
                            pct_missing=round(
                                float(df[col].isna().mean() * 100), 2
                            ),
                        ))

                print(f"{len(df.columns)} cols OK")

    return pd.DataFrame(rows)


def generate_data_dictionary(vv: pd.DataFrame) -> str:
    """Build a variable-level markdown data dictionary from validation results."""

    schema_descs = _load_schema_descriptions()

    grouped = (
        vv.groupby("variable")
        .agg(
            years=("year", lambda s: sorted(set(s))),
            categories=("category", lambda s: ", ".join(sorted(set(s)))),
            presence=("exists", "sum"),
            total=("exists", "size"),
            reserved=("n_reserved_codes", "sum"),
            missing=("pct_missing", "mean"),
        )
        .sort_index()
    )

    lines = [
        "# MEPS Data Dictionary -- High Cholesterol Treatment Patterns Study\n",
        f"**Total unique variables**: {len(grouped)}  ",
        f"**Variables with reserved codes**: "
        f"{(grouped['reserved'] > 0).sum()}\n",
        "## Study-Critical Variables\n",
    ]

    study_vars = set()
    for cat_vars in CORE_VARIABLES.values():
        for v in cat_vars:
            for yr in [2018, 2019, 2021, 2022]:
                study_vars.add(expand_var(v, yr))
            if "xx" not in v:
                study_vars.add(v)

    lines.append(
        "| Variable | Description | Categories | Years | "
        "Presence | Reserved Codes |"
    )
    lines.append("|---|---|---|---|---|---|")

    for var in sorted(study_vars):
        if var not in grouped.index:
            continue
        row = grouped.loc[var]
        desc = schema_descs.get(var, _guess_description(var))
        lines.append(
            f"| {var} | {desc} | {row['categories']} | "
            f"{row['years']} | {row['presence']}/{row['total']} | "
            f"{row['reserved']} |"
        )

    lines.append("\n## All Variables\n")
    lines.append(
        "| Variable | Description | Categories | Years | "
        "Presence Rate | Reserved Codes |"
    )
    lines.append("|---|---|---|---|---|---|")

    total_combos = len(vv.groupby(["category_num", "year"]).size())
    for var, row in grouped.iterrows():
        desc = schema_descs.get(str(var), _guess_description(str(var)))
        pct = round(row["presence"] / total_combos * 100, 1) if total_combos else 0
        lines.append(
            f"| {var} | {desc} | {row['categories']} | "
            f"{row['years']} | {pct}% | {row['reserved']} |"
        )

    return "\n".join(lines)


def _load_schema_descriptions() -> dict[str, str]:
    """Extract variable descriptions from all schema.txt files."""
    descs: dict[str, str] = {}
    for schema_path in DATA_DIR.rglob("schema.txt"):
        text = schema_path.read_text(encoding="utf-8", errors="replace")
        # Match bold variable names: | **VARNAME** | Label | Description |
        for m in re.finditer(
            r"\|\s*\*\*(\w+)\*\*\s*\|\s*([^|]+?)\s*\|", text
        ):
            name, label = m.group(1), m.group(2).strip()
            if name not in descs and len(label) > 2:
                descs[name] = label

        # Match range patterns like **CCSR1X-3X** and expand
        for m in re.finditer(
            r"\|\s*\*\*(\w+?)(\d+)([\w]*?)[-–](\d+)\3\*\*\s*\|\s*([^|]+?)\s*\|",
            text,
        ):
            prefix, start, suffix, end, label = (
                m.group(1), int(m.group(2)), m.group(3),
                int(m.group(4)), m.group(5).strip(),
            )
            for i in range(start, end + 1):
                expanded = f"{prefix}{i}{suffix}"
                if expanded not in descs:
                    descs[expanded] = label

    return descs


def _guess_description(var: str) -> str:
    v = var.upper()
    if "DUPERSID" in v: return "Sample Person ID (sole person-level key)"
    if "CONDIDX" in v: return "Condition ID"
    if "EVNTIDX" in v: return "Event ID"
    if "LINKIDX" in v: return "Prescribed Medicine Link ID"
    if "CLNKIDX" in v: return "Condition-Event Link ID"
    if "EVENTYPE" in v: return "Event type code (1=office, 2=outpatient, 3=ER, 4=inpatient, 7=home health, 8=Rx)"
    if v.startswith("CCSR"): return "CCSR diagnostic category code"
    if "ICD10CDX" in v: return "ICD-10-CM 3-digit diagnosis code"
    if v.startswith("TC"): return "Multum Lexicon therapeutic class code"
    if "RXNAME" in v: return "Prescription medicine name"
    if v.startswith("AGE") and v.endswith("X"): return "Age at end of calendar year"
    if v == "SEX": return "Sex (1=Male, 2=Female)"
    if "RACETHX" in v: return "Race/ethnicity summary"
    if v.startswith("MARRY"): return "Marital status"
    if v.startswith("POVCAT"): return "Poverty category (1=Poor to 5=High income)"
    if v.startswith("INSCOV"): return "Insurance coverage (1=Private, 2=Public only, 3=Uninsured)"
    if "CHOLDX" in v: return "Ever told had high cholesterol (1=Yes, 2=No)"
    if "DIABDX" in v: return "Diabetes diagnosis flag"
    if "HAVEUS42" in v: return "Usual source of care (1=Yes, 2=No)"
    if v.startswith("PERWT") and v.endswith("F"): return "Final person-level weight"
    if "VARSTR" in v: return "Variance estimation stratum"
    if "VARPSU" in v: return "Variance estimation PSU"
    return "General variable"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=" * 60)
    print("Stage 1 -- Data Linkage & Data Dictionary")
    print("=" * 60)

    out_data = OUTPUT_DIR / "data"
    out_data.mkdir(parents=True, exist_ok=True)

    print("\n[1/2] Generating variable validation...")
    vv = generate_variable_validation()
    vv_path = out_data / "variable_validation.csv"
    vv.to_csv(vv_path, index=False)
    print(f"\n  Saved {len(vv)} rows to {vv_path.relative_to(PROJECT_ROOT)}")

    n_exists = vv["exists"].sum()
    n_total = len(vv)
    print(f"  {n_exists}/{n_total} variable-file entries confirmed present")

    core_mask = vv["variable"].isin(
        {expand_var(v, y)
         for cat_vars in CORE_VARIABLES.values()
         for v in cat_vars
         for y in [2018, 2019, 2021, 2022]}
        | {v for cat_vars in CORE_VARIABLES.values()
           for v in cat_vars if "xx" not in v}
    )
    core_vv = vv[core_mask]
    core_missing = core_vv[~core_vv["exists"]]
    if len(core_missing) > 0:
        print(f"\n  WARNING: {len(core_missing)} core variable entries missing:")
        for _, row in core_missing.iterrows():
            print(f"    {row['year']} cat{row['category_num']} "
                  f"{row['file']}: {row['variable']}")
    else:
        print("  All core variables confirmed present.")

    print("\n[2/2] Generating data dictionary...")
    dd_md = generate_data_dictionary(vv)
    dd_path = OUTPUT_DIR / "data_dictionary.md"
    dd_path.write_text(dd_md, encoding="utf-8")
    print(f"  Saved {len(dd_md)} chars to {dd_path.relative_to(PROJECT_ROOT)}")

    print("\nDone.")


if __name__ == "__main__":
    main()
