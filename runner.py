#!/usr/bin/env python3
"""
RWEAgent Runner -- drives Qwen-Coder-Plus through the skill-governed
MEPS analysis pipeline.

Usage:
    python runner.py                              # interactive chat
    python runner.py --phase 1 --task "Run Phase 1"  # phase-aware single task
    python runner.py --phase 2                     # phase 2 with dependency check
    python runner.py --task "Run Phase 1"          # phaseless single task (legacy)
    python runner.py --log run.log                 # stream + log to file
"""

import argparse
import datetime
import json
import os
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

from openai import OpenAI

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent
SKILLS_INDEX = PROJECT_ROOT / "src" / "skills_index.md"
LLM_CONFIG = PROJECT_ROOT / "llm.json"
WORKSPACE = PROJECT_ROOT  # sandbox root for file ops

# ---------------------------------------------------------------------------
# Phase configuration
# ---------------------------------------------------------------------------
PHASE_PREREQUISITES = {
    1: [],
    2: [1],
    3: [2],
    4: [3],
    5: [4],
    6: [5],
}

PHASE_EXPECTED_OUTPUTS = {
    1: ["data_dictionary.md", "variable_validation.csv", "stage1_data_linkage.py"],
    2: ["stage2_cohort_data.csv", "fig1_population_by_age.png", "stage2_cohort_construction.py"],
    3: ["labeled_cohort_data.csv", "treatment_pattern_summary.csv", "stage3_treatment_labeling.py"],
    4: ["objective1_population_size.csv", "stage4_study_objectives.py"],
    5: ["fig1_population_by_age.png", "stage5_visualization.py"],
    6: ["final_analysis_report.md"],
}

PHASE_DESCRIPTIONS = {
    1: "Data Linkage & Data Dictionary",
    2: "Cohort Construction & Definition",
    3: "Treatment Pattern Labeling & Weighted Stats",
    4: "Study Objectives",
    5: "Visualization & Final Reporting",
    6: "Findings Generation & Final Synthesis",
}

# ---------------------------------------------------------------------------
# Phase output helpers
# ---------------------------------------------------------------------------

def phase_output_root(phase: int) -> Path:
    return PROJECT_ROOT / f"phase{phase}_outputs"


def phase_scripts_dir(phase: int) -> Path:
    return phase_output_root(phase) / "scripts"


def phase_data_dir(phase: int) -> Path:
    return phase_output_root(phase) / "data"


def phase_figures_dir(phase: int) -> Path:
    return phase_output_root(phase) / "figures"


def ensure_phase_dirs(phase: int) -> None:
    for d in [phase_scripts_dir(phase), phase_data_dir(phase), phase_figures_dir(phase)]:
        d.mkdir(parents=True, exist_ok=True)


def scan_completed_phases() -> dict[int, dict]:
    """Return {phase_num: {root, files}} for every phase that has outputs."""
    result = {}
    for p in sorted(PHASE_PREREQUISITES.keys()):
        root = phase_output_root(p)
        if root.exists() and any(root.rglob("*")):
            files = [str(f.relative_to(root)) for f in sorted(root.rglob("*")) if f.is_file()]
            result[p] = {"root": str(root.relative_to(PROJECT_ROOT)), "files": files}
    return result


def check_prerequisites(phase: int) -> tuple[bool, str]:
    """Check whether all prerequisite phases have outputs. Returns (ok, message)."""
    missing = []
    for prereq in PHASE_PREREQUISITES.get(phase, []):
        root = phase_output_root(prereq)
        if not root.exists() or not any(root.rglob("*")):
            missing.append(prereq)
    if missing:
        names = ", ".join(f"Phase {m} ({PHASE_DESCRIPTIONS.get(m, '?')})" for m in missing)
        return False, f"Cannot run Phase {phase}: missing prerequisite outputs from {names}."
    return True, ""


# ---------------------------------------------------------------------------
# Tool definitions (OpenAI function-calling schema)
# ---------------------------------------------------------------------------
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "run_python",
            "description": (
                "Execute a Python code snippet. The code runs in a subprocess "
                "with cwd set to the project root. Returns stdout and stderr. "
                "Use this for data loading, analysis, plotting, and any computation."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "Python source code to execute.",
                    }
                },
                "required": ["code"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": (
                "Read the contents of a file. Path is relative to the project root."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Relative path from project root.",
                    }
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": (
                "Write content to a file. Creates parent directories if needed. "
                "Path is relative to the project root."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Relative path from project root.",
                    },
                    "content": {
                        "type": "string",
                        "description": "File content to write.",
                    },
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": (
                "List files and directories at a given path. "
                "Path is relative to the project root."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Relative directory path from project root. Use '.' for root.",
                    }
                },
                "required": ["path"],
            },
        },
    },
]

