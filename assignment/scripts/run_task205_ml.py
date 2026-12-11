#!/usr/bin/env python3
"""User-operated TASK-205 dry-run or full run. Never changes task/gate status."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def output_paths(root, output_dir=None):
    folder = Path(output_dir) if output_dir is not None else root / "reports"
    if not folder.is_absolute():
        folder = root / folder
    folder = folder.resolve()
    return {"directory": folder, "manifest": folder / "ml-models.json", "report": folder / "ml.md",
            "run_dir": folder / "task205-run", "summary": folder / "task205-run/summary.json",
            "log": folder / "task205-run/train.log"}


def check_destinations(paths, ml):
    ml.require(not paths["manifest"].exists(), "Refusing to overwrite ml-models.json")
    ml.require(not paths["run_dir"].exists(), "Refusing to overwrite an existing task205-run directory")
    if paths["report"].exists():
        ml.require(paths["report"].read_text() == ml.prepared_report(),
                   "Refusing to overwrite nonmatching/non-prepared ml.md")


def dry_run(root, paths, ml):
    check_destinations(paths, ml)
    checked = ml.preflight(root)
    return {k: checked[k] for k in ("status", "folds", "planned_non_test_fits", "final_test_locked",
                                    "planned_predictions", "semantic_target_reads", "recipe_sha256", "runtime_versions")} | {
        "protected_hashes": len(checked["protected_pins"]),
        "outputs": {k: str(v) for k, v in paths.items() if k != "directory"}, "E-208": "NOT_RUN"}


def run(root, paths, ml):
    # No file writes and no model fit until prerequisites and overwrite guards pass.
    check_destinations(paths, ml)
    checked = ml.preflight(root)
    paths["directory"].mkdir(parents=True, exist_ok=True)
    paths["run_dir"].mkdir(exist_ok=False)
    logger = logging.Logger("task205-manual-run", level=logging.INFO)
    handler = logging.FileHandler(paths["log"], mode="x", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    stream = logging.StreamHandler(sys.stdout)
    stream.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
    logger.addHandler(stream)
    started = datetime.now(timezone.utc).isoformat()
    tick = time.perf_counter()
    summary = {"status": "RUN_FAILED", "E-208": "NOT_VERIFIED_PENDING_REVIEW", "started_utc": started,
               "final_test": "LOCKED", "counts": None, "integrity": "NOT_VERIFIED",
               "outputs": {k: str(paths[k]) for k in ("manifest", "report", "summary", "log")}}
    exit_code = 1
    try:
        logger.info("USER_RUN_STARTED fixed recipe=%s final_test=LOCKED", checked["recipe_sha256"])
        data = ml.sp.load_design_data(root)
        def progress(row):
            logger.info("%s status=%s predictions=%d error=%s", row["fold_id"], row["fit_status"],
                        len(row["forecast"]["rows"]) if row["forecast"] else 0, row["error"])
        result = ml.evaluate_design(data, progress)
        after = ml.measured_hashes(root, checked["protected_pins"])
        source_after = ml.measured_hashes(root, checked["source_hashes"])
        integrity = after == checked["protected_pins"] and source_after == checked["source_hashes"]
        result.update(protected_before_sha256=checked["protected_pins"], protected_after_sha256=after,
                      source_hashes=checked["source_hashes"], runtime_versions=checked["runtime_versions"],
                      protected_integrity="MATCH" if integrity else "FAIL",
                      started_utc=started, finished_utc=datetime.now(timezone.utc).isoformat(),
                      pipeline_runtime_seconds=time.perf_counter()-tick,
                      semantic_target_read_max_index=data.attrs["semantic_target_read_max_index"])
        source_digest = ml.bs.fingerprint(checked["source_hashes"])
        for row in result["rows"]:
            if row["forecast"]:
                row["forecast"]["metadata"]["source_manifest_sha256"] = source_digest
        result["semantic_sha256"] = ml.bs.fingerprint(ml.semantic_view(result))
        with paths["manifest"].open("x", encoding="utf-8") as destination:
            json.dump(result, destination, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
            destination.write("\n")
        if paths["report"].exists():
            ml.require(paths["report"].read_text() == ml.prepared_report(), "Prepared report changed during run")
        paths["report"].write_text(ml.render_run_report(result))
        complete = result["coverage_check"] == "PASS" and integrity
        exit_code = 0 if complete else 1
        summary.update(status="RUN_COMPLETED_PENDING_REVIEW" if complete else "RUN_FAILED",
                       counts=result["counts"], integrity="MATCH" if integrity else "FAIL",
                       protected_hash_count=len(after), source_integrity="MATCH" if source_after == checked["source_hashes"] else "FAIL",
                       coverage_check=result["coverage_check"], semantic_sha256=result["semantic_sha256"],
                       manifest_sha256=ml.fe.sha256(paths["manifest"]), model_version=ml.VERSION)
        logger.info("RUN_FINISHED status=%s counts=%s", summary["status"], result["counts"])
    except KeyboardInterrupt:
        exit_code = 130
        summary["error"] = {"type": "KeyboardInterrupt", "message": "Run interrupted; no success claim"}
        logger.error("RUN_INTERRUPTED")
    except Exception as error:
        summary["error"] = {"type": type(error).__name__, "message": str(error)}
        logger.exception("RUN_FAILED")
    finally:
        summary.update(exit_code=exit_code, finished_utc=datetime.now(timezone.utc).isoformat(),
                       runtime_seconds=time.perf_counter()-tick)
        with paths["summary"].open("x", encoding="utf-8") as destination:
            json.dump(summary, destination, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False)
            destination.write("\n")
        for output in list(logger.handlers):
            output.close()
            logger.removeHandler(output)
    return summary, exit_code


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="Prerequisites/schema/fold/output checks only; no fit or files")
    mode.add_argument("--run", action="store_true", help="User-started72non-test fits; no scoring/test unlock")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output-dir", type=Path, help="Report directory; default ROOT/reports; use a fresh directory for replay")
    args = parser.parse_args(argv)
    try:
        from src.models import ml
        root = args.root.resolve()
        paths = output_paths(root, args.output_dir)
        if args.dry_run:
            result, exit_code = dry_run(root, paths, ml), 0
        else:
            result, exit_code = run(root, paths, ml)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return exit_code
    except ImportError as error:
        print(json.dumps({"status": "ENV_BLOCKED", "error": str(error)}), file=sys.stderr)
        return 2
    except Exception as error:
        print(json.dumps({"status": "PRECHECK_FAILED", "error": str(error)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
