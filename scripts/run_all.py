"""Run the whole workflow, one step at a time, from a fresh clone.

    python scripts/run_all.py

Each step is its own script. If a step fails, the workflow stops.
"""
import hashlib
import subprocess
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Steps in order: acquisition -> quality assessment -> cleaning -> integration -> analysis.
STEPS = [
    ("Download raw data from Box and check SHA-256", "scripts/download_data.py"),
    ("Data quality assessment (read-only report)", "scripts/Data quality Assessment.py"),
    ("Clean the three datasets", "scripts/clean_data.py"),
    ("Integrate crashes, people, and weather", "scripts/integrate_data.py"),
]

# Analysis: every scripts/analyze_q*.py runs in name order (analyze_q1.py,
# analyze_q2.py, ...), so a new research-question script joins the workflow
# just by being added to the scripts folder.
for path in sorted((PROJECT_ROOT / "scripts").glob("analyze_q*.py")):
    question = path.stem.removeprefix("analyze_").split("_")[0].upper()  # "q0_quality" -> "Q0"
    title = "Post-integration quality assessment" if question == "Q0" else f"Analysis {question}"
    STEPS.append((title, f"scripts/{path.name}"))

RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_HASHES = RESULTS_DIR / "results_sha256.txt"


def write_results_hashes():
    """Record the SHA-256 of every results CSV so a rerun can be compared with ours."""
    if not RESULTS_DIR.exists():
        return
    lines = []
    for path in sorted(RESULTS_DIR.glob("*.csv")):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f"{digest}  results/{path.name}\n")
    with open(RESULTS_HASHES, "w", encoding="utf-8", newline="\n") as file:
        file.writelines(lines)
    print(f"Saved results/{RESULTS_HASHES.name} ({len(lines)} files)")


def main():
    start_all = time.time()
    for number, (title, script) in enumerate(STEPS, start=1):
        print(f"\n=== Step {number}/{len(STEPS)}: {title} ({script}) ===", flush=True)
        start = time.time()
        # sys.executable is the same Python that runs this file.
        result = subprocess.run([sys.executable, str(PROJECT_ROOT / script)], cwd=PROJECT_ROOT)
        if result.returncode != 0:
            sys.exit(f"Step {number} failed: {script}. The workflow stopped.")
        print(f"--- Step {number} finished in {time.time() - start:.1f} s", flush=True)
    write_results_hashes()
    print(f"\nAll steps finished in {time.time() - start_all:.1f} s.")


if __name__ == "__main__":
    main()
