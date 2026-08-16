#!/usr/bin/env python3
"""Run the four thesis notebooks sequentially inside this repository."""

from __future__ import annotations

import argparse
import importlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
NOTEBOOK_DIR = ROOT / "notebooks"
NOTEBOOKS = (
    "01_raw_data_scenario_pipeline.ipynb",
    "02_analysis_foundation_pipeline.ipynb",
    "03_statewide_and_community_outputs.ipynb",
    "04_case_study_community_packages.ipynb",
)
REQUIRED_IMPORTS = (
    "numpy", "pandas", "geopandas", "pyogrio", "shapely",
    "matplotlib", "openpyxl", "PIL", "IPython",
)


def code_cells(path: Path) -> list[str]:
    notebook = json.loads(path.read_text(encoding="utf-8"))
    cells = [
        "".join(cell.get("source", []))
        for cell in notebook.get("cells", [])
        if cell.get("cell_type") == "code"
    ]
    if not cells:
        raise RuntimeError(f"Notebook contains no code cells: {path}")
    return cells


def validate_environment() -> None:
    if sys.version_info < (3, 11):
        raise RuntimeError("Python 3.11 or newer is required; Python 3.13.7 was validated.")
    missing = []
    for name in REQUIRED_IMPORTS:
        try:
            importlib.import_module(name)
        except ModuleNotFoundError:
            missing.append(name)
    if missing:
        raise RuntimeError("Missing required packages: " + ", ".join(missing))


def validate_notebook(path: Path) -> bool:
    cells = code_cells(path)
    for number, source in enumerate(cells, start=1):
        compile(source, f"{path.name}:code-cell-{number}", "exec")
    match = re.search(
        r"^USE_ALTERNATE_OUTPUT_ROOT\s*=\s*(False|True)\s*$",
        cells[0],
        re.MULTILINE,
    )
    if not match:
        raise RuntimeError(f"Notebook output route is not explicitly configured: {path.name}")
    return match.group(1) == "True"


def execute_notebook(path: Path) -> None:
    namespace = {"__name__": "__main__", "__file__": str(path), "__package__": None}
    cells = code_cells(path)
    for number, source in enumerate(cells, start=1):
        if source.strip():
            print(f"[{path.name}] code cell {number}/{len(cells)}", flush=True)
            exec(compile(source, f"{path.name}:code-cell-{number}", "exec"), namespace, namespace)


def run_child(path: Path, environment: dict[str, str]) -> None:
    started = time.monotonic()
    subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), "--execute-notebook", str(path)],
        cwd=ROOT,
        env=environment,
        check=True,
    )
    print(f"Completed {path.name} in {(time.monotonic() - started) / 60:.1f} minutes.")


def pointer(path: Path) -> Path:
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) != 1 or not lines[0].strip():
        raise RuntimeError(f"Invalid run pointer: {path}")
    target = Path(lines[0]).resolve()
    if not target.is_dir() or not target.name.startswith("run_timestamp_"):
        raise RuntimeError(f"Invalid run directory: {target}")
    return target


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--execute-notebook", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    validate_environment()
    if args.execute_notebook:
        execute_notebook(args.execute_notebook.resolve())
        return
    paths = tuple(NOTEBOOK_DIR / name for name in NOTEBOOKS)
    output_modes = []
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(path)
        output_modes.append(validate_notebook(path))
    if len(set(output_modes)) != 1:
        raise RuntimeError(
            "USE_ALTERNATE_OUTPUT_ROOT must have the same True/False value "
            "in all four notebooks."
        )
    use_alternate_output_root = output_modes[0]
    default_output_root = ROOT / "outputs"
    alternate_output_root = Path(
        os.environ.get("THESIS_ALTERNATE_OUTPUT_ROOT", ROOT / "alternate_outputs")
    ).expanduser().resolve()
    active_output_root = (
        alternate_output_root if use_alternate_output_root else default_output_root
    )
    required_input = ROOT / "data/processed/sites_by_community_combined_layer.csv"
    if not args.dry_run and not required_input.is_file():
        raise FileNotFoundError(
            f"Required derived input is absent: {required_input}. See data/README.md."
        )
    print("Preflight checks passed. Notebook order:")
    for path in paths:
        print(f"  - {path.name}")
    print(f"Output route: {'alternate' if use_alternate_output_root else 'default'}")
    print(f"Output root: {active_output_root}")
    if args.dry_run:
        print("Dry run complete; no analysis was executed.")
        return
    environment = os.environ.copy()
    environment.update({
        "MPLBACKEND": "Agg",
        "PYTHONUNBUFFERED": "1",
        "THESIS_REPOSITORY_ROOT": str(ROOT),
        "THESIS_PUBLISH_QGIS_LIVE": "NO",
        "THESIS_SCRIPT_01_NOTEBOOK": str(paths[0]),
    })
    run_child(paths[0], environment)
    run_01 = pointer(
        active_output_root / "01_raw_data_scenario/latest_successful_script01_run.txt"
    )
    environment["THESIS_RAW_RUN_DIR"] = str(run_01)
    run_child(paths[1], environment)
    run_02 = pointer(
        active_output_root / "02_analysis_foundation/latest_successful_script02_run.txt"
    )
    environment["THESIS_ANALYSIS_RUN_DIR"] = str(run_02)
    environment["THESIS_SCRIPT_02_RUN_DIR"] = str(run_02)
    run_child(paths[2], environment)
    run_child(paths[3], environment)
    print("Pipeline completed successfully.")


if __name__ == "__main__":
    main()
