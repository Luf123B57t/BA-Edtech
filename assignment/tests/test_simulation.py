"""Focused TASK-103 only: no raw content scan, no TASK-102 rerun."""

import copy
import json
import re
from datetime import datetime
from pathlib import Path
from shutil import copyfile

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

from src.data.audit import ContractError, sha256
from src.data.aggregate import TARGET
from src.data.simulate import (DIAGNOSTICS, DOMAINS, DOMAIN_SOURCE, DOMAIN_VERSION, EFFECTS, OUTPUT,
                               calibrate, canonical_hash, cohort_starts, enrich_domains, factors,
                               freeze, generate, load_settings, run_pipeline, sensitivity_2014, verify_observed)


ROOT = Path(__file__).resolve().parents[1]
TASK102_HASHES = {
    "src/data/aggregate.py": "c60017e97163fad9890e8ce656f15a691041d25ea10e2a84ea37f2303e534075",
    "src/data/audit.py": "077fda76ccc68517c0ec79e26274491700c53f8a4b5cb7b6ac4e05945f638777",
    "tests/test_audit_snapshots.py": "c634e4ef2a187e058c0cdc069a7c392d0c3aef6c5c80b2eff8bac755fab0cd2d",
    "data/derived/observed-enrollment.parquet": "2765d1963b2fb2804f1238ea26d7ff77fb52d05fbd0c0394a90a4aba56b45b9c",
    "docs/data-contracts.md": "5bc03621ab8c1504534c36df47646a354ecd9d0ccf4434e13d80ce467d1f1d0b",
    "reports/source-manifest.md": "0b6d1562a27d00856e93755cddb7b525c53309baa7e5ca0b183aacc707057769",
}


@pytest.fixture(scope="session")
def protected_inputs(private_inputs):
    text = (ROOT / "specs/data-audit.md").read_text()
    hashes = dict(re.findall(r"\| `(archive/[^`]+)` \| `([0-9a-f]{64})` \|", text))
    hashes["EdTech_Enrollment_Forecasting_Project_Announcement (1).pdf"] = re.search(
        r"\| PDF, [^|]+\| `([0-9a-f]{64})`", text).group(1)
    assert len(hashes) == 8
    hashes.update(TASK102_HASHES)
    assert {path: sha256(ROOT / path) for path in hashes} == hashes
    yield
    assert {path: sha256(ROOT / path) for path in hashes} == hashes


@pytest.fixture(scope="session")
def observed(protected_inputs):
    return verify_observed(ROOT)


@pytest.fixture(scope="session")
def simulation_root(tmp_path_factory, protected_inputs):
    staged = tmp_path_factory.mktemp("simulation")
    for name in ("archive/courses.csv", "archive/studentRegistration.csv",
                 "data/derived/observed-enrollment.parquet", "reports/source-manifest.md",
                 "config/simulation.yaml", "src/data/simulate.py"):
        destination = staged / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        copyfile(ROOT / name, destination)
    return staged


@pytest.fixture(scope="session")
def pipeline(simulation_root):
    return run_pipeline(simulation_root)


@pytest.fixture(scope="session")
def state(pipeline, simulation_root):
    settings = load_settings(ROOT / "config/simulation.yaml")
    table = pq.read_table(simulation_root / OUTPUT)
    return settings, settings["frozen_calibration"]["payload"]["calibration"], table.to_pandas(), json.loads(
        table.schema.metadata[b"oulad_task103"])


def test_input_hash_metadata_schema_reconciliation(observed):
    frame, sources = observed
    assert len(frame) == 5951 and frame[TARGET].sum() == sources["dated_count"] == 32548
    assert sources["undated_count"] == 45
    assert frame.undated_count.sum() != 45  # repeated daily property is NOT an additive quarantine total
    assert sources["observed_sha256"] == TASK102_HASHES["data/derived/observed-enrollment.parquet"]


