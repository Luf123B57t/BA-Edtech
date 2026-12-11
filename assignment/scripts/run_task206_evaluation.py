#!/usr/bin/env python3
"""User-operated tuning evaluation. No model training or automatic acceptance."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def destination(root,output_dir):
    path=Path(output_dir) if output_dir is not None else root/"reports/task206-run"
    return (root/path).resolve() if not path.is_absolute() else path.resolve()


def no_overwrite(folder):
    if folder.exists():
        raise ValueError("OUTPUT_EXISTS: use a new output directory; no overwrite")


def write_json(path,value):
    with path.open("x",encoding="utf-8") as output:
        json.dump(value,output,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)
        output.write("\n")


def write_csv(path,rows):
    columns=sorted(set().union(*(set(row) for row in rows)))
    with path.open("x",encoding="utf-8",newline="") as output:
        writer=csv.DictWriter(output,fieldnames=columns)
        writer.writeheader();writer.writerows(rows)


def dry_run(root,folder,ev):
    no_overwrite(folder)
    checked=ev.preflight(root)
    return {k:v for k,v in checked.items() if k not in ("protected_pins","source_hashes")} | {
        "protected_hash_count":len(checked["protected_pins"]),"output_directory":str(folder),
        "E-209..E-212":"NOT_RUN_NOT_VERIFIED"}


def run(root,folder,ev):
    no_overwrite(folder)
    checked=ev.preflight(root)
    folder.mkdir(parents=True,exist_ok=False)
    logger=logging.Logger("task206-user-run",level=logging.INFO)
    handler=logging.FileHandler(folder/"run.log",mode="x",encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    stream=logging.StreamHandler(sys.stdout)
    logger.addHandler(handler);logger.addHandler(stream)
    summary={"status":"RUN_FAILED","E-209..E-212":"NOT_VERIFIED_PENDING_REVIEW",
        "started_utc":datetime.now(timezone.utc).isoformat(),"final_test":"LOCKED",
        "output_directory":str(folder),"no_model_training":True,"exit_code":1}
    code=1
    try:
        logger.info("USER_EVALUATION_STARTED tuning-only H28/H56 separate;no model fitting/test unlock")
        result=ev.evaluate(root,checked)
        result["started_utc"]=summary["started_utc"]
        result["finished_utc"]=datetime.now(timezone.utc).isoformat()
        # Existing digest excludes the added timestamps; receipt remains immutable.
        ev.require(result["semantic_sha256"]==ev.digest(ev.semantic_view({k:v for k,v in result.items() if k!="semantic_sha256"})),"Semantic digest mismatch")
        write_json(folder/"model-comparison.json",result)
        for label,rows in [("metrics",result["metrics"]),("paired-loss",result["paired_loss"]),("coverage",result["coverage"])]:
            write_json(folder/(label+".json"),rows)
            write_csv(folder/(label+".csv"),rows)
        with (folder/"model-comparison.md").open("x",encoding="utf-8") as output:
            output.write(ev.render_report(result))
        artifacts=["model-comparison.json","metrics.json","metrics.csv","paired-loss.json","paired-loss.csv",
                   "coverage.json","coverage.csv","model-comparison.md"]
        checksums={name:ev.fe.sha256(folder/name) for name in artifacts}
        write_json(folder/"checksums.json",checksums)
        summary.update(status="RUN_COMPLETED_PENDING_REVIEW",exit_code=0,counts=result["counts"],
            semantic_sha256=result["semantic_sha256"],checksums_sha256=ev.fe.sha256(folder/"checksums.json"),
            protected_hash_count=len(result["protected_before_sha256"]),integrity="MATCH",
            cutoffs=result["outcome_cutoffs"],final_test_metrics="DEFERRED_FINAL_TEST_LOCKED")
        code=0
        logger.info("RUN_FINISHED counts=%s;all outputs pending review;no final promotion",result["counts"])
    except KeyboardInterrupt:
        code=130;summary["error"]={"type":"KeyboardInterrupt","message":"User interruption;no acceptance claim"}
        logger.error("RUN_INTERRUPTED")
    except Exception as error:
        summary["error"]={"type":type(error).__name__,"message":str(error)}
        logger.exception("EVALUATION_FAILED")
    finally:
        summary.update(exit_code=code,finished_utc=datetime.now(timezone.utc).isoformat())
        write_json(folder/"summary.json",summary)
        for output in list(logger.handlers):
            output.close();logger.removeHandler(output)
    return summary,code


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run",action="store_true",help="Hashes/schema/frozen forecasts only;no label column reads,score or writes")
    mode.add_argument("--run",action="store_true",help="User-run tuning-only scoring;no model fitting")
    parser.add_argument("--root",type=Path,default=ROOT)
    parser.add_argument("--output-dir",type=Path,help="NEW directory;required with --run;dry-run default reports/task206-run")
    args=parser.parse_args(argv)
    if args.run and args.output_dir is None:
        parser.error("--run requires --output-dir pointing to a new directory")
    try:
        from src.evaluation import metrics as ev
        root=args.root.resolve();folder=destination(root,args.output_dir)
        result,code=(dry_run(root,folder,ev),0) if args.dry_run else run(root,folder,ev)
        print(json.dumps(result,sort_keys=True,ensure_ascii=False))
        return code
    except ImportError as error:
        print(json.dumps({"status":"ENV_BLOCKED","error":str(error)}),file=sys.stderr);return 2
    except Exception as error:
        print(json.dumps({"status":"PRECHECK_FAILED","error":str(error)}),file=sys.stderr);return 1


if __name__=="__main__":
    raise SystemExit(main())
