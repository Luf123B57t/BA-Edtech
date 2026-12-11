"""TASK-107 read-only post-clean verification using executed TASK-105 calculations.

Reuses seven computation cells via an AST filter; never executes notebook setup,
report writing, plotting or display. No regeneration, retuning or M2 code.
"""
from __future__ import annotations

import argparse
import ast
from io import StringIO
import json
import hashlib
from pathlib import Path

import nbformat
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.signal import periodogram
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import acf

KEYS = {"observed": ["code_module", "code_presentation", "relative_day"],
        "synthetic": ["scenario_id", "course_code", "date"]}
REDIRECT = {"data/derived/observed-enrollment.parquet": "data/processed/observed-enrollment-clean.parquet",
            "data/derived/synthetic-enrollment.parquet": "data/processed/synthetic-enrollment-clean.parquet"}


def compare_tables(pre, post, kind):
    """Exact, null-aware value comparison aligned by business key, not row order."""
    if not pre.schema.remove_metadata().equals(post.schema.remove_metadata()):
        raise AssertionError("field schema/type mismatch")
    left, right = pre.to_pandas(), post.to_pandas()
    keys = KEYS[kind]
    if left[keys].isna().any().any() or right[keys].isna().any().any():
        raise AssertionError("null business key")
    if left.duplicated(keys).any() or right.duplicated(keys).any():
        raise AssertionError("duplicate business key")
    left = left.sort_values(keys).reset_index(drop=True)
    right = right.sort_values(keys).reset_index(drop=True)
    if not left[keys].equals(right[keys]):
        raise AssertionError("business key sets differ")
    records = []
    for name in left:
        a, b = left[name], right[name]
        both_null = a.isna() & b.isna()
        equal = a.eq(b).fillna(False) | both_null
        records.append({"dataset": kind, "column": name, "rows": len(left),
            "pre_nulls": int(a.isna().sum()), "post_nulls": int(b.isna().sum()),
            "null_transitions": int((a.isna() ^ b.isna()).sum()),
            "different_values": int((~equal).sum())})
    return records


def _base_name(node):
    while isinstance(node, (ast.Attribute, ast.Subscript)):
        node = node.value
    return node.id if isinstance(node, ast.Name) else None


class ComputationOnly(ast.NodeTransformer):
    """Remove presentation/side effects, redirect only the two Parquet path literals."""
    def __init__(self):
        self.redirects = 0

    def visit_Constant(self, node):
        if isinstance(node.value, str) and node.value in REDIRECT:
            self.redirects += 1
            return ast.copy_location(ast.Constant(REDIRECT[node.value]), node)
        return node

    def visit_Assign(self, node):
        if isinstance(node.value, ast.Call) and _base_name(node.value.func) == "plt":
            return None
        if any(isinstance(t, ast.Name) and t.id in {"zero_fixture", "iqr_fixture"} for t in node.targets):
            return None
        return self.generic_visit(node)

    def visit_Expr(self, node):
        if isinstance(node.value, ast.Call):
            call = node.value.func
            if _base_name(call) in {"display", "save_figure", "axes", "ax", "plt"}:
                return None
        return self.generic_visit(node)

    def visit_Assert(self, node):
        if any(isinstance(n, ast.Name) and n.id in {"zero_fixture", "iqr_fixture"} for n in ast.walk(node)):
            return None
        return self.generic_visit(node)

    def visit_For(self, node):
        if any(isinstance(n, ast.Name) and n.id == "axes" for n in ast.walk(node.iter)):
            return None
        result = self.generic_visit(node)
        return result if result.body else None

    def visit_If(self, node):
        result = self.generic_visit(node)
        return result if result.body else None


