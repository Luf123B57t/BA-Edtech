"""TASK-201: category targets and features available at a declared origin.

No model fitting, fold construction, raw-row reads or frozen-artifact writes.
Historical features use d-1; recursive features keep the original origin fixed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from src.data.clean import (DOMAINS, DOMAIN_SOURCE, MAPPING_VERSION,
                            SYNTHETIC_TYPES, mapping_from_document)

VERSION = "TASK201-category-v1"
SOURCE = "data/processed/synthetic-enrollment-clean.parquet"
SOURCE_SHA256 = "9f56ee6ce4e0cc39ae0c276ad304c89be89c5c2b2a59a848dac1cab331a724e6"
OUTPUT = "data/features/category-enrollment.parquet"
MANIFEST = "reports/features-manifest.json"
KEYS = ["scenario_id", "published_domain", "date"]
SERIES = KEYS[:2]
TARGET = "category_enrollments"
FLAGS = ("semester_start_flag", "semester_end_flag", "holiday_flag", "campaign_flag")
LAGS = (1, 7, 14, 28)
WINDOWS = (7, 28)
NUMERIC = ("weekday", "month", "time_index", *FLAGS,
           *(f"lag_{n}" for n in LAGS), *(f"rolling_mean_{n}" for n in WINDOWS))
MEMBERS = {d: tuple(c for c, domain in DOMAINS.items() if domain == d)
           for d in sorted(set(DOMAINS.values()))}


class FeatureError(ValueError):
    """An input or availability contract failed; never silently fill it."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise FeatureError(message)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def day(value) -> pd.Timestamp:
    value = pd.Timestamp(value)
    require(not pd.isna(value) and value.tzinfo is None and value == value.normalize(),
            "Use a timezone-naive calendar day; as_of means its UTC end-of-day")
    return value


def end_of_day(value) -> pd.Timestamp:
    return day(value).tz_localize("UTC") + pd.Timedelta(days=1) - pd.Timedelta(nanoseconds=1)


def _targets(values: pd.Series) -> pd.Series:
    require(not pd.api.types.is_bool_dtype(values.dtype), "Boolean target")
    try:
        numeric = pd.to_numeric(values, errors="raise")
    except (ValueError, TypeError) as exc:
        raise FeatureError("Target must be numeric") from exc
    require(not numeric.isna().any() and np.isfinite(numeric).all(), "Missing/nonfinite target")
    require((numeric >= 0).all() and (numeric == np.floor(numeric)).all(),
            "Target must be nonnegative integer counts")
    require((numeric <= np.iinfo(np.int64).max).all(), "Target overflow")
    return numeric.astype("int64")


def scheduled_flags(dates: pd.DatetimeIndex, calendar: dict) -> pd.DataFrame:
    """Use only the published scenario schedule, never expected rates/cohort volumes."""
    values = {flag: np.zeros(len(dates), dtype=bool) for flag in FLAGS}
    for year in range(dates.min().year - 1, dates.max().year + 2):
        for md in calendar["term_start_month_days"]:
            delta = (dates - pd.Timestamp(f"{year}-{md}")).days.to_numpy()
            lo, hi = calendar["semester_start_window"]
            values[FLAGS[0]] |= (delta >= lo) & (delta <= hi)
            lo, hi = calendar["semester_end_window"]
            offset = delta - calendar["semester_duration_days"]
            values[FLAGS[1]] |= (offset >= lo) & (offset <= hi)
        for md in calendar["campaign_month_days"]:
            delta = (dates - pd.Timestamp(f"{year}-{md}")).days.to_numpy()
            values[FLAGS[3]] |= (delta >= 0) & (delta < calendar["campaign_duration_days"])
    values[FLAGS[2]] = np.isin(dates.strftime("%m-%d"), calendar["holiday_month_days"])
    return pd.DataFrame(values, index=dates)


