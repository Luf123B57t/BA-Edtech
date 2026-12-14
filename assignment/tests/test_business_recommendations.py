from decimal import Decimal

import pytest
import yaml

from scripts.run_business_recommendations import ASSIGNMENT, build_report
from src.business.recommendations import WeeklyDemand, recommend_week


def demand(point, staffing):
    return WeeklyDemand(Decimal(str(point)), staffing)


@pytest.mark.parametrize("point, existing, required, added, spend, remainder", [
    (39, 1, 1, 0, 181818, 1), (40, 1, 1, 0, 0, 0), (41, 1, 2, 1, 0, 0),
    (79, 2, 2, 0, 181818, 1), (80, 2, 2, 0, 0, 0), (81, 2, 3, 1, 0, 0),
])
def test_capacity_boundaries_keep_marketing_on_existing_slack(point, existing, required, added, spend, remainder):
    result = recommend_week({"main": demand(point, existing), "reference": demand(30, 1)},
                            capacity=40, instructor_cost=10_000_000, budget=2_000_000)
    row = result["teams"]["main"]
    assert (row["required_instructors"], row["additional_instructors"]) == (required, added)
    assert row["cost_after_staffing"] - row["cost_existing"] == row["cost_incremental"] == added * 10_000_000
    assert row["marketing_spend_vnd"] == spend
    assert result["unallocated_vnd"] == remainder


def test_missing_partial_zero_slack_and_no_staff_cut():
    options = {"capacity": 40, "instructor_cost": 10_000_000, "budget": 2_000_000}
    result = recommend_week({"a": demand(30, 1), "b": demand(50, None)}, **options)
    assert result["marketing_status"] == "EXISTING_CAPACITY_MISSING"
    assert all("marketing_spend_vnd" not in row for row in result["teams"].values())
    assert result["unallocated_vnd"] == options["budget"]
    partial = recommend_week({"a": demand(2, 1)}, covered_days=2, **options)
    assert partial["marketing_status"] == "PARTIAL_WEEK"
    assert "additional_instructors" not in partial["teams"]["a"]
    zero = recommend_week({"a": demand(40, 1), "b": demand(41, 0)}, **options)
    assert zero["marketing_status"] == "NO_EXISTING_SLACK"
    assert zero["unallocated_vnd"] == options["budget"]
    keep = recommend_week({"a": demand(0, 2)}, **options)["teams"]["a"]
    assert (keep["required_instructors"], keep["additional_instructors"], keep["instructors_after"]) == (0, 0, 2)


def test_decimal_fractional_point_and_bad_inputs():
    result = recommend_week({"a": demand("40.00000001", 1)}, capacity=40, instructor_cost=0, budget=1)
    assert result["teams"]["a"]["required_instructors"] == 2
    with pytest.raises(ValueError, match="Invalid point"):
        recommend_week({"a": demand("NaN", 1)}, capacity=40, instructor_cost=1, budget=10)


def test_packaged_scenario_and_every_sensitivity_conserve_budget():
    config = yaml.safe_load((ASSIGNMENT / "config/onboarding-scenario.yaml").read_text())
    result = build_report(config)
    weeks = result["weeks"]
    assert len(weeks) == 4
    assert weeks[0]["teams"]["STEM"]["additional_instructors"] == 2
    assert weeks[3]["teams"]["Social Sciences"]["additional_instructors"] == 1
    all_rows = list(weeks)
    for group in ("capacity", "cost", "budget"):
        all_rows.extend(result["first_full_week_sensitivity"][group].values())
    for week in all_rows:
        assert sum(v["marketing_spend_vnd"] for v in week["teams"].values()) + week["unallocated_vnd"] == week["budget_vnd"]


def test_retrospective_capacity_is_scoped_to_fixed_snapshot():
    config = yaml.safe_load((ASSIGNMENT / "config/onboarding-scenario.yaml").read_text())
    result = build_report(config)["retrospective_capacity"]
    assert (result["cases"], result["shortfall_cases"], result["total_shortfall"]) == (8, 5, 894)
    vulnerable = next(row for row in result["rows"]
                      if row["week_start"] == "2026-09-04" and row["domain"] == "STEM")
    assert (vulnerable["actual_simulated"], vulnerable["capacity_after_staffing"]) == (970, 680)
    assert (vulnerable["shortfall"], vulnerable["marketing_spend_vnd"]) == (290, 2_000_000)