# ---------------------------------------------------------------------------
# Tool implementations
# ---------------------------------------------------------------------------

def _resolve(rel_path: str) -> Path:
    """Resolve a relative path against the project root, with basic sandboxing."""
    target = (WORKSPACE / rel_path).resolve()
    if not str(target).startswith(str(WORKSPACE)):
        raise ValueError(f"Path escapes project root: {rel_path}")
    return target


_ACTIVE_PHASE: int | None = None
_SCRIPT_COUNTER: int = 0


def tool_run_python(code: str) -> str:
    global _SCRIPT_COUNTER

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", dir=WORKSPACE, delete=False
    ) as f:
        f.write(code)
        tmp_path = f.name
    try:
        result = subprocess.run(
            [sys.executable, tmp_path],
            cwd=str(WORKSPACE),
            capture_output=True,
            text=True,
            timeout=300,
        )
        out = ""
        if result.stdout:
            out += result.stdout
        if result.stderr:
            out += "\n[STDERR]\n" + result.stderr
        if result.returncode != 0:
            out += f"\n[exit code {result.returncode}]"

        if _ACTIVE_PHASE is not None:
            _SCRIPT_COUNTER += 1
            scripts_dir = phase_scripts_dir(_ACTIVE_PHASE)
            scripts_dir.mkdir(parents=True, exist_ok=True)
            saved = scripts_dir / f"step_{_SCRIPT_COUNTER:03d}.py"
            saved.write_text(code, encoding="utf-8")
            out += f"\n[script saved to {saved.relative_to(PROJECT_ROOT)}]"

        return out.strip() or "(no output)"
    except subprocess.TimeoutExpired:
        return "[ERROR] Execution timed out after 300 seconds."
    finally:
        os.unlink(tmp_path)


def tool_read_file(path: str) -> str:
    target = _resolve(path)
    if not target.exists():
        return f"[ERROR] File not found: {path}"
    if not target.is_file():
        return f"[ERROR] Not a file: {path}"
    try:
        return target.read_text(encoding="utf-8", errors="replace")[:200_000]
    except Exception as e:
        return f"[ERROR] {e}"


def tool_write_file(path: str, content: str) -> str:
    if _ACTIVE_PHASE is not None:
        p = Path(path)
        if not str(p).startswith(f"phase{_ACTIVE_PHASE}_outputs"):
            suffix = p.suffix.lower()
            if suffix in (".csv", ".parquet", ".json", ".xlsx"):
                dest = phase_data_dir(_ACTIVE_PHASE) / p.name
            elif suffix in (".png", ".jpg", ".svg", ".pdf"):
                dest = phase_figures_dir(_ACTIVE_PHASE) / p.name
            elif suffix == ".py":
                dest = phase_scripts_dir(_ACTIVE_PHASE) / p.name
            else:
                dest = phase_output_root(_ACTIVE_PHASE) / p.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
            return f"Wrote {len(content)} bytes to {dest.relative_to(PROJECT_ROOT)} (routed to phase {_ACTIVE_PHASE} outputs)"
    target = _resolve(path)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return f"Wrote {len(content)} bytes to {path}"
    except Exception as e:
        return f"[ERROR] {e}"


def tool_list_directory(path: str) -> str:
    target = _resolve(path)
    if not target.exists():
        return f"[ERROR] Directory not found: {path}"
    if not target.is_dir():
        return f"[ERROR] Not a directory: {path}"
    entries = sorted(target.iterdir())
    lines = []
    for e in entries[:200]:
        prefix = "d " if e.is_dir() else "f "
        lines.append(prefix + e.name)
    if len(entries) > 200:
        lines.append(f"... and {len(entries) - 200} more")
    return "\n".join(lines) or "(empty directory)"


TOOL_DISPATCH = {
    "run_python": lambda args: tool_run_python(args["code"]),
    "read_file": lambda args: tool_read_file(args["path"]),
    "write_file": lambda args: tool_write_file(args["path"], args["content"]),
    "list_directory": lambda args: tool_list_directory(args["path"]),
}