def aggregate_categories(frame: pd.DataFrame, mapping: pd.DataFrame,
                         calendar: dict) -> pd.DataFrame:
    """Validate membership first, then conserve all source counts exactly once."""
    needed = ["scenario_id", "course_code", "published_domain", "date", "enrollments",
              "coverage_status", "provenance", "published_domain_source",
              "module_domain_mapping_version", "event_known_at", *FLAGS]
    require(set(needed).issubset(frame), "Source schema incomplete")
    from src.data.clean import validate_mapping
    validate_mapping(mapping)
    data = frame[needed].copy()  # Explicit allowlist excludes all latent diagnostics.
    require(not data.isna().any().any(), "Null source field")
    require(not data.duplicated(["scenario_id", "course_code", "date"]).any(), "Duplicate source key")
    require(data.date.map(day).equals(data.date), "Invalid calendar date")
    require(data.coverage_status.eq("COMPLETE").all() and data.provenance.eq("SYNTHETIC").all(),
            "Only complete synthetic scenario rows are accepted")
    expected = mapping.set_index("course_code").published_domain
    require(data.course_code.isin(expected.index).all(), "Unknown module")
    require(data.published_domain.eq(data.course_code.map(expected)).all(), "Mapping conflict")
    require(data.published_domain_source.eq(DOMAIN_SOURCE).all()
            and data.module_domain_mapping_version.eq(MAPPING_VERSION).all(), "Mapping provenance conflict")
    data["enrollments"] = _targets(data.enrollments)
    schedule = scheduled_flags(pd.DatetimeIndex(sorted(data.date.unique())), calendar)
    for flag in FLAGS:
        require(pd.api.types.is_bool_dtype(data[flag]), "Invalid flag type")
        require(data[flag].eq(data.date.map(schedule[flag])).all(), "Flag differs from published schedule")
    require(data.event_known_at.dt.tz is not None, "Missing event publication timezone")
    known = pd.Timestamp(calendar["schedule_known_at"])
    require(known.tzinfo is not None, "Missing schedule publication timezone")
    data["event_known_at"] = data.event_known_at.map(lambda t: max(t, known))
    for _, scenario in data.groupby("scenario_id", sort=True):
        dates = pd.date_range(scenario.date.min(), scenario.date.max(), freq="D")
        require(set(scenario.course_code) == set(DOMAINS), "Missing member module")
        sizes = scenario.groupby("date").size()
        require(sizes.index.equals(dates) and sizes.eq(7).all(), "Missing member/day; no zero fill")
    # Python integer sums make overflow observable before casting to int64.
    grouped = data.groupby(KEYS, sort=True, observed=True)
    result = grouped.agg(category_enrollments=("enrollments", lambda v: sum(map(int, v))),
                         member_count=("course_code", "size"),
                         event_known_at=("event_known_at", "max"),
                         **{flag: (flag, "any") for flag in FLAGS}).reset_index()
    result[TARGET] = _targets(result[TARGET])
    require(result.member_count.eq(result.published_domain.map({k: len(v) for k, v in MEMBERS.items()})).all(),
            "Category membership count conflict")
    require(sum(map(int, result[TARGET])) == sum(map(int, data.enrollments)), "Count conservation failed")
    result["time_index"] = (result.date - data.date.min()).dt.days.astype("int64")
    result["provenance"] = "SYNTHETIC_CATEGORY_DERIVED"
    result["published_domain_source"] = DOMAIN_SOURCE
    result["module_domain_mapping_version"] = MAPPING_VERSION
    return result.sort_values(KEYS).reset_index(drop=True)


def _calendar_rows(categories: pd.DataFrame) -> pd.DataFrame:
    """Validate identifiers/calendar without reading any target values."""
    cols = [*KEYS, "time_index", "event_known_at", *FLAGS]
    require(set(cols).issubset(categories), "Category schema incomplete")
    rows = categories[cols].copy()
    require(not rows.isna().any().any() and not rows.duplicated(KEYS).any(), "Null/duplicate calendar key")
    require(rows.published_domain.isin(MEMBERS).all(), "Unknown domain; SIM_CAT is not a published domain")
    for _, group in rows.groupby(SERIES):
        dates = pd.DatetimeIndex(group.date.sort_values())
        require(dates.equals(pd.date_range(dates.min(), dates.max(), freq="D")), "Calendar gap")
    return rows


