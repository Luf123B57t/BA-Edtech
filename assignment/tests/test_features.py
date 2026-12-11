"""TASK-201 only: no models/folds/raw-row reads or frozen-output writes."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest
from pandas.testing import assert_frame_equal

from src.features import build as fe
from src.data.clean import mapping_from_document

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def source():
    table = pq.read_table(ROOT / fe.SOURCE)
    meta = json.loads(table.schema.metadata[b"oulad_task103"])
    return table.to_pandas(), meta["calendar_config"]


@pytest.fixture(scope="session")
def mapping():
    return mapping_from_document(ROOT / "docs/metadata/module-domain.md")


@pytest.fixture(scope="session")
def categories(source, mapping):
    frame, calendar = source
    return fe.aggregate_categories(frame, mapping, calendar)


@pytest.fixture(scope="session")
def sequence(categories):
    frame = categories.copy()
    for domain, offset in [("STEM", 0), ("Social Sciences", 1000)]:
        mask = frame.published_domain.eq(domain)
        frame.loc[mask, fe.TARGET] = np.arange(1, mask.sum() + 1) + offset
    return frame


def ready(categories, cutoff="2024-12-31"):
    frame = fe.training_features(categories, cutoff)
    return frame.loc[frame.feature_ready].copy()


def test_e201_actual_category_snapshot_and_conservation(categories, source):
    frame, _ = source
    assert len(categories) == 2 * 1096 == 2192
    assert not categories.duplicated(fe.KEYS).any()
    assert categories[fe.TARGET].sum() == frame.enrollments.sum() == 62247
    assert categories.groupby("published_domain")[fe.TARGET].sum().to_dict() == {
        "STEM": 40314, "Social Sciences": 21933}
    assert pd.api.types.is_integer_dtype(categories[fe.TARGET])
    assert categories[fe.TARGET].ge(0).all()
    for domain, group in categories.groupby("published_domain"):
        assert pd.DatetimeIndex(group.date).equals(pd.date_range("2024-01-01", "2026-12-31"))
        assert group.member_count.eq(len(fe.MEMBERS[domain])).all()
    assert len(set().union(*map(set, fe.MEMBERS.values()))) == 7


def test_e201_calendar_event_or_and_provenance(categories, source):
    frame, calendar = source
    expected = frame.groupby(fe.KEYS)[list(fe.FLAGS)].any().reset_index()
    assert_frame_equal(categories[[*fe.KEYS, *fe.FLAGS]], expected)
    scheduled = fe.scheduled_flags(pd.date_range("2024-01-01", "2026-12-31"), calendar)
    assert scheduled.loc["2024-01-01", "holiday_flag"]
    assert scheduled.loc["2024-01-10", "campaign_flag"]
    assert scheduled.loc["2024-02-01", "semester_start_flag"]
    assert categories.provenance.eq("SYNTHETIC_CATEGORY_DERIVED").all()
    assert categories.published_domain_source.eq(fe.DOMAIN_SOURCE).all()


@pytest.mark.parametrize("defect", ["duplicate", "missing_member_day", "missing_module", "wrong_domain",
                                     "wrong_source", "negative", "fractional", "null", "bad_flag"])
def test_e201_reject_bad_source(source, mapping, defect):
    original, calendar = source
    frame = original.copy()
    if defect == "duplicate":
        frame = pd.concat([frame, frame.iloc[[0]]], ignore_index=True)
    elif defect == "missing_member_day":
        frame = frame.iloc[1:].copy()
    elif defect == "missing_module":
        frame = frame.loc[frame.course_code.ne("AAA")]
    elif defect == "wrong_domain":
        frame.loc[0, "published_domain"] = "STEM"
    elif defect == "wrong_source":
        frame.loc[0, "published_domain_source"] = "CSV"
    elif defect in {"negative", "fractional", "null"}:
        frame["enrollments"] = frame.enrollments.astype(float)
        frame.loc[0, "enrollments"] = {"negative": -1, "fractional": 0.5, "null": np.nan}[defect]
    elif defect == "bad_flag":
        frame.loc[0, "holiday_flag"] = not frame.loc[0, "holiday_flag"]
    with pytest.raises(fe.FeatureError):
        fe.aggregate_categories(frame, mapping, calendar)


def test_e201_duplicate_mapping_rejected(source, mapping):
    frame, calendar = source
    with pytest.raises(ValueError):
        fe.aggregate_categories(frame, pd.concat([mapping, mapping.iloc[[0]]]), calendar)


def test_e201_latent_diagnostics_do_not_change_category_features(source, mapping, categories):
    frame, calendar = source
    frame = frame.copy()
    for name in ["expected_rate", "noise_component", "trend_factor", "weekday_factor",
                 "semester_factor", "holiday_factor", "campaign_factor"]:
        frame[name] = 999999999.0
    assert_frame_equal(fe.aggregate_categories(frame, mapping, calendar), categories)
    assert not any("factor" in name or name in {"expected_rate", "noise_component"} for name in fe.NUMERIC)


def test_e201_historical_availability_and_warmup(categories):
    frame = fe.training_features(categories, "2024-12-31")
    assert len(frame) == 732 and frame.feature_ready.sum() == 676
    assert (frame.feature_as_of == frame.date - pd.Timedelta(days=1)).all()
    assert frame.loc[frame.date.eq("2024-01-01"), "weekday"].eq(0).all()
    assert frame.loc[frame.date.eq("2024-02-01"), "month"].eq(2).all()
    assert frame.loc[frame.date.eq("2024-01-01"), "lag_1"].isna().all()
    assert frame.loc[frame.date.eq("2024-01-28"), "rolling_mean_28"].isna().all()
    assert frame.loc[frame.date.eq("2024-01-29"), "feature_ready"].all()


def test_e201_unknown_historical_plan_is_missing_not_false(categories):
    frame = categories.copy()
    frame["event_known_at"] = pd.Timestamp("2024-03-01T00:00:00Z")
    built = fe.training_features(frame, "2024-03-03")
    assert built.loc[built.date.eq("2024-03-01"), list(fe.FLAGS)].isna().all().all()
    assert not built.loc[built.date.eq("2024-03-01"), "feature_ready"].any()
    assert built.loc[built.date.eq("2024-03-02"), list(fe.FLAGS)].notna().all().all()


def test_e201_member_schedule_available_only_after_latest_publication(source, mapping):
    frame, calendar = source
    frame = frame.copy()
    frame.loc[frame.course_code.eq("AAA"), "event_known_at"] = pd.Timestamp("2024-05-01T00:00:00Z")
    aggregate = fe.aggregate_categories(frame, mapping, calendar)
    social = aggregate.loc[aggregate.published_domain.eq("Social Sciences")]
    stem = aggregate.loc[aggregate.published_domain.eq("STEM")]
    assert social.event_known_at.eq(pd.Timestamp("2024-05-01T00:00:00Z")).all()
    assert stem.event_known_at.eq(pd.Timestamp("2023-01-01T00:00:00Z")).all()


@pytest.mark.parametrize("poison", ["large", "missing", "text"])
def test_e202_future_target_perturbation_cannot_change_feature_path(categories, poison):
    origin = pd.Timestamp("2024-12-31")
    original_path = fe.recursive_feature_path(categories, origin, 35, lambda x: x.lag_7.to_numpy())
    original_train = fe.training_features(categories, origin)
    changed = categories.copy()
    changed[fe.TARGET] = changed[fe.TARGET].astype(object)
    changed.loc[changed.date.gt(origin), fe.TARGET] = {
        "large": 99999999, "missing": np.nan, "text": "DO_NOT_READ_FUTURE"}[poison]
    actual_path = fe.recursive_feature_path(changed, origin, 35, lambda x: x.lag_7.to_numpy())
    assert_frame_equal(actual_path, original_path)
    assert_frame_equal(fe.training_features(changed, origin), original_train)
    assert actual_path.history_max_actual_date.eq(origin).all()


def test_e202_recursive_lags_use_prior_predictions_and_no_category_mixing(sequence):
    result = fe.recursive_feature_path(sequence, "2024-01-30", 8, lambda x: x.lag_1.to_numpy() + 10)
    stem = result.loc[result.published_domain.eq("STEM")].reset_index(drop=True)
    social = result.loc[result.published_domain.eq("Social Sciences")].reset_index(drop=True)
    assert stem.lag_1.tolist() == [30, 40, 50, 60, 70, 80, 90, 100]
    assert stem.prediction.tolist() == [40, 50, 60, 70, 80, 90, 100, 110]
    assert stem.loc[7, "lag_7"] == 40
    assert stem.loc[1, "rolling_mean_7"] == pytest.approx(205 / 7)
    assert np.array_equal(social.lag_1 - stem.lag_1, np.full(8, 1000))
    assert fe.TARGET not in result and "expected_rate" not in result


def test_e202_schedule_known_at_original_origin_not_later_step(categories):
    frame = categories.copy()
    frame.loc[frame.date.eq("2025-01-02"), "event_known_at"] = pd.Timestamp("2025-01-01T00:00:00Z")
    with pytest.raises(fe.FeatureError, match="Schedule unknown at origin"):
        fe.recursive_feature_path(frame, "2024-12-31", 2, lambda x: x.lag_1.to_numpy())


@pytest.mark.parametrize("failure", ["short_history", "gap", "past_null", "future_calendar"])
def test_e202_missing_history_never_backfilled(categories, failure):
    frame = categories.copy()
    origin, horizon = "2024-12-31", 2
    if failure == "short_history":
        origin = "2024-01-10"
    elif failure == "gap":
        frame = frame.loc[frame.date.ne("2024-12-20")]
    elif failure == "past_null":
        frame.loc[frame.date.eq("2024-12-30"), fe.TARGET] = np.nan
    elif failure == "future_calendar":
        origin = "2026-12-31"
    with pytest.raises(fe.FeatureError):
        fe.recursive_feature_path(frame, origin, horizon, lambda x: x.lag_1.to_numpy())


@pytest.mark.parametrize("bad", [-1, np.nan, np.inf])
def test_e202_invalid_recursive_prediction_rejected(categories, bad):
    with pytest.raises(fe.FeatureError, match="Invalid recursive predictions"):
        fe.recursive_feature_path(categories, "2024-12-31", 2, lambda x: np.full(len(x), bad))


def test_e203_hand_calculated_shifted_lags_and_rolling(sequence):
    frame = fe.training_features(sequence, "2024-02-02")
    stem = frame.loc[frame.published_domain.eq("STEM") & frame.date.eq("2024-01-31")].iloc[0]
    assert stem[fe.TARGET] == 31
    assert [stem[f"lag_{n}"] for n in fe.LAGS] == [30, 24, 17, 3]
    assert stem.rolling_mean_7 == 27
    assert stem.rolling_mean_28 == 16.5
    social = frame.loc[frame.published_domain.eq("Social Sciences") & frame.date.eq("2024-01-31")].iloc[0]
    assert social.rolling_mean_7 == 1027
    changed = sequence.copy()
    changed.loc[changed.date.eq("2024-01-31"), fe.TARGET] += 50000
    actual = fe.training_features(changed, "2024-02-02")
    keys = actual.date.eq("2024-01-31")
    assert_frame_equal(actual.loc[keys, list(fe.NUMERIC)], frame.loc[keys, list(fe.NUMERIC)])


def test_e203_scenarios_are_separate(sequence):
    other = sequence.copy()
    other.scenario_id = "OTHER"
    other[fe.TARGET] += 10000
    frame = fe.training_features(pd.concat([sequence, other], ignore_index=True), "2024-02-02")
    pair = frame.loc[frame.published_domain.eq("STEM") & frame.date.eq("2024-01-31")]
    assert dict(zip(pair.scenario_id, pair.lag_1)) == {"SIM_42_MAIN": 30, "OTHER": 10030}


def test_e204_train_only_encoder_with_explicit_unseen_policy(categories):
    train = ready(categories)
    stem = train.loc[train.published_domain.eq("STEM")]
    social = train.loc[train.published_domain.eq("Social Sciences")]
    strict = fe.FeaturePreprocessor().fit(stem, "2024-12-31")
    assert strict.categories == ("STEM",)
    with pytest.raises(fe.FeatureError, match="Unseen training category"):
        strict.transform(social, as_of="2024-12-31")
    tolerant = fe.FeaturePreprocessor(unseen_policy="indicator").fit(stem, "2024-12-31")
    encoded = tolerant.transform(social, as_of="2024-12-31")
    assert encoded.domain_unseen.eq(1).all() and encoded.domain_STEM.eq(0).all()
    assert tolerant.categories == ("STEM",)


def test_e204_simulated_category_cannot_enter_published_namespace(categories):
    train = ready(categories)
    fitted = fe.FeaturePreprocessor(unseen_policy="indicator").fit(train, "2024-12-31")
    train = train.copy()
    train.published_domain = "SIM_CAT_01"
    with pytest.raises(fe.FeatureError, match="namespace"):
        fitted.transform(train, as_of="2024-12-31")


def test_e205_standard_scaler_hand_calculation_and_fixed_fit(sequence):
    train = ready(sequence, "2024-02-02")
    train = train.loc[train.published_domain.eq("STEM") & train.date.le("2024-01-31")]
    fitted = fe.FeaturePreprocessor("standard").fit(train, "2024-01-31")
    assert train.lag_1.tolist() == [28, 29, 30]
    assert fitted.mean.lag_1 == 29
    assert fitted.scale.lag_1 == pytest.approx(np.sqrt(2 / 3))
    actual = fitted.transform(train, as_of="2024-01-31")
    assert actual.lag_1.mean() == pytest.approx(0)
    before = json.dumps(fitted.manifest(), sort_keys=True)
    later = fe.recursive_feature_path(sequence, "2024-01-31", 2, lambda x: x.lag_1.to_numpy() + 1000)
    later = later.loc[later.published_domain.eq("STEM")]
    fitted.transform(later, as_of="2024-01-31")
    assert json.dumps(fitted.manifest(), sort_keys=True) == before
    assert np.isfinite(actual.to_numpy()).all()
    assert fitted.scale.month == 1  # Constant training feature has safe scale.


def test_e205_tree_identity_and_label_diagnostics_excluded(categories):
    train = ready(categories)
    fitted = fe.FeaturePreprocessor("identity").fit(train, "2024-12-31")
    actual = fitted.transform(train, as_of="2024-12-31")
    assert np.array_equal(actual[list(fe.NUMERIC)], train[list(fe.NUMERIC)].astype(float))
    changed = train.copy()
    changed[fe.TARGET] = -999999
    changed["expected_rate"] = 999999
    changed["noise_component"] = 999999
    changed["campaign_factor"] = 999999
    assert_frame_equal(fitted.transform(changed, as_of="2024-12-31"), actual)
    assert not {fe.TARGET, "expected_rate", "noise_component", "campaign_factor"}.intersection(actual)


def test_e205_reject_fit_after_training_cutoff(categories):
    with pytest.raises(fe.FeatureError, match="post-cutoff"):
        fe.FeaturePreprocessor("standard").fit(ready(categories), "2024-06-30")


def test_e205_failed_refit_preserves_cutoff_and_parameters(categories):
    train = ready(categories)
    fitted = fe.FeaturePreprocessor("standard").fit(train, "2024-12-31")
    before = json.dumps(fitted.manifest(), sort_keys=True)
    with pytest.raises(fe.FeatureError, match="post-cutoff"):
        fitted.fit(train, "2024-06-30")
    assert json.dumps(fitted.manifest(), sort_keys=True) == before
    with pytest.raises(fe.FeatureError, match="fitted after"):
        fitted.transform(ready(categories, "2024-06-30"), as_of="2024-06-30")


def test_e205_reject_transform_fitted_after_origin(categories):
    fitted = fe.FeaturePreprocessor("standard").fit(ready(categories), "2024-12-31")
    with pytest.raises(fe.FeatureError, match="fitted after"):
        fitted.transform(ready(categories, "2024-06-30"), as_of="2024-06-30")


def test_e205_reject_future_feature_availability_and_missing_features(categories):
    train = ready(categories)
    fitted = fe.FeaturePreprocessor().fit(train, "2024-12-31")
    unavailable = train.copy()
    unavailable.feature_as_of = pd.Timestamp("2025-01-01")
    with pytest.raises(fe.FeatureError, match="not available"):
        fitted.transform(unavailable, as_of="2024-12-31")
    cold = fe.training_features(categories, "2024-01-20")
    with pytest.raises(fe.FeatureError, match="Missing features"):
        fe.FeaturePreprocessor().fit(cold, "2024-01-20")


def test_actual_pipeline_roundtrip_lineage_determinism_and_no_overwrite(tmp_path):
    one, two = tmp_path / "one", tmp_path / "two"
    first = fe.run_pipeline(ROOT, one)
    second = fe.run_pipeline(ROOT, two)
    assert first == second
    assert fe.sha256(one / fe.OUTPUT) == fe.sha256(two / fe.OUTPUT)
    assert fe.sha256(one / fe.MANIFEST) == fe.sha256(two / fe.MANIFEST)
    table = pq.read_table(one / fe.OUTPUT)
    metadata = json.loads(table.schema.metadata[b"oulad_task201"])
    assert table.num_rows == 2192 and metadata["total"] == 62247
    assert metadata["source_sha256"] == fe.SOURCE_SHA256
    assert metadata["members"] == {k: list(v) for k, v in fe.MEMBERS.items()}
    assert first["schema"] == {f.name: str(f.type) for f in table.schema}
    assert "observed" not in table.column_names and "course_code" not in table.column_names
    with pytest.raises(fe.FeatureError, match="overwrite"):
        fe.run_pipeline(ROOT, one)


def test_source_hash_mismatch_fails_before_any_write(tmp_path):
    src = tmp_path / fe.SOURCE
    src.parent.mkdir(parents=True)
    src.write_bytes(b"tampered")
    with pytest.raises(fe.FeatureError, match="SHA-256"):
        fe.run_pipeline(tmp_path)
    assert not (tmp_path / fe.OUTPUT).exists()
