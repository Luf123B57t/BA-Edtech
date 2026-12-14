"""Reproduce the pre-final baseline or ETS report with its exact archived plan."""

import argparse
import json
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from src.evaluation import splits
from src.features import build as features
from src.models import baselines, classical

ROOT = Path(__file__).resolve().parents[1]
PLAN = "specs/plan.md"
HISTORICAL_PLAN = "reports/backtest-source-snapshot/plan.md"
MODEL_SOURCES = ("src/models/baselines.py", "src/models/classical.py")


def stage_backtest(root, staged):
    """Copy verified scientific inputs, substituting the historical plan by exact hash."""
    manifest_path = splits.OUTPUTS[0]
    pinned = json.loads((root / manifest_path).read_text())["source_hashes"]
    splits.validate_plan((root / PLAN).read_text())
    if features.sha256(root / HISTORICAL_PLAN) != pinned[PLAN]:
        raise ValueError("Archived plan does not match the backtest manifest")
    for relative in (*pinned, manifest_path, *MODEL_SOURCES):
        destination = staged / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        source = root / (HISTORICAL_PLAN if relative == PLAN else relative)
        copyfile(source, destination)
    return staged


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=("baseline", "ets"))
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    runner = baselines if args.model == "baseline" else classical
    with TemporaryDirectory(prefix="ba-edtech-backtest-") as directory:
        result = runner.run_pipeline(stage_backtest(ROOT, Path(directory)), args.output_root)
    print(f"{args.model}: {len(result['rows'])} fold rows written to {args.output_root}")


if __name__ == "__main__":
    main()