def training_features(categories: pd.DataFrame, cutoff) -> pd.DataFrame:
    """Historical supervised rows; each row d only sees targets through d-1.

    Filter at cutoff BEFORE touching targets. Keep cold-start/unknown-plan NaN
    with feature_ready=False, so callers must explicitly select eligible rows.
    """
    cutoff = day(cutoff)
    calendar = _calendar_rows(categories)
    mask = categories.date <= cutoff
    rows = calendar.loc[mask].copy()
    rows[TARGET] = _targets(categories.loc[mask, TARGET])
    rows = rows.sort_values(KEYS).reset_index(drop=True)
    rows["weekday"] = rows.date.dt.dayofweek.astype("int64")
    rows["month"] = rows.date.dt.month.astype("int64")
    rows["feature_as_of"] = rows.date - pd.Timedelta(days=1)
    available = rows.event_known_at <= rows.feature_as_of.map(end_of_day)
    for flag in FLAGS:
        rows[flag] = rows[flag].astype(float).where(available)
    grouped = rows.groupby(SERIES, sort=False)[TARGET]
    for lag in LAGS:
        rows[f"lag_{lag}"] = grouped.shift(lag)
    for window in WINDOWS:
        rows[f"rolling_mean_{window}"] = grouped.transform(
            lambda s: s.shift(1).rolling(window, min_periods=window).mean())
    rows["feature_ready"] = rows[list(NUMERIC)].notna().all(axis=1)
    return rows


def recursive_feature_path(categories: pd.DataFrame, as_of, horizon_days: int,
                           predict_step: Callable[[pd.DataFrame], np.ndarray]) -> pd.DataFrame:
    """Build a feature path with a caller's predictions; this does not fit a model.

    Future targets can be absent/poisoned: only the prefix <=as_of is read.
    Every future calendar/event feature must be known at the ORIGINAL origin.
    """
    origin = day(as_of)
    require(type(horizon_days) is int and 1 <= horizon_days <= 56, "Feature horizon must be 1..56")
    calendar = _calendar_rows(categories)
    prefix = categories.loc[categories.date <= origin, [*KEYS, TARGET]].copy()
    prefix[TARGET] = _targets(prefix[TARGET])
    states = {}
    for key, group in prefix.groupby(SERIES):
        ordered = group.sort_values("date")
        require(ordered.date.max() == origin and len(ordered) >= max(*LAGS, *WINDOWS),
                "Insufficient actual history at origin")
        states[key] = list(ordered[TARGET].astype(float))
    require(set(states) == set(map(tuple, calendar[SERIES].drop_duplicates().to_numpy())),
            "Series missing at origin")
    output = []
    for step in range(1, horizon_days + 1):
        target_day = origin + pd.Timedelta(days=step)
        plan = calendar.loc[calendar.date.eq(target_day)].sort_values(SERIES)
        require(len(plan) == len(states), "Future calendar unavailable; no extrapolation")
        require((plan.event_known_at <= end_of_day(origin)).all(), "Schedule unknown at origin")
        batch = []
        for _, row in plan.iterrows():
            state = states[(row.scenario_id, row.published_domain)]
            record = {key: row[key] for key in [*KEYS, "time_index", *FLAGS]}
            record.update(weekday=target_day.dayofweek, month=target_day.month,
                          feature_as_of=origin, horizon_day=step,
                          history_max_actual_date=origin, feature_ready=True)
            record.update({f"lag_{n}": state[-n] for n in LAGS})
            record.update({f"rolling_mean_{n}": float(np.mean(state[-n:])) for n in WINDOWS})
            batch.append(record)
        features = pd.DataFrame(batch)
        predictions = np.asarray(predict_step(features.copy()), dtype=float)
        require(predictions.shape == (len(features),) and np.isfinite(predictions).all()
                and (predictions >= 0).all(), "Invalid recursive predictions")
        features["prediction"] = predictions
        for row, value in zip(batch, predictions):
            states[(row["scenario_id"], row["published_domain"])].append(float(value))
        output.append(features)
    return pd.concat(output, ignore_index=True)