# ---------------------------------------------------------------------------
# Skill loading
# ---------------------------------------------------------------------------

def load_skills() -> str:
    """Load the skills index and all main SKILL.md files into a system prompt."""
    parts = []

    if SKILLS_INDEX.exists():
        parts.append("# Skills Index\n" + SKILLS_INDEX.read_text())

    mc = PROJECT_ROOT / "src" / "method_contract" / "SKILL.md"
    if mc.exists():
        parts.append("# Skill: method_contract\n" + mc.read_text())

    skills_dir = PROJECT_ROOT / "src" / "skills"
    if skills_dir.exists():
        for skill_dir in sorted(skills_dir.iterdir()):
            skill_file = skill_dir / "SKILL.md"
            if skill_file.exists():
                parts.append(f"# Skill: {skill_dir.name}\n" + skill_file.read_text())

    return "\n\n---\n\n".join(parts)


def build_system_prompt(phase: int | None = None) -> str:
    skills_text = load_skills()

    phase_context = ""
    if phase is not None:
        desc = PHASE_DESCRIPTIONS.get(phase, "Unknown")
        out_root = phase_output_root(phase).relative_to(PROJECT_ROOT)
        phase_context += f"""
    ## Active Phase
    You are running **Phase {phase} -- {desc}**.
    - All scripts are auto-saved to `{out_root}/scripts/`.
    - Write data outputs (CSV, Parquet) to `{out_root}/data/`.
    - Write figures (PNG, SVG) to `{out_root}/figures/`.
    - Write other artifacts (markdown, reports) to `{out_root}/`.
    - The write_file tool auto-routes outputs to the phase directory.
    """

        completed = scan_completed_phases()
        if completed:
            phase_context += "\n    ## Upstream Phase Outputs\n"
            phase_context += "    The following earlier phases have been completed. "
            phase_context += "Read their outputs when needed -- do not regenerate them.\n\n"
            for p_num, info in completed.items():
                if p_num >= phase:
                    continue
                p_desc = PHASE_DESCRIPTIONS.get(p_num, "?")
                phase_context += f"    ### Phase {p_num} -- {p_desc}\n"
                phase_context += f"    Root: `{info['root']}/`\n"
                phase_context += f"    Files:\n"
                for f in info["files"][:30]:
                    phase_context += f"      - `{info['root']}/{f}`\n"
                phase_context += "\n"
        else:
            if phase > 1:
                phase_context += "\n    ## WARNING: No upstream phase outputs found.\n"

    return textwrap.dedent(f"""\
    You are the RWEAgent, a research assistant for the MEPS high cholesterol
    treatment patterns study. You have tools to run Python code, read/write
    files, and list directories.

    ## Project Root
    All file paths are relative to: {WORKSPACE}
    {phase_context}
    ## Your Skills
    The following methodology skills govern your work. Read and follow them.
    When skills conflict with any other instruction, the skills win.

    {skills_text}

    ## Working Rules
    - Always read the relevant schema.txt before loading any .xlsx file.
    - Use pandas with usecols to avoid loading unnecessary columns.
    - Replace MEPS reserved codes (-1, -7, -8, -10, -15) with NaN after loading.
    - Use PERWTxxF weights from Full-Year Consolidated files only.
    - Annualize all weighted estimates (divide by 2 for pooled windows).
    - Save outputs to the appropriate phase directory.
    - When you finish a task, summarize what was produced and any issues found.

    ## Canonical Scripts
    Some phases have a pre-built canonical script in the skill layer. When one
    exists, you MUST execute it via `run_python` instead of writing your own
    data-loading code. The canonical script is tested and validated; rewriting
    it will break the validation harness.

    Phase 1 canonical script: `src/skills/meps_schema_linkage/stage1_data_linkage.py`
    Execute it like this (via `run_python`):
    ```
    import subprocess, sys
    result = subprocess.run(
        [sys.executable, "src/skills/meps_schema_linkage/stage1_data_linkage.py"],
        capture_output=True, text=True
    )
    print(result.stdout)
    if result.stderr:
        print(result.stderr)
    ```
    This script produces `phase1_outputs/data/variable_validation.csv` and
    `phase1_outputs/data_dictionary.md`. After running it, you should read
    the outputs and summarize what was produced. Do NOT write your own
    variable validation or data dictionary generation code.

    ## Automated Validation
    After you finish, your outputs will be checked by an automated harness.
    The harness verifies:
    1. All required artifact files exist and are non-empty.
    2. Data artifacts (CSV, markdown) have the expected structure -- e.g.,
       `variable_validation.csv` must have columns: year, category, file,
       variable, exists, dtype, n_reserved_codes, pct_missing.
    3. `data_dictionary.md` must be **variable-level** (one entry per variable,
       not one row per category). It must cover all 4 study years.
    4. Every core variable listed in constraints.md §5 is validated in every
       category/year where it belongs.
    5. MUST-NOT constraints are enforced (no cohort filters, no treatment
       labels, no weighted estimates in phases that prohibit them).
    Produce artifacts that satisfy these checks. Use run_python to actually
    load and inspect data -- do not write documentation from memory alone.
    """)