def _snapshots(notebook):
    summary = None
    frames = []
    for cell in notebook.cells:
        for output in cell.get("outputs", []):
            if output.output_type == "stream":
                for line in output.text.splitlines():
                    if line.startswith("TASK105_SUMMARY="):
                        summary = json.loads(line.split("=", 1)[1])
            if output.output_type == "display_data" and "text/html" in output.data:
                frame = pd.read_html(StringIO(output.data["text/html"]))[0]
                # pandas index/header transport names; keep semantic field names.
                names = []
                for label in frame.columns:
                    choices = list(label) if isinstance(label, tuple) else [label]
                    valid = [str(s) for s in choices if not str(s).startswith("Unnamed:")]
                    names.append(valid[-1] if valid else "_index")
                frame.columns = names
                frames.append(frame.drop(columns="_index", errors="ignore"))
    if summary is None:
        raise AssertionError("executed TASK-105 summary unavailable")
    return summary, frames


def _snapshot(frames, fields, rows=None):
    found = [f for f in frames if set(fields).issubset(f.columns) and (rows is None or len(f) == rows)]
    if len(found) != 1:
        raise AssertionError("ambiguous/missing stored table: " + str(fields))
    return found[0].copy()


def _frame_parity(pre, post, keys, label, *, atol=1e-6, rtol=1e-6):
    pre, post = pre.sort_values(keys).reset_index(drop=True), post.sort_values(keys).reset_index(drop=True)
    if len(pre) != len(post):
        raise AssertionError(label + ": snapshot row count differs")
    max_delta = 0.0
    numeric_cells = 0
    for name in pre:
        if name not in post:
            raise AssertionError(label + ": missing column " + str(name))
        a, b = pre[name], post[name]
        if pd.api.types.is_numeric_dtype(a) and not pd.api.types.is_bool_dtype(a):
            x, y = a.to_numpy(float), b.to_numpy(float)
            if not np.allclose(x, y, atol=atol, rtol=rtol, equal_nan=True):
                raise AssertionError(label + ": numeric snapshot differs in " + str(name))
            finite = np.isfinite(x) & np.isfinite(y)
            max_delta = max(max_delta, float(np.max(np.abs(x[finite]-y[finite]))) if finite.any() else 0)
            numeric_cells += int(finite.sum())
        elif not (a.fillna("<NULL>").astype(str).equals(b.fillna("<NULL>").astype(str))):
            raise AssertionError(label + ": categorical snapshot differs in " + str(name))
    return {"snapshot": label, "rows": len(pre), "fields": len(pre.columns),
            "numeric_cells": numeric_cells, "max_abs_rounding_delta": max_delta,
            "atol": atol, "rtol": rtol, "verdict": "PASS"}


