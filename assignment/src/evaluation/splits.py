"""TASK-202: immutable temporal design and guarded data access, without models.

Origins are UTC end-of-day. Label windows are inclusive o+1..o+H.
The artifact producer never reads final-test target values, never scores labels,
and does not manufacture model-freeze or residual evidence.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from src.features import build as features

VERSION = "TASK202-category-temporal-v1"
ANCHOR = pd.Timestamp("2024-01-01")
LAST_INDEX = 1095
TEST_START = 956
RESERVE_START = 1012
MIN_K = 12
MIN_EFFECTIVE = 10
STAGES = ("tuning", "calibration", "diagnostic", "test")
OUTPUTS = ("reports/backtest-manifest.json", "reports/backtest-manifest.md",
           "reports/calibration-feasibility.md", "reports/leakage-audit.md")


class SplitError(ValueError):
    """A split, availability or access-order contract failed."""


def require(condition, message):
    if not condition:
        raise SplitError(message)


@dataclass(frozen=True)
class Protocol:
    horizon: int
    tuning: tuple[int, ...]
    freeze: int
    calibration: tuple[int, ...]
    diagnostic: tuple[int, ...]
    test: tuple[int, ...]


H28 = Protocol(28, (365, 393, 421), 449, tuple(range(449, 926, 28)),
               (871, 899, 927), (955, 983))
H56 = Protocol(56, (365, 421, 477), 533, tuple(range(533, 870, 56)),
               (843, 899), (955,))
PROTOCOLS = {28: H28, 56: H56}
MAX_DESIGN_LABEL_READ = max(o for p in PROTOCOLS.values()
                            for stage in STAGES[:-1] for o in getattr(p, stage))


def index_day(index: int) -> pd.Timestamp:
    require(type(index) is int and 0 <= index <= LAST_INDEX, "Index outside scenario calendar")
    return ANCHOR + pd.Timedelta(days=index)


def validate_plan(text: str) -> None:
    """Fail visibly if the current authoritative plan no longer matches this design."""
    compact = re.sub(r"\s+", "", text).lower().replace("**", "")
    try:
        primary = compact.split("a-008primary/tuning/calibrationh28:", 1)[1].split("h56sensitivity:", 1)[0]
        sensitivity = compact.split("h56sensitivity:", 1)[1].split("relativeobservedfolds", 1)[0]
    except IndexError as exc:
        raise SplitError("SPEC_CONFLICT: missing H28/H56 schedule in current plan") from exc
    required = {
        "H28": (primary, ("origins365/393/421,h28", "freezechoicesở449",
                          "calibrationorigins449,477,…,925(18origins,step28",
                          "origins871/899/927,h28", "test955/983,h28labels956..1011",
                          "replayreserve1012..1095")),
        "H56": (sensitivity, ("tuningorigins365/421/477,h56,freeze533",
                              "calibration533/589/…/869chỉ7", "diagnostic843/899vàtest955")),
    }
    for name, (section, fragments) in required.items():
        require(all(fragment in section for fragment in fragments),
                f"SPEC_CONFLICT: {name} schedule differs; no automatic retuning")


@dataclass(frozen=True)
class Fold:
    horizon: int
    stage: str
    origin: int
    category: str
    scenario_id: str = "SIM_42_MAIN"

    def validate(self):
        require(self.horizon in PROTOCOLS and self.stage in STAGES, "Unknown protocol/stage")
        require(type(self.origin) is int and self.origin in getattr(PROTOCOLS[self.horizon], self.stage),
                "Origin is not in the frozen schedule")
        require(self.category in features.MEMBERS, "Unknown category; SIM_CAT is not a domain")
        require(self.scenario_id == "SIM_42_MAIN", "Unsupported scenario")
        require(self.origin + self.horizon <= LAST_INDEX, "Target outside calendar")
        return self

    @property
    def origin_id(self):
        return f"H{self.horizon}:{self.stage}:o{self.origin}"

    @property
    def fold_id(self):
        return f"{self.scenario_id}:{self.origin_id}:{self.category}"


def folds():
    return [Fold(p.horizon, stage, origin, category).validate()
            for p in PROTOCOLS.values() for stage in STAGES
            for origin in getattr(p, stage) for category in features.MEMBERS]


def purge_direct_labels(sample_origins, horizon: int, train_cutoff: int,
                        embargo_days: int = 0) -> pd.DataFrame:
    """For origin-t features, direct-h labels mature only when t+h<=cutoff.

    Embargo is a one-sided optional safety margin. The frozen design uses zero:
    expanding prefixes contain no future train observations to embargo.
    """
    require(type(horizon) is int and horizon > 0, "Invalid direct horizon")
    require(type(embargo_days) is int and embargo_days >= 0, "Invalid embargo")
    require(type(train_cutoff) is int and 0 <= train_cutoff <= LAST_INDEX, "Invalid cutoff")
    origins = list(sample_origins)
    require(all(type(t) is int and 0 <= t <= LAST_INDEX for t in origins), "Invalid sample origin")
    require(len(origins) == len(set(origins)), "Duplicate sample origins")
    result = pd.DataFrame({"sample_origin": origins})
    result["label_time_index"] = result.sample_origin + horizon
    result["effective_train_cutoff"] = train_cutoff - embargo_days
    result["eligible"] = result.label_time_index <= result.effective_train_cutoff
    result["reason"] = np.where(result.eligible, "MATURE_LABEL", "PURGED_LABEL_NOT_MATURE_OR_EMBARGO")
    return result


class AccessLedger:
    """Workflow/API guard; not an OS security barrier over the existing Parquet.

    Future model tasks supply actual recipe/evidence digests. TASK-202 only tests
    this state machine with explicitly synthetic receipts; it creates none in
    the real design artifact and does not claim models were frozen/evaluated.
    """
    def __init__(self, horizon: int):
        require(horizon in PROTOCOLS, "Unknown protocol")
        self.horizon = horizon
        self.phase = "tuning"
        self.recipe_digest = None
        self.events = []

    @staticmethod
    def _digest(value):
        require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value), "Invalid evidence digest")

    def freeze_recipe(self, recipe_digest: str, *, knowledge_cutoff: int):
        require(self.phase == "tuning", "Recipe is frozen; retuning is forbidden")
        require(knowledge_cutoff == PROTOCOLS[self.horizon].freeze, "Tuning labels not at freeze boundary")
        self._digest(recipe_digest)
        self.recipe_digest = recipe_digest
        self.phase = "calibration"
        self.events.append({"event": "RECIPE_FREEZE_DECLARED", "cutoff": knowledge_cutoff,
                            "recipe_digest": recipe_digest})

    def complete_calibration(self, evidence_digest: str):
        require(self.phase == "calibration", "Calibration requires recipe freeze")
        self._digest(evidence_digest)
        self.phase = "diagnostic"
        self.events.append({"event": "CALIBRATION_COMPLETION_DECLARED", "evidence_digest": evidence_digest})

    def unlock_final_test(self, diagnostic_digest: str, *, recipe_digest: str):
        require(self.phase == "diagnostic", "Final test locked until calibration/diagnostic declarations")
        self._digest(diagnostic_digest)
        require(recipe_digest == self.recipe_digest, "Recipe changed before final test")
        self.phase = "test"
        self.events.append({"event": "FINAL_TEST_UNLOCK_DECLARED", "evidence_digest": diagnostic_digest,
                            "recipe_digest": self.recipe_digest})

    def authorize(self, fold: Fold, purpose: str, knowledge_cutoff: int):
        fold.validate()
        require(fold.horizon == self.horizon, "Cross-protocol access forbidden")
        if fold.stage == "test":
            require(self.phase == "test", "FINAL_TEST_LOCKED")
        expected = {"tuning": "selection", "calibration": "calibration",
                    "diagnostic": "diagnostic", "test": "final_evaluation"}[fold.stage]
        require(purpose == expected, "Outcomes cannot be reused for selection")
        require(self.phase == fold.stage, "Stage access order violation")
        require(type(knowledge_cutoff) is int and knowledge_cutoff >= fold.origin + fold.horizon,
                "Outcome labels not yet mature")
        self.events.append({"event": "OUTCOME_ACCESS_AUTHORIZED", "fold_id": fold.fold_id,
                            "purpose": purpose, "knowledge_cutoff": knowledge_cutoff,
                            "recipe_digest": self.recipe_digest})


def _allow_prefix(fold: Fold, ledger: AccessLedger | None):
    fold.validate()
    if fold.stage == "test":
        require(ledger is not None and ledger.horizon == fold.horizon and ledger.phase == "test",
                "FINAL_TEST_LOCKED: including matured first-test labels in origin983 refit")


def training_partition(data: pd.DataFrame, fold: Fold,
                       ledger: AccessLedger | None = None):
    """Use a full category prefix for feature building, then select this category.

    No global fitted transform is reused. The returned exclusions preserve the
    missing policy; they are not silently zero-filled or backfilled.
    """
    _allow_prefix(fold, ledger)
    cutoff = index_day(fold.origin)
    # Slice BEFORE target conversion, and before handing data to TASK-201.
    prefix = data.loc[data.time_index.le(fold.origin)
                      & data.scenario_id.eq(fold.scenario_id)
                      & data.published_domain.eq(fold.category)].copy()
    built = features.training_features(prefix, cutoff)
    selected = built.loc[built.scenario_id.eq(fold.scenario_id)
                         & built.published_domain.eq(fold.category)].copy()
    require(selected.date.max() == cutoff, "Train prefix missing at origin")
    ready = selected.loc[selected.feature_ready].copy()
    excluded = selected.loc[~selected.feature_ready].copy()
    excluded["exclusion_reason"] = np.where(excluded.time_index.lt(max(features.LAGS)),
                                            "COLD_START", "UNKNOWN_SCHEDULE")
    require(len(ready) > 0, "No eligible training features; no imputation")
    require(ready.date.le(cutoff).all() and ready.feature_as_of.le(cutoff).all(), "Future train feature")
    return ready, excluded


def fit_preprocessor(data, fold: Fold, *, scaling="identity", ledger=None):
    train, excluded = training_partition(data, fold, ledger)
    transform = features.FeaturePreprocessor(scaling=scaling).fit(train, index_day(fold.origin))
    return transform, transform.transform(train, as_of=index_day(fold.origin)), excluded


def forecast_feature_path(data, fold: Fold, predict_step, ledger=None):
    _allow_prefix(fold, ledger)
    selected = data.loc[data.scenario_id.eq(fold.scenario_id)
                        & data.published_domain.eq(fold.category)]
    return features.recursive_feature_path(selected, index_day(fold.origin), fold.horizon, predict_step)


def outcome_labels(data, fold: Fold, ledger: AccessLedger, *, purpose: str, knowledge_cutoff: int):
    """Not called by the design pipeline. Every real access needs stage authorization."""
    ledger.authorize(fold, purpose, knowledge_cutoff)
    selected = data.loc[data.scenario_id.eq(fold.scenario_id)
                        & data.published_domain.eq(fold.category)
                        & data.time_index.between(fold.origin + 1, fold.origin + fold.horizon),
                        [*features.KEYS, features.TARGET]].copy()
    require(len(selected) == fold.horizon, "Incomplete outcome window")
    values = pd.to_numeric(selected[features.TARGET], errors="coerce")
    require(values.notna().all() and np.isfinite(values).all() and values.ge(0).all()
            and values.eq(np.floor(values)).all(), "Outcome labels unavailable/invalid")
    return selected


def available_calibration_origins(horizon: int, as_of: int):
    return [o for o in PROTOCOLS[horizon].calibration if o + horizon <= as_of]


def _calendar(data):
    needed = [*features.KEYS, "time_index", "event_known_at", *features.FLAGS, "member_count"]
    require(set(needed).issubset(data), "Missing calendar metadata")
    calendar = data[needed]
    require(not calendar.isna().any().any() and not calendar.duplicated(features.KEYS).any(),
            "Null/duplicate calendar metadata")
    require(set(calendar.scenario_id) == {"SIM_42_MAIN"}, "Unsupported scenario")
    require(set(calendar.published_domain) == set(features.MEMBERS), "Missing/unknown category")
    for category, group in calendar.groupby("published_domain"):
        ordered = group.sort_values("time_index")
        require(ordered.time_index.tolist() == list(range(LAST_INDEX + 1)), "Calendar gap; no filling")
        require(ordered.date.tolist() == list(pd.date_range(ANCHOR, periods=LAST_INDEX + 1)),
                "Calendar/time_index mismatch")
        require(ordered.member_count.eq(len(features.MEMBERS[category])).all(), "Member count conflict")
    return calendar


def describe_fold(data, fold: Fold, cache=None):
    fold.validate()
    cache = {} if cache is None else cache
    origin, horizon = fold.origin, fold.horizon
    row = {**asdict(fold), "fold_id": fold.fold_id, "origin_id": fold.origin_id,
           "scope_type": "aggregate_series", "target": features.TARGET,
           "train_start": 0, "train_cutoff": origin,
           "knowledge_cutoff_utc": features.end_of_day(index_day(origin)).isoformat(),
           "origin_date": str(index_day(origin).date()),
           "target_start": origin + 1, "target_end": origin + horizon,
           "target_start_date": str(index_day(origin + 1).date()),
           "target_end_date": str(index_day(origin + horizon).date()),
           "freeze_boundary": PROTOCOLS[horizon].freeze,
           "train_calendar_rows": origin + 1, "target_calendar_rows": horizon,
           "member_modules": list(features.MEMBERS[fold.category]),
           "temporal_replication_unit": "ORIGIN_BLOCK_NOT_CATEGORY_OR_HORIZON_ROWS",
           "embargo_days": 0, "direct_label_rule": "sample_origin+h<=train_cutoff",
           "mature_calibration_origins": available_calibration_origins(horizon, origin)}
    purge = purge_direct_labels(list(range(27, origin + 1)), horizon, origin)
    row.update(direct_origin_candidates=len(purge), direct_eligible_samples=int(purge.eligible.sum()),
               direct_purged_not_mature=int((~purge.eligible).sum()))
    target_plan = data.loc[data.scenario_id.eq(fold.scenario_id)
                           & data.published_domain.eq(fold.category)
                           & data.time_index.between(origin + 1, origin + horizon)]
    reasons = []
    if len(target_plan) != horizon:
        reasons.append("INCOMPLETE_TARGET_CALENDAR")
    elif (target_plan.event_known_at > features.end_of_day(index_day(origin))).any():
        reasons.append("SCHEDULE_UNKNOWN_AT_ORIGINAL_ORIGIN")
    row["training_ready_rows_geometry"] = max(0, origin + 1 - 28)
    row["cold_start_rows_geometry"] = min(28, origin + 1)
    if fold.stage == "test":
        row.update(training_support_status="NOT_RUN_FINAL_TEST_LOCKED", training_ready_rows=None,
                   excluded_training_rows=None, missing_train_labels=None)
        reasons.append("FINAL_TEST_LOCKED")
    else:
        group = data.loc[data.time_index.le(origin) & data.published_domain.eq(fold.category)]
        missing = int(group[features.TARGET].isna().sum())
        row["missing_train_labels"] = missing
        if missing:
            row.update(training_support_status="EXCLUDED_MISSING_TRAIN_LABEL", training_ready_rows=None,
                       excluded_training_rows=None)
            reasons.append("MISSING_TRAIN_LABEL_NO_IMPUTATION")
        else:
            cache_key = (fold.scenario_id, fold.category, origin)
            if cache_key not in cache:
                prefix = data.loc[data.time_index.le(origin)
                                  & data.scenario_id.eq(fold.scenario_id)
                                  & data.published_domain.eq(fold.category)].copy()
                cache[cache_key] = features.training_features(prefix, index_day(origin))
            group = cache[cache_key]
            row.update(training_support_status="VERIFIED_FEATURE_PREFIX_ONLY",
                       training_ready_rows=int(group.feature_ready.sum()),
                       excluded_training_rows=int((~group.feature_ready).sum()))
            if not group.feature_ready.any():
                reasons.append("NO_READY_TRAINING_FEATURES")
    row["eligible_for_current_stage"] = not reasons
    row["excluded_reasons"] = reasons
    row["model_fit_or_residuals"] = "NOT_RUN_DEFER_TO_MODEL_TASKS"
    return row


def overlap_days(a, b):
    return max(0, min(a["target_end"], b["target_end"]) - max(a["target_start"], b["target_start"]) + 1)


def overlap_design(rows, horizon):
    unique = {r["origin_id"]: r for r in rows if r["horizon"] == horizon}
    ids = list(unique)
    matrix = [[overlap_days(unique[a], unique[b]) for b in ids] for a in ids]
    pairs = [{"left": ids[i], "right": ids[j], "days": matrix[i][j]}
             for i in range(len(ids)) for j in range(i + 1, len(ids))
             if matrix[i][j] and unique[ids[i]]["stage"] != unique[ids[j]]["stage"]]
    return {"origin_ids": ids, "target_overlap_days_matrix": matrix,
            "nonzero_cross_stage_pairs": pairs,
            "calibration_diagnostic_overlap_days": sum(p["days"] for p in pairs
                if ":calibration:" in p["left"] and ":diagnostic:" in p["right"]),
            "pooling_allowed": False, "replication_unit": "ORIGIN_BLOCK"}


def calibration_feasibility(horizon: int, category: str):
    p = PROTOCOLS[horizon]
    require(category in features.MEMBERS, "Unknown aggregate scope")
    k = len(p.calibration)
    return {"horizon": horizon, "category": category, "scope_type": "aggregate_series",
            "K_candidate_nonoverlap_blocks": k, "required_K": MIN_K,
            "K_gate": "PASS_CANDIDATE_COUNT_ONLY" if k >= MIN_K else "FAIL_INSUFFICIENT_CANDIDATES",
            "candidate_forecast_keys": k * horizon, "candidate_keys_per_horizon_step": k,
            "candidate_week_windows": k * (horizon // 7), "n_raw_residuals": None,
            "n_effective": None, "n_effective_status": "UNKNOWN_NO_MODEL_RESIDUALS",
            "required_n_effective": MIN_EFFECTIVE, "CALIBRATION_ELIGIBILITY": "NOT_ESTABLISHED",
            "module_contributors": len(features.MEMBERS[category]),
            "independent_module_replications": "NOT_APPLICABLE_AGGREGATE_SERIES",
            "cross_course_pool_rule_applied": False, "cross_category_pooling": False,
            "residual_policy": "ACTUAL_AGGREGATE_ERRORS_AT_SAME_ORIGIN;NO_SUM_OF_MARGINAL_INTERVALS",
            "test_origin_blocks": len(p.test), "power": "NOT_ESTIMATED",
            "coverage_ci_status": "NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS",
            "empirical_coverage": None, "interval_width": None,
            "model_residual_verification": "NOT_RUN_DEFER_TO_MODEL_TASKS"}


def build_manifest(data, source_hashes=None):
    _calendar(data)  # Calendar validation does not read held-out target values.
    cache = {}
    rows = [describe_fold(data, fold, cache) for fold in folds()]
    require(len(rows) == 78 and len({r["fold_id"] for r in rows}) == 78, "Fold count/identity mismatch")
    require(all(r["target_start"] > r["train_cutoff"] for r in rows), "Train/target overlap")
    return {
        "version": VERSION, "scope": "SYNTHETIC_CATEGORY_TEMPORAL_DESIGN_ONLY",
        "source_hashes": source_hashes or {}, "plan_match": "MATCH_NO_SCHEDULE_CHANGE",
        "target": features.TARGET, "series_count": 2, "calendar_days_per_series": LAST_INDEX + 1,
        "rows": rows, "fold_count": len(rows), "origin_protocol_blocks": 39,
        "stage_access_order": ["tuning", "recipe_freeze", "calibration", "diagnostic", "locked_final_test"],
        "access_execution": {"actual_model_recipe_freeze": "NOT_RUN_DEFER_TO_MODEL_TASKS",
                             "test_outcomes": "LOCKED", "actual_test_outcome_reads": 0,
                             "semantic_target_read_max_index": MAX_DESIGN_LABEL_READ,
                             "model_prediction_invariance": "NOT_RUN_DEFER_TO_MODEL_TASKS"},
        "overlap": {f"H{h}": overlap_design(rows, h) for h in PROTOCOLS},
        "cross_protocol_test_overlap_days": sum(
            overlap_days({"target_start": a + 1, "target_end": a + H28.horizon},
                         {"target_start": b + 1, "target_end": b + H56.horizon})
            for a in H28.test for b in H56.test), "cross_protocol_pooling": False,
        "calibration": [calibration_feasibility(h, c) for h in PROTOCOLS for c in features.MEMBERS],
        "reserve": {"start": RESERVE_START, "end": LAST_INDEX, "use": "NOT_USED_FOR_SELECTION"},
        "statistical_limits": {"tuning_origins_per_protocol": 3, "power": "NOT_ESTIMATED",
                               "test_coverage_ci": "NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS",
                               "independent_course_count": "UNKNOWN_NOT_ASSUMED"},
        "issues": {"FE-CAT-01_temporal_eligibility": "ADAPTED_AGGREGATE_SCOPE_TASK_202",
                   "FE-CAT-01_metrics_TASK_206": "NEEDS_CATEGORY_ADAPTATION",
                   "FE-CAT-02_staffing": "DEFERRED_NO_CATEGORY_TO_COURSE_ALLOCATION"},
        "limitations": ["API guard is not OS secrecy; existing retrospective history is not blinded",
                        "2014 OULAD is post-freeze sensitivity, not untouched holdout",
                        "1801 shared students inherited P0A; no ID features or new entity audit",
                        "Disjoint windows are not proof of independent residuals",
                        "Synthetic calendar is not historical OU calendar"],
    }


def load_design_data(root: Path, *, fold: Fold | None = None, ledger: AccessLedger | None = None):
    """Default design stops at927; explicit fold I/O obeys its origin and lock.

    Future model tasks can load an unlocked test refit prefix through983 using
    actual maturation; TASK-202 never unlocks or reads that real-data prefix.
    """
    root = Path(root)
    read_end = MAX_DESIGN_LABEL_READ
    if fold is not None:
        _allow_prefix(fold, ledger)  # Before any file/target I/O.
        read_end = fold.origin
    contract = json.loads((root / features.MANIFEST).read_text())
    path = root / features.OUTPUT
    require(features.sha256(path) == contract["output_sha256"], "Category artifact SHA mismatch")
    require(features.sha256(root / "src/features/build.py") == contract["builder_sha256"], "Feature source SHA mismatch")
    require(contract["members"] == {k: list(v) for k, v in features.MEMBERS.items()}, "Category members conflict")
    columns = [*features.KEYS, "time_index", "event_known_at", *features.FLAGS, "member_count"]
    calendar = pq.read_table(path, columns=columns).to_pandas()
    labels = pq.read_table(path, columns=[*features.KEYS, features.TARGET],
                           filters=[("time_index", "<=", read_end)]).to_pandas()
    data = calendar.merge(labels, on=features.KEYS, how="left", validate="one_to_one")
    data.attrs["semantic_target_read_max_index"] = read_end
    require(data.loc[data.time_index.gt(read_end), features.TARGET].isna().all(),
            "Design target-read boundary violated")
    return data


def _reports(manifest):
    backtest = ["# TASK-202 — Temporal backtest manifest", "",
                "Design/feature-prefix verification only; no model fit, predictions, scores or residuals.",
                "Fixed A-008 schedule; 2 aggregate category series, 78 fold/category rows and 39 origin/protocol blocks.",
                "Actual semantic target reads stop at t=927; final test remains LOCKED. No held-out actuals dumped.", "",
                "| H | Stage | Category | Origin/date | Train labels | Ready train rows | Target indices/dates | Status / exclusions |",
                "|---|---|---|---|---|---|---|---|"]
    for r in manifest["rows"]:
        status = ",".join(r["excluded_reasons"]) or "ELIGIBLE_PREFIX_ONLY"
        backtest.append(f"| {r['horizon']} | {r['stage']} | {r['category']} | {r['origin']}/{r['origin_date']} | 0..{r['train_cutoff']} | {r['training_ready_rows']} | {r['target_start']}..{r['target_end']} / {r['target_start_date']}..{r['target_end_date']} | {status} |")
    backtest += ["", "## Overlap and access order", "",
                 "Full symmetric overlap matrices and origin IDs are in [JSON](backtest-manifest.json). Categories are not extra temporal replications.",
                 "| H | Left origin | Right origin | Shared target days |", "|---|---|---|---|"]
    for h, overlap in manifest["overlap"].items():
        for pair in overlap["nonzero_cross_stage_pairs"]:
            backtest.append(f"| {h} | {pair['left']} | {pair['right']} | {pair['days']} |")
    backtest += ["", "Calibration/diagnostic labels overlap82days in each protocol; no independent pooling. H28/H56 test windows share56days; never pool protocols.",
                 "Diagnostic origins use only calibration windows mature at that original origin, not all later residuals.",
                 "Expanding train labels<=origin; direct samples require t+h<=cutoff; embargo0. Cold-start28rows/category excluded; unknown schedules/missing labels are not zero-filled.",
                 "Origin983 refit may use first-test labels through983 only after explicit unlock, with frozen recipe; never retune using them.",
                 "FE-CAT-01 metrics remains NEEDS_CATEGORY_ADAPTATION for TASK-206. FE-CAT-02: no course staffing allocation/pooling from category forecast.",
                 "TASK-203 NOT_RUN/NOT_ALLOWED. STOP_AFTER_TASK_202."]
    calibration = ["# TASK-202 — Calibration feasibility", "",
                   "Geometry only. No model/residual evidence; n_effective=UNKNOWN, CALIBRATION_ELIGIBILITY=NOT_ESTABLISHED.", "",
                   "| H | Aggregate category | K candidates | Candidate daily keys | Candidate week windows | K>=12 | n_effective>=10 | Status |",
                   "|---|---|---|---|---|---|---|---|"]
    for c in manifest["calibration"]:
        calibration.append(f"| {c['horizon']} | {c['category']} | {c['K_candidate_nonoverlap_blocks']} | {c['candidate_forecast_keys']} | {c['candidate_week_windows']} | {c['K_gate']} | UNKNOWN | NOT_ESTABLISHED |")
    calibration += ["", "K18 H28 is candidate geometry, not independence or calibration certification. H56 K7 fails the minimum12; no extra origins added.",
                    "scope_type=aggregate_series. STEM4/Social Sciences3 contributors are metadata, not independent courses. Cross-course pool>=5 rule is not applied to aggregate targets.",
                    "Category/week calibration needs actual aggregate forecast errors at the same origin/window; never sum marginal prediction intervals. Week/horizon/category rows do not multiply K.",
                    "Dependence diagnostics and n_effective estimation require predeclared model residuals: NOT_RUN_DEFER_TO_MODEL_TASKS. n_raw_residuals/empirical coverage/width are unknown, not fake zero measurements.",
                    "H28 has2 final-test blocks; H56 has1. power=NOT_ESTIMATED; final-test coverage CI=NOT_ESTIMABLE_INSUFFICIENT_TEST_BLOCKS. No robust superiority/coverage claim.",
                    "2014 OULAD remains post-freeze sensitivity, not blinded holdout; no re-audit/refit. TASK-203 NOT_RUN. STOP_AFTER_TASK_202."]
    leakage = ["# TASK-202 — Leakage audit", "",
               "Scope: split/feature/preprocessor/access guard, not actual model predictions or residual calibration.",
               "- Label maturity: actual training date<=origin; direct label t+h<=cutoff, purge pending labels. No random shuffle/future backfill.",
               "- Fit per-fold eligible training rows only; standard and identity preprocessing from TASK-201, no global fit. Missing/unknown schedule rows excluded explicitly.",
               "- Forecast calendar publication<=original origin; multi-step feature paths append stub predictions, never post-origin actuals.",
               "- Final-test target column not read for design; semantic target I/O bounded<=927. Calendar metadata and byte hashes may cover the whole existing file; this is not blinded/OS-level secrecy.",
               "- AccessLedger enforces tune->freeze->calibration->diagnostic->test unlock; protocol/receipt hashes and purpose checks prevent accidental selection reuse. Test receipts are synthetic fixtures; actual model receipt ledger NOT_RUN.",
               "- Origin983 permits matured first-test history only after unlock and with unchanged recipe; final-test/reserve cannot select/tune.",
               "- Target perturbation tests and deterministic stub path are E-009 feature-level evidence. Actual model prediction-invariance=NOT_RUN_DEFER_TO_MODEL_TASKS.",
               "- Entity overlap1801 is inherited P0A, not re-audited. No student IDs/demographics/VLE joins. Synthetic same-scenario categories share a timeline, not independent histories.",
               "- [Machine manifest](backtest-manifest.json) contains windows/counts/status, not held-out target values, predictions or residual arrays.",
               "- Q-004_RUBRIC_PENDING / AC-NFR-001_SUBMISSION_PENDING unchanged; cloud/publication DEFERRED.",
               "Actual pytest and SHA-256 evidence is appended only after execution; this generated design does not certify tests itself.",
               "TASK-203 NOT_RUN/NOT_ALLOWED. STOP_AFTER_TASK_202."]
    return {OUTPUTS[1]: "\n".join(backtest) + "\n", OUTPUTS[2]: "\n".join(calibration) + "\n",
            OUTPUTS[3]: "\n".join(leakage) + "\n"}


def run_pipeline(root: Path, output_root: Path | None = None):
    root = Path(root).resolve()
    output_root = Path(output_root).resolve() if output_root else root
    require(not any((output_root / p).exists() for p in OUTPUTS), "Refusing to overwrite existing artifacts")
    validate_plan((root / "specs/plan.md").read_text())
    data = load_design_data(root)
    paths = [features.OUTPUT, features.MANIFEST, "src/features/build.py", "config/simulation.yaml",
             "docs/metadata/module-domain.md", "specs/plan.md", "src/evaluation/splits.py"]
    manifest = build_manifest(data, {p: features.sha256(root / p) for p in paths})
    payloads = {OUTPUTS[0]: json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                **_reports(manifest)}
    for path, text in payloads.items():
        destination = output_root / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output-root", type=Path)
    args = parser.parse_args()
    manifest = run_pipeline(args.root, args.output_root)
    print(json.dumps({"folds": manifest["fold_count"], "origin_protocol_blocks": manifest["origin_protocol_blocks"],
                      "test": "LOCKED", "calibration": "NOT_ESTABLISHED"}))


if __name__ == "__main__":
    main()
