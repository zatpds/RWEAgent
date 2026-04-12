import subprocess, sys
result = subprocess.run(
    [sys.executable, "src/skills/meps_schema_linkage/stage1_data_linkage.py"],
    capture_output=True, text=True
)
print(result.stdout)
if result.stderr:
    print(result.stderr)