class FeaturePreprocessor:
    """Train-only one-hot + optional numeric standardization, no target input.

    Explicit cutoff/availability checks prevent using a later fitted transform
    at an earlier origin. Only the named predictor allowlist is ever read.
    """
    def __init__(self, scaling: str = "identity", unseen_policy: str = "error"):
        require(scaling in {"identity", "standard"}, "Unknown scaling")
        require(unseen_policy in {"error", "indicator"}, "Unknown unseen policy")
        self.scaling = scaling
        self.unseen_policy = unseen_policy
        self.fitted = False

    def _numeric(self, frame: pd.DataFrame) -> pd.DataFrame:
        require(frame.published_domain.isin(MEMBERS).all(), "Invalid published-domain namespace")
        require(frame.feature_ready.all(), "Missing features; do not silently impute")
        values = frame[list(NUMERIC)].astype(float)
        require(np.isfinite(values.to_numpy()).all(), "Nonfinite predictor")
        return values

    def fit(self, train: pd.DataFrame, cutoff) -> "FeaturePreprocessor":
        cutoff = day(cutoff)
        require(len(train) > 0 and train.date.max() <= cutoff, "Fit contains post-cutoff rows")
        require((train.feature_as_of <= cutoff).all(), "Fit availability exceeds cutoff")
        values = self._numeric(train)
        categories = tuple(sorted(train.published_domain.unique()))
        mean = values.mean() if self.scaling == "standard" else values.mean() * 0
        scale = values.std(ddof=0).replace(0, 1) if self.scaling == "standard" else values.mean() * 0 + 1
        # Commit together only after validation/calculation succeeds. A rejected
        # refit must not relabel old learned parameters with an earlier cutoff.
        self.cutoff, self.categories, self.mean, self.scale = cutoff, categories, mean, scale
        self.fit_rows = len(train)
        self.fitted = True
        return self

    def transform(self, frame: pd.DataFrame, *, as_of) -> pd.DataFrame:
        require(self.fitted, "Fit preprocessor first")
        origin = day(as_of)
        require(self.cutoff <= origin, "Transform fitted after forecast origin")
        require((frame.feature_as_of <= origin).all(), "Features not available at origin")
        values = self._numeric(frame)
        unknown = ~frame.published_domain.isin(self.categories)
        require(self.unseen_policy == "indicator" or not unknown.any(), "Unseen training category")
        result = (values - self.mean) / self.scale
        for category in self.categories:
            result[f"domain_{category}"] = frame.published_domain.eq(category).astype(float)
        if self.unseen_policy == "indicator":
            result["domain_unseen"] = unknown.astype(float)
        return result

    def manifest(self) -> dict:
        require(self.fitted, "Fit preprocessor first")
        return {"scaling": self.scaling, "unseen_policy": self.unseen_policy,
                "categories": list(self.categories), "fit_rows": self.fit_rows,
                "fit_cutoff": str(self.cutoff.date()), "numeric_features": list(NUMERIC),
                "mean": self.mean.to_dict(), "scale": self.scale.to_dict(),
                "fit_policy": "TRAIN_ONLY_EXPLICIT_CUTOFF;NO_LABEL_OR_LATENT_FIELDS"}


