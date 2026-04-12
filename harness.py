#!/usr/bin/env python3
"""
Phase validation harness for the RWE MEPS study.

Usage:
    python harness.py --phase 1          # validate Phase 1 outputs
    python harness.py --phase 1 --json   # machine-readable output

Can also be imported:
    from harness import validate
    report = validate(1)
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# Core variable expectations (from constraints.md §5)
# Maps category number -> set of variable name patterns.
# Patterns ending with "xx" are year-templated (e.g. AGExxX -> AGE18X).
# ---------------------------------------------------------------------------
YEAR_SUFFIXES = ["18", "19", "21", "22"]

CORE_VARIABLES: dict[int, list[str]] = {
    1: ["DUPERSID", "CONDIDX", "CCSR1X", "CCSR2X", "CCSR3X", "ICD10CDX"],
    2: ["DUPERSID", "CONDIDX", "EVNTIDX", "LINKIDX", "EVENTYPE"],
    3: ["DUPERSID", "EVNTIDX"],
    4: ["DUPERSID", "EVNTIDX"],
    5: ["DUPERSID", "EVNTIDX"],
    6: ["DUPERSID", "LINKIDX", "TC1", "TC2", "TC3"],
    7: ["DUPERSID", "EVNTIDX"],
    8: ["DUPERSID", "EVNTIDX"],
    9: [
        "DUPERSID", "AGExxX", "SEX", "RACETHx", "POVCATxx", "INSCOVxx",
        "CHOLDX", "HAVEUS42", "PERWTxxF", "VARSTR", "VARPSU",
    ],
}

YEAR_TO_FILES: dict[int, dict[int, str]] = {
    2018: {1: "H207", 2: "H206I", 3: "H206G", 4: "H206F", 5: "H206E",
           6: "H206A", 7: "H206D", 8: "H206H", 9: "H209"},
    2019: {1: "H214", 2: "H213I", 3: "H213G", 4: "H213F", 5: "H213E",
           6: "H213A", 7: "H213D", 8: "H213H", 9: "H216"},
    2021: {1: "H231", 2: "H229I", 3: "H229G", 4: "H229F", 5: "H229E",
           6: "H229A", 7: "H229D", 8: "H229H", 9: "H233"},
    2022: {1: "H241", 2: "H239I", 3: "H239G", 4: "H239F", 5: "H239E",
           6: "H239A", 7: "H239D", 8: "H239H", 9: "H243"},
}


def expand_variable(var_pattern: str, year: int) -> str:
    """Expand year-templated variable names: AGExxX -> AGE18X."""
    yy = str(year)[-2:]
    return var_pattern.replace("xx", yy)


# ---------------------------------------------------------------------------
# Report model
# ---------------------------------------------------------------------------
@dataclass
class CheckResult:
    name: str
    status: str  # "PASS", "WARN", "FAIL"
    detail: str = ""


@dataclass
class ValidationReport:
    phase: int
    checks: list[CheckResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.status != "FAIL" for c in self.checks)

    @property
    def n_pass(self) -> int:
        return sum(1 for c in self.checks if c.status == "PASS")

    @property
    def n_warn(self) -> int:
        return sum(1 for c in self.checks if c.status == "WARN")

    @property
    def n_fail(self) -> int:
        return sum(1 for c in self.checks if c.status == "FAIL")

    def summary_line(self) -> str:
        verdict = "PASSED" if self.passed else "FAILED"
        return (f"Phase {self.phase} validation: {verdict} "
                f"({self.n_pass} pass, {self.n_warn} warn, {self.n_fail} fail)")

    def to_markdown(self) -> str:
        lines = [
            f"# Phase {self.phase} Validation Report\n",
            f"**Verdict**: {('PASSED' if self.passed else 'FAILED')}\n",
            f"| # | Check | Status | Detail |",
            f"|---|-------|--------|--------|",
        ]
        for i, c in enumerate(self.checks, 1):
            icon = {"PASS": "PASS", "WARN": "WARN", "FAIL": "FAIL"}[c.status]
            detail = c.detail.replace("|", "/").replace("\n", " ")[:200]
            lines.append(f"| {i} | {c.name} | {icon} | {detail} |")
        lines.append(f"\n**Summary**: {self.summary_line()}")
        return "\n".join(lines)

    def to_json(self) -> str:
        return json.dumps({
            "phase": self.phase,
            "passed": self.passed,
            "summary": self.summary_line(),
            "checks": [
                {"name": c.name, "status": c.status, "detail": c.detail}
                for c in self.checks
            ],
        }, indent=2)


# ---------------------------------------------------------------------------
# Base validator
# ---------------------------------------------------------------------------
class PhaseValidator:
    def __init__(self, phase: int):
        self.phase = phase
        self.root = PROJECT_ROOT / f"phase{phase}_outputs"
        self.report = ValidationReport(phase=phase)

    def add(self, name: str, status: str, detail: str = ""):
        self.report.checks.append(CheckResult(name, status, detail))

    # -- helpers --

    def check_file_exists(self, rel_path: str, label: str | None = None) -> Path | None:
        label = label or rel_path
        candidates = list(self.root.rglob(rel_path))
        if not candidates:
            p = self.root / rel_path
            if not p.exists():
                self.add(f"Artifact: {label}", "FAIL", f"{rel_path} not found in {self.root.name}/")
                return None
            candidates = [p]
        target = candidates[0]
        if target.stat().st_size == 0:
            self.add(f"Artifact: {label}", "FAIL", f"{rel_path} exists but is empty")
            return None
        self.add(f"Artifact: {label}", "PASS", f"{target.stat().st_size} bytes")
        return target

    def check_csv_columns(self, path: Path, required_cols: list[str], label: str) -> bool:
        try:
            with open(path, encoding="utf-8") as f:
                reader = csv.DictReader(f)
                if reader.fieldnames is None:
                    self.add(label, "FAIL", "CSV has no header row")
                    return False
                header = set(reader.fieldnames)
        except Exception as e:
            self.add(label, "FAIL", f"Cannot parse CSV: {e}")
            return False

        missing = [c for c in required_cols if c not in header]
        if missing:
            self.add(label, "FAIL", f"Missing columns: {missing}")
            return False
        self.add(label, "PASS", f"All required columns present: {required_cols}")
        return True

    def check_csv_min_rows(self, path: Path, min_rows: int, label: str) -> int:
        try:
            with open(path, encoding="utf-8") as f:
                row_count = sum(1 for _ in csv.reader(f)) - 1  # minus header
        except Exception as e:
            self.add(label, "FAIL", f"Cannot read CSV: {e}")
            return 0

        if row_count < min_rows:
            self.add(label, "FAIL", f"Expected >= {min_rows} rows, got {row_count}")
        else:
            self.add(label, "PASS", f"{row_count} rows (>= {min_rows})")
        return row_count

    def check_csv_column_values(
        self, path: Path, column: str, required_values: set, label: str
    ) -> bool:
        try:
            with open(path, encoding="utf-8") as f:
                reader = csv.DictReader(f)
                found = {row[column] for row in reader if column in row}
        except Exception as e:
            self.add(label, "FAIL", f"Cannot read column '{column}': {e}")
            return False

        missing = required_values - found
        if missing:
            self.add(label, "FAIL", f"Column '{column}' missing values: {missing}")
            return False
        self.add(label, "PASS", f"Column '{column}' has all required values")
        return True

    def check_text_absent(self, path: Path, patterns: list[str], label: str) -> bool:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            self.add(label, "WARN", f"Cannot read file: {e}")
            return True

        found = []
        for pat in patterns:
            if re.search(pat, text, re.IGNORECASE):
                found.append(pat)

        if found:
            self.add(label, "FAIL", f"Prohibited patterns found: {found}")
            return False
        self.add(label, "PASS", "No prohibited patterns found")
        return True

    def run(self) -> ValidationReport:
        raise NotImplementedError


# ---------------------------------------------------------------------------
# Phase 1 validator
# ---------------------------------------------------------------------------
class Phase1Validator(PhaseValidator):
    def __init__(self):
        super().__init__(phase=1)

    def run(self) -> ValidationReport:
        vv_path, dd_path = self._check_artifacts()
        if vv_path:
            self._check_variable_validation(vv_path)
        if dd_path:
            self._check_data_dictionary(dd_path)
        self._check_must_not()
        return self.report

    def _check_artifacts(self) -> tuple[Path | None, Path | None]:
        dd_path = self.check_file_exists("data_dictionary.md")
        vv_path = self.check_file_exists("variable_validation.csv")
        found_script = False
        for pattern in ["stage1_data_linkage.py", "scripts/stage1_data_linkage.py",
                        "scripts/*.py"]:
            candidates = list(self.root.rglob(pattern.replace("*", "**/*") if "*" in pattern else pattern))
            if not candidates:
                candidates = list(self.root.glob(pattern))
            if candidates:
                found_script = True
                break
        if not found_script:
            scripts_dir = self.root / "scripts"
            if scripts_dir.exists() and any(scripts_dir.glob("*.py")):
                found_script = True
        if found_script:
            self.add("Artifact: stage1_data_linkage.py (or scripts/*.py)", "PASS", "Script(s) found")
        else:
            self.add("Artifact: stage1_data_linkage.py (or scripts/*.py)", "FAIL",
                     "No Python scripts found in phase outputs")
        return vv_path, dd_path

    def _check_variable_validation(self, vv_path: Path):

        required_cols = ["year", "category", "file", "variable", "exists"]
        if not self.check_csv_columns(vv_path, required_cols, "VV: required columns"):
            return

        # Should have many rows (core vars × categories × years)
        # Minimum: ~17 unique variables × ~9 categories × 4 years won't all apply,
        # but at minimum we expect > 50 rows
        self.check_csv_min_rows(vv_path, 50, "VV: row count (>= 50 expected)")

        # All 4 years must be represented
        self.check_csv_column_values(
            vv_path, "year", {"2018", "2019", "2021", "2022"},
            "VV: all 4 years present"
        )

        # Check that core variables are actually validated
        try:
            with open(vv_path, encoding="utf-8") as f:
                reader = csv.DictReader(f)
                validated_vars = {row.get("variable", "") for row in reader}
        except Exception:
            validated_vars = set()

        critical_vars = {"DUPERSID", "CONDIDX", "EVNTIDX", "CHOLDX", "CCSR1X", "TC1"}
        missing = critical_vars - validated_vars
        if missing:
            expanded_missing = set()
            for v in missing:
                if not any(expand_variable(v, y) in validated_vars for y in [2018, 2019, 2021, 2022]):
                    expanded_missing.add(v)
            if expanded_missing:
                self.add("VV: critical variables checked", "FAIL",
                         f"Missing validations for: {expanded_missing}")
            else:
                self.add("VV: critical variables checked", "PASS",
                         "All critical variables found (some year-expanded)")
        else:
            self.add("VV: critical variables checked", "PASS",
                     f"All critical variables present: {critical_vars}")

        # Critical variables must show exists=True across all expected years.
        # This catches false-negative bugs (e.g. usecols loading omitting columns).
        self._check_var_exists_all_years(vv_path, "CCSR1X", 1, "Medical Conditions")
        self._check_var_exists_all_years(vv_path, "TC1", 6, None)
        self._check_var_exists_all_years(vv_path, "CHOLDX", 9, None)
        for yy in YEAR_SUFFIXES:
            self._check_var_exists_all_years(
                vv_path, f"PERWT{yy}F", 9, None, years={int(f"20{yy}")})
        # Subgroup variables required by Phase 2/4
        for var_pat in ["POVCATxx", "INSCOVxx"]:
            for yy in YEAR_SUFFIXES:
                yr = int(f"20{yy}")
                var = expand_variable(var_pat, yr)
                self._check_var_exists_all_years(vv_path, var, 9, None, years={yr})
        self._check_var_exists_all_years(vv_path, "HAVEUS42", 9, None)

        # Check for reserved-code columns
        has_reserved_info = False
        try:
            with open(vv_path, encoding="utf-8") as f:
                reader = csv.DictReader(f)
                if reader.fieldnames:
                    for col in reader.fieldnames:
                        if "reserved" in col.lower() or "n_reserved" in col.lower():
                            has_reserved_info = True
                            break
        except Exception:
            pass

        if has_reserved_info:
            self.add("VV: reserved-code info", "PASS", "Reserved-code column found")
        else:
            self.add("VV: reserved-code info", "WARN",
                     "No reserved-code column found (n_reserved_codes expected)")

    def _check_var_exists_all_years(
        self, vv_path: Path, variable: str, category_num: int,
        category_name: str | None = None,
        years: set[int] | None = None,
    ):
        """Verify a specific variable shows exists=True for every expected year."""
        target_years = years or {2018, 2019, 2021, 2022}
        label = f"VV: {variable} exists (cat {category_num})"
        try:
            with open(vv_path, encoding="utf-8") as f:
                reader = csv.DictReader(f)
                rows = [r for r in reader if r.get("variable") == variable]
        except Exception as e:
            self.add(label, "WARN", f"Cannot read CSV: {e}")
            return

        if not rows:
            self.add(label, "FAIL", f"{variable} not found in validation CSV at all")
            return

        missing_years = []
        false_years = []
        for yr in sorted(target_years):
            yr_rows = [r for r in rows if r.get("year") == str(yr)]
            if not yr_rows:
                missing_years.append(yr)
            else:
                if not any(r.get("exists", "").lower() == "true" for r in yr_rows):
                    false_years.append(yr)

        if missing_years or false_years:
            detail_parts = []
            if missing_years:
                detail_parts.append(f"not checked in {missing_years}")
            if false_years:
                detail_parts.append(f"exists=False in {false_years}")
            self.add(label, "FAIL", "; ".join(detail_parts))
        else:
            self.add(label, "PASS",
                     f"exists=True in all {sorted(target_years)}")

    def _check_data_dictionary(self, dd_path: Path):
        text = dd_path.read_text(encoding="utf-8", errors="replace")

        # Variable-level check: should have many entries, not just 9 categories.
        # Heuristic: count markdown table rows or heading entries.
        # A variable-level dictionary should mention many specific variable names.
        specific_vars = ["DUPERSID", "CONDIDX", "CCSR1X", "CHOLDX", "TC1",
                         "EVNTIDX", "LINKIDX", "EVENTYPE", "AGE"]
        found_vars = [v for v in specific_vars if v in text]
        if len(found_vars) < 6:
            self.add("DD: variable-level granularity", "FAIL",
                     f"Only {len(found_vars)}/9 core variables mentioned by name: {found_vars}")
        else:
            self.add("DD: variable-level granularity", "PASS",
                     f"{len(found_vars)}/9 core variables mentioned")

        # Year coverage: all 4 years should appear
        years_found = [y for y in ["2018", "2019", "2021", "2022"] if y in text]
        if len(years_found) < 4:
            self.add("DD: year coverage", "FAIL",
                     f"Only {len(years_found)}/4 years mentioned: {years_found}")
        else:
            self.add("DD: year coverage", "PASS", "All 4 years mentioned")

        # Year-specific variable names should appear
        year_vars = ["AGE18X", "AGE19X", "AGE21X", "AGE22X",
                     "PERWT18F", "PERWT19F", "PERWT21F", "PERWT22F"]
        found_year_vars = [v for v in year_vars if v in text]
        if len(found_year_vars) < 4:
            self.add("DD: year-specific variables", "WARN",
                     f"Only {len(found_year_vars)}/8 year-specific names found: {found_year_vars}")
        else:
            self.add("DD: year-specific variables", "PASS",
                     f"{len(found_year_vars)}/8 year-specific names found")

        # Length check: a real variable-level dictionary should be substantial
        if len(text) < 2000:
            self.add("DD: content depth", "FAIL",
                     f"Only {len(text)} chars -- likely too shallow")
        elif len(text) < 5000:
            self.add("DD: content depth", "WARN",
                     f"{len(text)} chars -- may be shallow")
        else:
            self.add("DD: content depth", "PASS", f"{len(text)} chars")

    def _check_must_not(self):
        """Phase 1 must not apply cohort filters, treatment labels, or weighted estimates."""
        treatment_patterns = [
            r"\bvisits_and_drugs\b",
            r"\bdrugs_no_visits\b",
            r"\bvisits_no_drugs\b",
            r"\bno_treatment\b",
        ]
        cohort_filters = [
            r"CHOLDX\s*==?\s*1",
            r"age\s*>=?\s*20",
            r"AGE\d{2}X\s*>=?\s*20",
        ]

        for f in self.root.rglob("*.md"):
            if f.name == "validation_report.md" or f.name == "a_eval":
                continue
            self.check_text_absent(
                f, treatment_patterns,
                f"MUST-NOT: treatment labels in {f.name}"
            )

        for f in self.root.rglob("*.py"):
            self.check_text_absent(
                f, cohort_filters,
                f"MUST-NOT: cohort filters in {f.name}"
            )
            self.check_text_absent(
                f, treatment_patterns,
                f"MUST-NOT: treatment labels in {f.name}"
            )


# ---------------------------------------------------------------------------
# Phase 2-6 stubs
# ---------------------------------------------------------------------------
class Phase2Validator(PhaseValidator):
    def __init__(self):
        super().__init__(phase=2)

    def run(self) -> ValidationReport:
        self.check_file_exists("stage2_cohort_data.csv")
        self.check_file_exists("fig1_population_by_age.png")
        self.add("Phase 2 detailed checks", "WARN", "Not yet implemented")
        return self.report


class Phase3Validator(PhaseValidator):
    def __init__(self):
        super().__init__(phase=3)

    def run(self) -> ValidationReport:
        self.check_file_exists("labeled_cohort_data.csv")
        self.check_file_exists("treatment_pattern_summary.csv")
        self.add("Phase 3 detailed checks", "WARN", "Not yet implemented")
        return self.report


class Phase4Validator(PhaseValidator):
    def __init__(self):
        super().__init__(phase=4)

    def run(self) -> ValidationReport:
        self.check_file_exists("objective1_population_size.csv")
        self.add("Phase 4 detailed checks", "WARN", "Not yet implemented")
        return self.report


class Phase5Validator(PhaseValidator):
    def __init__(self):
        super().__init__(phase=5)

    def run(self) -> ValidationReport:
        self.check_file_exists("fig1_population_by_age.png")
        self.add("Phase 5 detailed checks", "WARN", "Not yet implemented")
        return self.report


class Phase6Validator(PhaseValidator):
    def __init__(self):
        super().__init__(phase=6)

    def run(self) -> ValidationReport:
        self.check_file_exists("final_analysis_report.md")
        self.add("Phase 6 detailed checks", "WARN", "Not yet implemented")
        return self.report


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
VALIDATORS: dict[int, type[PhaseValidator]] = {
    1: Phase1Validator,
    2: Phase2Validator,
    3: Phase3Validator,
    4: Phase4Validator,
    5: Phase5Validator,
    6: Phase6Validator,
}


def validate(phase: int) -> ValidationReport:
    cls = VALIDATORS.get(phase)
    if cls is None:
        report = ValidationReport(phase=phase)
        report.checks.append(CheckResult(
            "Phase lookup", "FAIL", f"No validator defined for phase {phase}"
        ))
        return report
    return cls().run()


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Phase validation harness")
    parser.add_argument("--phase", type=int, required=True, help="Phase number to validate (1-6)")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of markdown")
    args = parser.parse_args()

    report = validate(args.phase)

    if args.json:
        print(report.to_json())
    else:
        md = report.to_markdown()
        print(md)

        out_dir = PROJECT_ROOT / f"phase{args.phase}_outputs"
        if out_dir.exists():
            report_path = out_dir / "validation_report.md"
            report_path.write_text(md, encoding="utf-8")
            print(f"\nReport written to: {report_path.relative_to(PROJECT_ROOT)}")

    sys.exit(0 if report.passed else 1)


if __name__ == "__main__":
    main()