def test_bad_input_hash_rejected_before_parquet_read(tmp_path, monkeypatch):
    (tmp_path / "data/derived").mkdir(parents=True)
    (tmp_path / "reports").mkdir()
    (tmp_path / "reports/source-manifest.md").write_text((ROOT / "reports/source-manifest.md").read_text())
    (tmp_path / "data/derived/observed-enrollment.parquet").write_bytes(b"bad bytes")
    def forbidden(*args, **kwargs):
        pytest.fail("must verify digest before reading Parquet")
    monkeypatch.setattr(pq, "read_table", forbidden)
    with pytest.raises(ContractError, match="SHA256"):
        verify_observed(tmp_path)


@pytest.mark.parametrize("failure", ["metadata", "schema", "dated_count"])
def test_input_contract_tampering_rejected(tmp_path, failure):
    import hashlib
    import pyarrow as pa
    table = pq.read_table(ROOT / "data/derived/observed-enrollment.parquet")
    if failure == "metadata":
        table = table.replace_schema_metadata({})
    elif failure == "schema":
        table = table.drop(["missing_day_mask"])
    else:
        counts = table["recorded_known_date_signups"].to_pylist()
        counts[0] += 1
        table = table.set_column(table.schema.get_field_index(TARGET), TARGET, pa.array(counts))
    path = tmp_path / "data/derived/observed-enrollment.parquet"
    path.parent.mkdir(parents=True)
    pq.write_table(table, path)
    (tmp_path / "reports").mkdir()
    (tmp_path / "reports/source-manifest.md").write_text("SHA256=" + hashlib.sha256(path.read_bytes()).hexdigest())
    with pytest.raises(ContractError):
        verify_observed(tmp_path)


def test_shape_dates_target_schema_and_provenance(state, pipeline):
    settings, calibration, frame, meta = state
    assert len(frame) == pipeline["rows"] == 7672 and len(frame.columns) == 27
    assert not frame.duplicated(["scenario_id", "course_code", "date"]).any()
    assert not frame.duplicated(["course_code", "date"]).any()
    for _, group in frame.groupby("course_code"):
        assert group.date.tolist() == pd.date_range("2024-01-01", "2026-12-31").tolist()
        assert group.time_index.tolist() == list(range(1096))
    assert frame.enrollments.dtype == "int64" and frame.enrollments.ge(0).all()
    assert np.isfinite(frame.expected_rate).all() and frame.expected_rate.ge(0).all()
    assert frame.coverage_status.eq("COMPLETE").all() and frame.provenance.eq("SYNTHETIC").all()
    assert frame.scenario_group.isna().all()
    assert set(meta["field_provenance"]) == set(frame.columns)
    assert set(meta["feature_allowlist"]) <= set(frame.columns)
    assert not DIAGNOSTICS.intersection(meta["feature_allowlist"])
    assert "enrollments" not in meta["feature_allowlist"] and "id_student" not in frame.columns
    assert frame.event_known_at.le(pd.Timestamp("2024-01-01", tz="UTC")).all()
    assert str(frame.event_known_at.dtype) == "datetime64[ns, UTC]"
    assert frame.module_domain_mapping_version.eq(DOMAIN_VERSION).all()
    assert frame.published_domain_source.eq(DOMAIN_SOURCE).all()
    assert meta["time_basis"] == "ASSUMED_CALENDAR"