def run_pipeline(root: Path, output_root: Path | None = None) -> dict:
    """Write only a new category artifact and a reproducible feature contract."""
    root = Path(root).resolve()
    output_root = Path(output_root).resolve() if output_root else root
    destinations = [output_root / p for p in (OUTPUT, MANIFEST)]
    require(not any(p.exists() for p in destinations), "Refusing to overwrite existing outputs")
    source_hash = sha256(root / SOURCE)
    require(source_hash == SOURCE_SHA256, "Clean synthetic SHA-256 mismatch")
    table = pq.read_table(root / SOURCE)
    require({f.name: str(f.type) for f in table.schema} == SYNTHETIC_TYPES, "Frozen schema mismatch")
    require(table.num_rows == 7672, "Frozen row count mismatch")
    meta = table.schema.metadata or {}
    require(b"oulad_task103" in meta and b"oulad_task106" in meta, "Missing provenance metadata")
    upstream = json.loads(meta[b"oulad_task103"])
    require(sha256(root / "config/simulation.yaml") == upstream["config_sha256"], "Frozen config hash mismatch")
    mapping = mapping_from_document(root / "docs/metadata/module-domain.md")
    categories = aggregate_categories(table.to_pandas(), mapping, upstream["calendar_config"])
    require(len(categories) == 2192 and categories[TARGET].sum() == 62247, "Snapshot totals mismatch")
    require(categories.date.min() == pd.Timestamp("2024-01-01")
            and categories.date.max() == pd.Timestamp("2026-12-31"), "Snapshot dates mismatch")
    contract = {
        "version": VERSION, "target": TARGET, "grain": KEYS,
        "provenance": "SYNTHETIC_CATEGORY_DERIVED_NOT_OBSERVED_OU",
        "source_path": SOURCE, "source_sha256": source_hash,
        "config_sha256": upstream["config_sha256"],
        "mapping_sha256": sha256(root / "docs/metadata/module-domain.md"),
        "builder_sha256": sha256(root / "src/features/build.py"),
        "published_domain_source": DOMAIN_SOURCE, "mapping_version": MAPPING_VERSION,
        "members": MEMBERS, "rows": len(categories), "total": int(categories[TARGET].sum()),
        "numeric_predictors": list(NUMERIC), "categorical_predictor": "published_domain",
        "event_aggregation": "OR across all members; flags checked against published scenario schedule",
        "event_availability": "MAX(member event_known_at, schedule_known_at)<=origin UTC end-of-day",
        "as_of": "End-of-day; historical d uses d-1; recursive keeps original origin fixed",
        "history_policy": "lags1/7/14/28;rolling_mean7/28 after shift1;never read actual after origin",
        "missing_policy": "Fail gaps/member/null targets; cold-start/unknown plans not ready; no imputation",
        "encoding_policy": "Train-only one-hot; unseen error default/explicit indicator; reject SIM_CAT",
        "scaling_policy": "Train-only standard ddof0/std0->1 if needed; tree identity",
        "excluded_predictors": ["expected_rate", "noise_component", "*_factor", "future actual target",
                                "cohort base_volume/profile/normalizer", "student identifiers/demographics"],
        "observed_policy": "Relative runs remain separate diagnostics; never join to synthetic calendar",
        "downstream_issues": ["FE-CAT-01: category-aware metric/eligibility review before TASK-202+",
                              "FE-CAT-02: no category-to-course staffing or staff pooling"],
        "gate": "G6_INTERNAL_APPROVED_FOR_TASK_201;SUBMISSION_ACCEPTANCE_PENDING",
    }
    output = pa.Table.from_pandas(categories, preserve_index=False)
    metadata = dict(output.schema.metadata or {})
    metadata[b"oulad_task201"] = json.dumps(contract, sort_keys=True).encode()
    output = output.replace_schema_metadata(metadata)
    destinations[0].parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(output, destinations[0], compression="snappy", version="2.6")
    contract["output_path"] = OUTPUT
    contract["output_sha256"] = sha256(destinations[0])
    contract["schema"] = {f.name: str(f.type) for f in output.schema}
    destinations[1].parent.mkdir(parents=True, exist_ok=True)
    destinations[1].write_text(json.dumps(contract, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    return contract


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output-root", type=Path, help="New destination root, also useful for replay")
    args = parser.parse_args()
    result = run_pipeline(args.root, args.output_root)
    print(json.dumps({k: result[k] for k in ("rows", "total", "output_path", "output_sha256")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