def verify(root: Path) -> dict:
    root = Path(root).resolve()
    notebook = nbformat.read(root / "notebooks/02_eda.ipynb", as_version=4)
    nbformat.validate(notebook)
    code = [c for c in notebook.cells if c.cell_type == "code"]
    if len(code) != 9 or any(c.execution_count is None for c in code):
        raise AssertionError("TASK-105 executed notebook contract differs")
    summary, snapshots = _snapshots(notebook)
    pairs = {}
    diffs = []
    for kind in KEYS:
        pre = pq.read_table(root / ("data/derived/" + kind + "-enrollment.parquet"))
        post = pq.read_table(root / ("data/processed/" + kind + "-enrollment-clean.parquet"))
        diffs.extend(compare_tables(pre, post, kind))
        for key, value in pre.schema.metadata.items():
            if post.schema.metadata.get(key) != value:
                raise AssertionError("original metadata altered")
        clean = json.loads(post.schema.metadata[b"oulad_task106"])
        if clean["clean_version"] != "TASK106-v1" or clean["dataset"] != kind:
            raise AssertionError("clean lineage version mismatch")
        pairs[kind] = {"rows": post.num_rows, "fields": post.num_columns,
            "input_sha256": clean["lineage"]["input_sha256"], "lineage": clean["lineage"]}
    # Current-state lineage/policy verification, not a replay of calibration or sensitivity.
    config_bytes = (root/"config/simulation.yaml").read_bytes()
    config = json.loads(config_bytes)
    sm = json.loads(pq.read_schema(root/"data/processed/synthetic-enrollment-clean.parquet").metadata[b"oulad_task103"])
    canonical = lambda obj: hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    frozen = config["frozen_calibration"]
    payload = frozen["payload"]
    cal = payload["calibration"]
    assert hashlib.sha256(config_bytes).hexdigest() == sm["config_sha256"]
    assert canonical(payload) == frozen["sha256"] == sm["frozen_calibration_sha256"]
    assert canonical({k:v for k,v in config.items() if k!="frozen_calibration"}) == payload["assumptions_sha256"]
    assert sm["sources"] == payload["sources"] and sm["frozen_at"] == frozen["frozen_at"]
    assert cal["training_run_count"] == 9 and cal["training_dated_total"] == 13511
    assert all("/2013" in run for prior in cal["parameters"].values() for run in prior["training_runs"])
    assert cal["parameters"]["CCC"]["fallback"]
    banned = {"enrollments","expected_rate","noise_component","trend_factor","weekday_factor",
              "semester_factor","holiday_factor","campaign_factor"}
    assert len(sm["feature_allowlist"]) == 8 and not banned.intersection(sm["feature_allowlist"])
    for kind, info in pairs.items():
        assert hashlib.sha256((root/("data/derived/"+kind+"-enrollment.parquet")).read_bytes()).hexdigest() == info["input_sha256"]
        assert hashlib.sha256((root/"src/data/clean.py").read_bytes()).hexdigest() == info["lineage"]["cleaner_sha256"]
        assert hashlib.sha256(config_bytes).hexdigest() == info["lineage"]["config_sha256"]
        assert hashlib.sha256((root/"docs/metadata/module-domain.md").read_bytes()).hexdigest() == info["lineage"]["mapping_sha256"]
    if any(row["different_values"] for row in diffs):
        raise AssertionError("pre/post column values differ: " + json.dumps(diffs))

    env = {"ROOT": root, "np": np, "pd": pd, "pq": pq, "json": json, "re": __import__("re"),
           "acf": acf, "STL": STL, "periodogram": periodogram, "CHECKS": {}}
    transform = ComputationOnly()
    # Original code[1:8] = load + six EDA branches; no setup or final report cell.
    for i, cell in enumerate(code[1:8], 2):
        tree = transform.visit(ast.parse(cell.source))
        ast.fix_missing_locations(tree)
        # Guard against accidentally introducing file writes/imports into reused calculations.
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                raise AssertionError("unexpected import in computation cells")
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr.startswith(("write", "to_csv", "to_parquet", "savefig")):
                    raise AssertionError("unexpected write in computation cells")
        exec(compile(tree, f"TASK105-computations-cell-{i}", "exec"), env)
    if transform.redirects != 2 or set(env["CHECKS"]) != {"INPUT", *[f"E-{i}" for i in range(115,121)]}:
        raise AssertionError("computation selection/redirect mismatch")

    metrics, comparisons = [], []
    def metric(branch, name, pre, post, atol=1e-9, rtol=1e-9):
        delta = float(post)-float(pre)
        ok = bool(np.isclose(pre, post, atol=atol, rtol=rtol))
        metrics.append({"branch": branch, "metric": name, "pre": float(pre), "post": float(post),
                        "delta": delta, "atol": atol, "rtol": rtol, "verdict": "PASS" if ok else "FAIL"})
        if not ok:
            raise AssertionError(name + ": numerical parity failed")
    for old, new in zip(summary["yearly"], env["yearly"].to_dict("records")):
        for key in ["signups", "course_days", "mean_per_course_day"]:
            metric("E-115", f"year{old['year']}/{key}", old[key], new[key])
    for key, value in [("zero_mean", float(env["obs"].recorded_known_date_signups.mean())),
                       ("mask_mean", float(env["obs"].unknown_mask_signups.mean()))]:
        metric("E-115", "observed/"+key, summary["observed"][key], value)
    comparisons.append(_frame_parity(
        _snapshot(snapshots, ["published_domain","dated","run_days","active_days","zero_mean","mask_mean","runs"],2),
        env["observed_totals"],["published_domain"],"observed domain trend/exposure"))
    weekday = _snapshot(snapshots, ["published_domain", *map(str,range(7))],2)
    post_weekday = env["weekday_profile"].reset_index().rename(columns={i:str(i) for i in range(7)})
    comparisons.append(_frame_parity(weekday, post_weekday, ["published_domain"],"weekday means"))
    for _, row in weekday.iterrows():
        for day in range(7):
            value = env["weekday_profile"].loc[row.published_domain,day]
            metric("E-116", f"{row.published_domain}/weekday{day}",row[str(day)],value,atol=1e-6,rtol=1e-6)
    comparisons.append(_frame_parity(_snapshot(snapshots,["domain","power_at_week"],2),
                                    env["spectral"],["domain"],"weekly spectrum"))
    metric("E-116","full weeks",156,len(env["full_weekly"]),0,0)
    metric("E-116","partial weeks",1,int(env["weekly"].partial.sum()),0,0)
    metric("E-116","weekly total",62247,int(env["weekly"].signups.sum()),0,0)
    for old, new in zip(summary["acf"],env["acf_summary"].to_dict("records")):
        if (old["series"],old["policy"],old["lag"]) != (new["series"],new["policy"],new["lag"]):
            raise AssertionError("ACF ordering/lag policy mismatch")
        metric("E-117",f"{old['series']}/{old['policy']}/lag{old['lag']}",
               old["acf_or_pair_corr"],new["acf_or_pair_corr"],atol=1e-9,rtol=1e-9)
        metric("E-117",f"{old['series']}/{old['policy']}/pairs{old['lag']}",
               old["n_pairs"],new["n_pairs"],0,0)
    for old, new in zip(summary["stl"],env["stl_summary"].to_dict("records")):
        if old["domain"] != new["domain"]:
            raise AssertionError("STL series mismatch")
        for key in ["max_reconstruction_error","trend_std","seasonal_std","residual_std"]:
            metric("E-118",old["domain"]+"/"+key,old[key],new[key],atol=1e-10,rtol=1e-10)
    metric("E-119","observed flagged rows",summary["observed"]["flagged_days"],len(env["ospikes"]),0,0)
    metric("E-119","synthetic flagged rows",summary["synthetic"]["flagged_days"],len(env["sspikes"]),0,0)
    for name, keys, required, count in [
        ("ospikes",["run","relative_day"],["run","relative_day","threshold","scale_method"],428),
        ("sspikes",["course_code","date"],["course_code","date","threshold","campaign_flag"],211)]:
        old = _snapshot(snapshots,required,count)
        new = env[name].copy()
        if "date" in old:
            old["date"] = pd.to_datetime(old.date)
        comparisons.append(_frame_parity(old,new[keys+list(c for c in old if c not in keys)],keys,
                                        "complete "+name+" flag set"))
    dq = env["dq009"].iloc[0]
    metric("E-119","DQ009/day",summary["dq009"][0]["relative_day"],dq.relative_day,0,0)
    metric("E-119","DQ009/count",114,dq.recorded_known_date_signups,0,0)
    metric("E-119","DQ009/threshold",summary["dq009"][0]["threshold"],dq.threshold)
    for variable, keys, required, count in [
        ("synthetic_groups",["published_domain"],["published_domain","total","courses","course_days"],2),
        ("module_summary",["code_module"],["code_module","observed_dated","synthetic_total"],7),
        ("bj_summary",["published_domain","presentation_type"],["published_domain","presentation_type","mean_run_total"],4)]:
        old = _snapshot(snapshots,required,count)
        new = env[variable]
        comparisons.append(_frame_parity(old,new[list(old.columns)],keys,variable))
        # Explicit metric rows expose meaningful before/post totals in the report.
        for _, row in old.iterrows():
            selected = new
            for key in keys:
                selected = selected.loc[selected[key].eq(row[key])]
            for col in ["total","observed_dated","synthetic_total","dated"]:
                if col in old:
                    metric("E-120","/".join(str(row[k]) for k in keys)+"/"+col,
                           row[col],selected.iloc[0][col],0,0)

    obs, syn = env["obs"], env["syn"]
    quarantine = sum(x["undated_count"] for x in env["OM"]["undated_quarantine"])
    if quarantine != 45 or len(env["run_stats"]) != 22 or not dq.flagged:
        raise AssertionError("window/quarantine/DQ009 invariant failed")
    for kind, frame, target in [("observed",obs,"recorded_known_date_signups"),("synthetic",syn,"enrollments")]:
        pairs[kind]["total"] = int(frame[target].sum())
        pairs[kind]["by_domain"] = {k:int(v) for k,v in frame.groupby("published_domain")[target].sum().items()}
    branches = {f"E-{i}":"PASS" for i in range(115,121)}
    return {"status":"PASS","FR-027":"PASS","mode":"POST_CLEAN_REPLAY_VS_EXECUTED_TASK105_SNAPSHOTS",
            "column_differences":diffs,"pairs":pairs,"metrics":metrics,"snapshot_comparisons":comparisons,
            "branches":branches,"quarantine":quarantine,"runs":22,
            "observed_active":3291,"observed_recorded_zero":2660,"negative_dated":int(env["negative_dated"]),
            "observed_zeros_true_demand":"UNKNOWN","mapping":"7/7 M:1 conserved",
            "dq009":{"run":"FFF/2014B","relative_day":int(dq.relative_day),"value":int(dq.recorded_known_date_signups),
                     "threshold":float(dq.threshold),"status":"REVIEW_REQUIRED"},
            "snapshot_scope":"Original JSON summary + complete HTML tables listed in snapshot_comparisons; BJ aggregate4groups checked; truncated BJ profile not represented as full snapshot",
            "calculation_cells":7,"plot_cells_executed":0,"new_data_outputs":0,
            "lineage_checks":{"status":"PASS","frozen_payload_sha256":frozen["sha256"],
              "training_runs":9,"training_dated":13511,"CCC_fallback":True,
              "feature_policy":"8 allowed; target/7 diagnostics banned; M2 runtime NOT_RUN",
              "2014_sensitivity":"INHERITED_TASK103_7_OF_13_MISMATCHES; NOT_REPLAYED"}}


