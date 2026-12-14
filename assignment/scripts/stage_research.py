"""Stage exact historical test sources for the pinned research context."""

import argparse
import json
from pathlib import Path
from shutil import copytree

from src.data.audit import sha256
from src.models import ml

ROOT = Path(__file__).resolve().parents[1]
CONTEXT = "reports/task207-closure/context-v2.json"
SNAPSHOTS = "reports/research-source-snapshot"
PDF = "EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf"


def stage_research(root, destination, *, phase="serving"):
    """Prepare a separate research workspace with historical test source bytes."""
    root, destination = Path(root).resolve(), Path(destination).resolve()
    if destination.is_relative_to(root):
        raise ValueError("Stage the research workspace outside the checked-out assignment")
    context = json.loads((root / CONTEXT).read_text())
    serving_pins = json.loads((root / "reports/task301-checks/protected-before.json").read_text())
    pins = serving_pins | context["scientific_pins"] | context["execution_source_hashes"]
    originals = {}
    for snapshot in (root / SNAPSHOTS).glob("test_*.py.blob"):
        relative = f"tests/{snapshot.name.removesuffix('.blob')}"
        expected = pins.get(relative)
        if not expected or sha256(snapshot) != expected:
            raise ValueError(f"Historical test source does not match its pinned hash: {relative}")
        originals[relative] = snapshot.read_bytes()

    decisions = root / SNAPSHOTS / "decisions.md"
    if sha256(decisions) != context["authorized_governance_hashes"]["specs/decisions.md"]:
        raise ValueError("Historical decisions do not match the authorized research context")
    originals["specs/decisions.md"] = decisions.read_bytes()

    if phase == "ml":
        ml_pins = ml.protected_pins(root)
        metadata_sources = {
            "reports/calibration-feasibility.md": context["freeze_snapshots"]["reports/calibration-feasibility.md"]["path"],
            "specs/plan.md": "reports/backtest-source-snapshot/plan.md",
            "specs/spec.md": "reports/backtest-source-snapshot/spec.md",
        }
        for relative, path in metadata_sources.items():
            payload = root / path
            if sha256(payload) != ml_pins[relative]:
                raise ValueError(f"Historical ML metadata does not match its pinned hash: {relative}")
            originals[relative] = payload.read_bytes()

    def excludes(directory, names):
        omitted = {name for name in names if name.startswith(".venv") or name in {
            "__pycache__", ".pytest_cache", ".ipynb_checkpoints",
        }}
        if Path(directory) == root:
            omitted.update({"archive", PDF, "build"})
        return omitted

    copytree(root, destination, ignore=excludes)
    for relative, original in originals.items():
        (destination / relative).write_bytes(original)
    for name in ("archive", PDF):
        if (root / name).exists():
            (destination / name).symlink_to(root / name)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--phase", choices=("serving", "ml"), default="serving")
    args = parser.parse_args()
    print(stage_research(ROOT, args.output_root, phase=args.phase))


if __name__ == "__main__":
    main()