def test_2013_only_parameters_ccc_pool_and_profile_realism(observed, state):
    frame, sources = observed
    settings, calibration, output, meta = state
    train = frame.loc[frame.code_presentation.str.startswith("2013")]
    assert calibration == calibrate(train)
    assert calibration["training_dated_total"] == 13511 and calibration["training_run_count"] == 9
    assert calibration["parameters"]["CCC"]["volume"] == pytest.approx(13511 / 9)
    assert [c for c, p in calibration["parameters"].items() if p["fallback"]] == ["CCC"]
    grid = np.arange(calibration["support_start"], calibration["support_end"] + 1)
    for course, prior in calibration["parameters"].items():
        subset = train if course == "CCC" else train.loc[train.code_module.eq(course)]
        actual = subset.groupby("relative_day")[TARGET].sum().reindex(grid, fill_value=0).to_numpy(float)
        np.testing.assert_allclose(prior["profile"], actual / actual.sum(), rtol=1e-12, atol=1e-15)
        assert prior["unknown_mask_daily_rate"] >= prior["zero_policy_daily_rate"]
        assert all("/2013" in run for run in prior["training_runs"])
    for r in meta["validation"]["per_course"]:
        assert abs(r["realized_vs_expected_fraction"]) < settings["volume_tolerance_fraction"]
    assert meta["validation"]["max_fully_covered_expected_volume_difference"] <= 0.20


def test_2014_mutation_cannot_change_fit(observed, state):
    frame, _ = observed
    altered = frame.copy()
    altered.loc[altered.code_presentation.str.startswith("2014"), TARGET] *= 100
    fit = calibrate(altered.loc[altered.code_presentation.str.startswith("2013")])
    assert fit == state[1]
    with pytest.raises(ContractError, match="2013-only"):
        calibrate(frame)


def test_freeze_persisted_before_2014_and_no_retune(observed, state, simulation_root):
    frame, _ = observed
    settings, calibration, output, meta = state
    before = canonical_hash(calibration)
    frozen_file_hash = sha256(ROOT / "config/simulation.yaml")
    rows = sensitivity_2014(frame.loc[frame.code_presentation.str.startswith("2014")], calibration)
    assert canonical_hash(calibration) == before
    assert sha256(ROOT / "config/simulation.yaml") == frozen_file_hash == meta["config_sha256"]
    assert len(rows) == 13 and sum(row["known_signups"] for row in rows) == 19037
    assert sum(abs(row["volume_difference_fraction"]) > 0.2 for row in rows) == 7
    assert sum(row["fallback"] for row in rows) == 2
    assert all(0 <= r["profile_total_variation"] <= 1 for r in rows)
    report = (simulation_root / "reports/oulad-2014-sensitivity.md").read_text()
    timestamps = re.search(r"Freeze persisted at ([^;]+); sensitivity2014 started at ([^;]+);", report)
    assert datetime.fromisoformat(timestamps[1]) <= datetime.fromisoformat(timestamps[2])
    assert "not a blinded holdout" in report and "volume mismatch=7/13" in report
    changed = copy.deepcopy(settings)
    changed["annual_trend_rate"] = 0.1
    with pytest.raises(ContractError, match="no retune/reset"):
        freeze(simulation_root, changed, frame.loc[frame.code_presentation.str.startswith("2013")],
               settings["frozen_calibration"]["payload"]["sources"])


def test_same_seed_replays_output_exactly(state):
    settings, calibration, frame, meta = state
    repeated, events = generate(settings, calibration)
    pd.testing.assert_frame_equal(repeated, frame)
    assert events == meta["events"]


@pytest.mark.parametrize("seed", [43, 44])
def test_stress_seed_valid_variation(state, seed):
    settings, calibration, frame, meta = state
    stress, _ = generate(settings, calibration, seed=seed)
    assert not np.array_equal(stress.enrollments, frame.enrollments)
    np.testing.assert_array_equal(stress.expected_rate, frame.expected_rate)
    assert stress.enrollments.ge(0).all() and stress.enrollments.dtype == "int64"


@pytest.mark.parametrize("effect", EFFECTS)
def test_effect_ablation(state, effect):
    settings, calibration, frame, meta = state
    other, _ = generate(settings, calibration, disabled=effect)
    diagnostic = next(row for row in meta["validation"]["ablations"] if row["effect"] == effect)
    assert diagnostic["changed_rows"] > 0 and diagnostic["l1_change"] > 0
    if effect == "noise":
        np.testing.assert_array_equal(other.enrollments, np.floor(other.expected_rate + 0.5))
        np.testing.assert_array_equal(other.expected_rate, frame.expected_rate)
    else:
        assert not np.allclose(other.expected_rate, frame.expected_rate)
        f = factors(pd.date_range("2024-01-01", "2026-12-31"), settings, disabled=effect)
        np.testing.assert_array_equal(f[effect], np.ones(1096))