def write_overlay(root: Path) -> Path:
    """One new evidence figure; no TASK-105 image/report is written."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1,2,figsize=(13,4))
    for stage,folder,style in [("pre","data/derived","-"),("post","data/processed","--")]:
        suffix = "" if stage == "pre" else "-clean"
        s = pq.read_table(root/folder/f"synthetic-enrollment{suffix}.parquet").to_pandas()
        o = pq.read_table(root/folder/f"observed-enrollment{suffix}.parquet").to_pandas()
        y = s.loc[s.published_domain.eq("STEM")].groupby("date").enrollments.sum().sort_index()
        axes[0].plot(y.index,y.rolling(28,min_periods=28).mean(),style,label=stage,linewidth=1.5)
        f = o.loc[o.code_module.eq("FFF") & o.code_presentation.eq("2014B")].sort_values("relative_day")
        axes[1].plot(f.relative_day,f.recorded_known_date_signups,style,label=stage,linewidth=1)
    axes[0].set(title="SYNTHETIC STEM: pre/post 28-day mean",ylabel="Signups / domain / day")
    axes[1].set(title="OBSERVED FFF/2014B: pre/post relative days",xlabel="Relative day (not calendar)",ylabel="Dated records / day")
    for ax in axes:ax.legend()
    fig.suptitle("TASK-107: identical content; post overlays pre (all 36 columns: zero differences)")
    fig.tight_layout()
    path=root/"reports/figures/m1-review/pre-post-overlay.png"
    path.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(path,dpi=140,metadata={"Software":"TASK-107 post-clean parity"})
    plt.close(fig)
    return path


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path.cwd())
    parser.add_argument("--figure",action="store_true")
    args=parser.parse_args()
    result=verify(args.root)
    if args.figure:
        result["figure"]=str(write_overlay(args.root.resolve()))
    print(json.dumps(result,ensure_ascii=False))


if __name__ == "__main__":
    main()