# ---------------------------------------------------------------------------
# Conversation loop
# ---------------------------------------------------------------------------

def _emit(text: str, log_file=None) -> None:
    sys.stdout.write(text)
    sys.stdout.flush()
    if log_file:
        log_file.write(text)
        log_file.flush()


def run_agent(client: OpenAI, model: str, messages: list, log_file=None) -> str:
    """Run the agent loop with streaming output. Handles tool calls until a final text response."""
    while True:
        stream = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS,
            temperature=0.7,
            top_p=0.8,
            max_tokens=16384,
            stream=True,
        )

        collected_content = ""
        collected_tool_calls: dict[int, dict] = {}

        for chunk in stream:
            delta = chunk.choices[0].delta if chunk.choices else None
            if delta is None:
                continue

            if delta.content:
                _emit(delta.content, log_file)
                collected_content += delta.content

            if delta.tool_calls:
                for tc_delta in delta.tool_calls:
                    idx = tc_delta.index
                    if idx not in collected_tool_calls:
                        collected_tool_calls[idx] = {
                            "id": "",
                            "function": {"name": "", "arguments": ""},
                        }
                    entry = collected_tool_calls[idx]
                    if tc_delta.id:
                        entry["id"] = tc_delta.id
                    if tc_delta.function:
                        if tc_delta.function.name:
                            entry["function"]["name"] += tc_delta.function.name
                        if tc_delta.function.arguments:
                            entry["function"]["arguments"] += tc_delta.function.arguments

        if collected_tool_calls:
            tool_calls_list = []
            for idx in sorted(collected_tool_calls):
                entry = collected_tool_calls[idx]
                tool_calls_list.append({
                    "id": entry["id"],
                    "type": "function",
                    "function": entry["function"],
                })

            messages.append({
                "role": "assistant",
                "content": collected_content or None,
                "tool_calls": tool_calls_list,
            })

            for tc in tool_calls_list:
                fn_name = tc["function"]["name"]
                try:
                    fn_args = json.loads(tc["function"]["arguments"])
                except json.JSONDecodeError:
                    fn_args = {}

                summary = _summarize_args(fn_name, fn_args)
                _emit(f"\n  [tool] {fn_name}({summary})\n", log_file)

                handler = TOOL_DISPATCH.get(fn_name)
                if handler:
                    result = handler(fn_args)
                else:
                    result = f"[ERROR] Unknown tool: {fn_name}"

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": result[:100_000],
                })
        else:
            if collected_content:
                _emit("\n", log_file)
            messages.append({
                "role": "assistant",
                "content": collected_content or "",
            })
            return collected_content or ""


def _summarize_args(fn_name: str, args: dict) -> str:
    """Short summary of tool args for the console log."""
    if fn_name == "run_python":
        code = args.get("code", "")
        first_line = code.split("\n")[0][:80]
        return f"{first_line}..."
    if fn_name == "read_file":
        return args.get("path", "")
    if fn_name == "write_file":
        return f"{args.get('path', '')} ({len(args.get('content', ''))} bytes)"
    if fn_name == "list_directory":
        return args.get("path", "")
    return str(args)[:80]

# ---------------------------------------------------------------------------
# Post-phase harness
# ---------------------------------------------------------------------------