def test_calendar_boundaries_and_weekly_normalization(state):
    settings = state[0]
    dates = pd.date_range("2024-01-01", "2024-12-31")
    f = factors(dates, settings)
    assert f["semester_start_flag"][dates.get_loc("2024-02-01")]
    assert f["semester_start_flag"][dates.get_loc("2024-10-01")]
    assert f["holiday_flag"][dates.get_loc("2024-12-25")]
    assert f["campaign_flag"][dates.get_loc("2024-01-10")]
    assert not f["campaign_flag"][dates.get_loc("2024-01-17")]
    assert np.mean(f["weekly"][:7]) == pytest.approx(1)
    assert f["trend"][-1] > f["trend"][0]


def test_boundary_cohorts_and_padding_conserve_contributions(state):
    settings, calibration, frame, meta = state
    wider, _ = generate(settings, calibration, starts=cohort_starts(settings, padding=700))
    np.testing.assert_allclose(wider.expected_rate, frame.expected_rate, rtol=0, atol=1e-12)
    restricted, _ = generate(settings, calibration, starts=[s for s in cohort_starts(settings)
                                if pd.Timestamp(settings["start_date"]) <= s <= pd.Timestamp(settings["end_date"])])
    assert (frame.expected_rate - restricted.expected_rate).sum() > 0
    assert any(e["cohort_start"] > settings["end_date"] and e["in_window_expected_volume"] > 0 for e in meta["events"])
    for event in meta["events"]:
        assert 0 <= event["in_window_expected_volume"] <= event["full_expected_volume"] + 1e-8
        if not event["partial"]:
            assert event["in_window_expected_volume"] == pytest.approx(event["full_expected_volume"])


@pytest.mark.parametrize("failure", ["missing", "duplicate", "wrong_domain", "unknown_course"])
def test_domain_mapping_strict_and_conserves_rows(state, failure):
    frame = state[2].drop(columns=["published_domain", "published_domain_source", "module_domain_mapping_version"])
    correct = enrich_domains(frame)
    assert len(correct) == len(frame) and correct.enrollments.sum() == frame.enrollments.sum()
    assert dict(correct.groupby("course_code").published_domain.first()) == DOMAINS
    mapping = pd.DataFrame(sorted(DOMAINS.items()), columns=["course_code", "published_domain"])
    if failure == "missing":
        mapping = mapping.iloc[:-1]
    elif failure == "duplicate":
        mapping = pd.concat([mapping, mapping.iloc[[0]]], ignore_index=True)
    elif failure == "wrong_domain":
        mapping.loc[0, "published_domain"] = "SIM_CAT_01"
    else:
        frame.loc[0, "course_code"] = "ZZZ"
    with pytest.raises(ContractError):
        enrich_domains(frame, mapping)


def test_metadata_hashes_and_settings_remain_frozen(state, pipeline, simulation_root):
    settings, calibration, frame, meta = state
    assert sha256(simulation_root / OUTPUT) == pipeline["sha256"]
    assert meta["config_sha256"] == sha256(ROOT / "config/simulation.yaml")
    assert meta["generator_sha256"] == sha256(ROOT / "src/data/simulate.py")
    assert meta["frozen_calibration_sha256"] == settings["frozen_calibration"]["sha256"]


def test_half_double_strength_sensitivity_is_explicit(state):
    rows = state[3]["validation"]["strength_sensitivity"]
    assert [r["strength"] for r in rows] == [0.5, 2.0]
    assert all(r["l1_change"] > 0 and r["sum_expected"] > 0 and r["nonnegative_integer"] for r in rows)