def _run_harness(phase: int, strict: bool = False, log_file=None) -> bool:
    """Run the validation harness for the given phase. Returns True if passed."""
    try:
        from harness import validate
    except ImportError:
        msg = "[harness] harness.py not found -- skipping validation.\n"
        _emit(msg, log_file)
        return True

    _emit(f"\n{'='*60}\n", log_file)
    _emit(f"[harness] Validating Phase {phase} outputs...\n", log_file)

    report = validate(phase)
    report_path = phase_output_root(phase) / "validation_report.md"
    report_path.write_text(report.to_markdown(), encoding="utf-8")

    summary = report.summary_line()
    _emit(f"[harness] {summary}\n", log_file)
    _emit(f"[harness] Full report: {report_path.relative_to(PROJECT_ROOT)}\n", log_file)
    _emit(f"{'='*60}\n", log_file)

    if strict and not report.passed:
        _emit("[harness] STRICT mode: validation failed, exiting.\n", log_file)
        sys.exit(1)

    return report.passed


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    global _ACTIVE_PHASE, _SCRIPT_COUNTER

    parser = argparse.ArgumentParser(description="RWEAgent Runner")
    parser.add_argument("--task", type=str, help="Single task to execute")
    parser.add_argument("--task-file", type=str, help="Read task from a file")
    parser.add_argument("--phase", type=int, default=None,
                        help="Active phase number (1-6). Enables output routing and dependency checks.")
    parser.add_argument("--log", type=str, default=None,
                        help="Path to log file. All output is teed to this file.")
    parser.add_argument("--strict", action="store_true",
                        help="Run post-phase harness validation and exit non-zero on failure.")
    parser.add_argument("--config", type=str, default=str(LLM_CONFIG),
                        help="Path to llm.json config")
    args = parser.parse_args()

    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Error: config not found at {config_path}", file=sys.stderr)
        sys.exit(1)

    config = json.loads(config_path.read_text())
    client = OpenAI(
        api_key=config["api_key"],
        base_url=config["base_url"],
    )
    model = config["model"]

    log_file = None
    if args.log:
        log_file = open(args.log, "a", encoding="utf-8")
        log_file.write(f"\n{'='*60}\n")
        log_file.write(f"Session started: {datetime.datetime.now().isoformat()}\n")
        log_file.write(f"Phase: {args.phase}\n")
        log_file.write(f"{'='*60}\n\n")

    if args.phase is not None:
        _ACTIVE_PHASE = args.phase
        _SCRIPT_COUNTER = 0

        ok, err_msg = check_prerequisites(args.phase)
        if not ok:
            print(f"[ABORT] {err_msg}", file=sys.stderr)
            if log_file:
                log_file.write(f"[ABORT] {err_msg}\n")
                log_file.close()
            sys.exit(1)

        ensure_phase_dirs(args.phase)
        desc = PHASE_DESCRIPTIONS.get(args.phase, "Unknown")
        print(f"Phase {args.phase} -- {desc}")
        print(f"Outputs: {phase_output_root(args.phase).relative_to(PROJECT_ROOT)}/")

        completed = scan_completed_phases()
        if completed:
            upstream = [p for p in completed if p < args.phase]
            if upstream:
                print(f"Upstream phases available: {', '.join(str(p) for p in upstream)}")

    system_prompt = build_system_prompt(phase=args.phase)
    messages = [{"role": "system", "content": system_prompt}]

    print(f"RWEAgent Runner | model: {model}")
    print(f"Project root: {WORKSPACE}")
    if args.log:
        print(f"Logging to: {args.log}")
    print("Type 'quit' or 'exit' to stop.\n")

    if args.task_file:
        task_text = Path(args.task_file).read_text().strip()
        args.task = task_text

    if args.phase and not args.task:
        desc = PHASE_DESCRIPTIONS.get(args.phase, "")
        args.task = f"Execute Phase {args.phase}: {desc}. Follow all skill rules."

    if args.task:
        _emit(f"[task] {args.task}\n\n", log_file)
        messages.append({"role": "user", "content": args.task})
        run_agent(client, model, messages, log_file=log_file)

        if args.phase is not None:
            _run_harness(args.phase, strict=args.strict, log_file=log_file)

        if log_file:
            log_file.close()
        return

    while True:
        try:
            user_input = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit"):
            print("Bye.")
            break

        _emit(f"\nagent> ", log_file)
        messages.append({"role": "user", "content": user_input})
        run_agent(client, model, messages, log_file=log_file)
        _emit("\n", log_file)

    if log_file:
        log_file.close()


if __name__ == "__main__":
    main()
