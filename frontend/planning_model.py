"""Derived business scenarios from immutable forecasts; no model execution."""
import csv
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from decimal import Decimal, localcontext
from hashlib import sha256
import io
import json
from pathlib import Path
from zipfile import ZipFile

from assignment.src.business.recommendations import WeeklyDemand, recommend_week
from frontend import artifacts

VERSION = "business-planning-v1"
DOMAINS = ("STEM", "Social Sciences")
AS_OF = "2026-08-13"
SOURCE = "data/responses.zip:H28/955/{category}/28.json"


@dataclass(frozen=True)
class Assumptions:
    stem_staff: int = 17
    social_staff: int = 8
    productivity: int = 40
    staff_cost_vnd: int = 10_000_000
    weekly_budget_vnd: int = 2_000_000

    def __post_init__(self):
        if any(type(v) is not int or v < 0 for v in asdict(self).values()) or not self.productivity:
            raise ValueError("Staffing, costs and budgets must be nonnegative integers; productivity must be positive.")

    def staffing(self, category):
        return {"STEM": self.stem_staff, "Social Sciences": self.social_staff}[category]


DEFAULT = Assumptions()


def aggregate_daily(forecasts):
    """Require both complete, unique H28 date sequences, then sum original decimals."""
    if set(forecasts) != set(DOMAINS):
        raise ValueError("Both category forecasts are required for the shared budget.")
    expected = [(date.fromisoformat(AS_OF) + timedelta(days=i)).isoformat() for i in range(1, 29)]
    weeks = []
    for category in DOMAINS:
        rows = forecasts[category]
        if len(rows) != 28 or [r["date"] for r in rows] != expected:
            raise ValueError("Missing, duplicate, unordered or incomplete forecast dates.")
        points = [Decimal(str(r["point"])) for r in rows]
        if any(not p.is_finite() or p < 0 for p in points):
            raise ValueError("Forecast points must be finite nonnegative numbers.")
        with localcontext() as ctx:
            ctx.prec = 60
            for i in range(0, 28, 7):
                weeks.append(dict(week_start=expected[i], week_end=expected[i+6], category=category,
                                  covered_days=7, expected_registrations=sum(points[i:i+7], Decimal(0))))
    return sorted(weeks, key=lambda r: (r["week_start"], DOMAINS.index(r["category"])))


def load_inputs(root, data_version):
    report = artifacts.document(root, "planning")
    if report["forecast_as_of"].split("T")[0] != AS_OF or report["forecast_data_version"] != data_version:
        raise ValueError("Planning origin or data version mismatch.")
    forecasts, models, daily = {}, {}, []
    with ZipFile(Path(root) / "data/responses.zip") as archive:
        for category in DOMAINS:
            name = f"H28/955/{category}/28.json"
            payload = json.loads(archive.read(name), parse_float=Decimal)
            if (payload["as_of"] != report["forecast_as_of"] or payload["training_cutoff"] != AS_OF or payload["data_version"] != data_version
                    or payload["model_version"] != report["forecast_model_versions"][category]
                    or payload["scenario_id"] != report["forecast_scenario_id"]
                    or payload["grouping"]["code"] != category or payload["protocol"] != "H28"
                    or [r["horizon_day"] for r in payload["predictions"]] != list(range(1, 29))):
                raise ValueError("Forecast identity mismatch.")
            forecasts[category] = payload["predictions"]
            models[category] = payload["model_version"]
            daily.extend(dict(category=category, date=r["date"], point=r["point"], source=f"data/responses.zip:{name}")
                         for r in payload["predictions"])
    weekly = aggregate_daily(forecasts)
    # Saved weekly sums used binary floating arithmetic. Preserve daily precision;
    # only accept sub-nanoregistration differences from that legacy representation.
    saved = {(w["start_date"], c): t for w in report["weeks"] for c, t in w["teams"].items()}
    if set(saved) != {(r["week_start"], r["category"]) for r in weekly}:
        raise ValueError("Saved planning weeks do not match daily forecast dates.")
    differences = []
    for row in weekly:
        delta = row["expected_registrations"] - Decimal(str(saved[row["week_start"], row["category"]]["point"]))
        if abs(delta) > Decimal("1e-9"):
            raise ValueError("Saved weekly forecast disagrees with daily forecast.")
        differences.append(dict(week_start=row["week_start"], category=row["category"], daily_minus_saved_weekly=str(delta)))
    actuals = report["retrospective_capacity"]["rows"]
    keys = [(r["week_start"], r["domain"]) for r in actuals]
    if len(keys) != len(set(keys)) or set(keys) != set(saved):
        raise ValueError("Missing or duplicate retrospective category-weeks.")
    if any(type(r["actual_simulated"]) is not int or r["actual_simulated"] < 0 for r in actuals):
        raise ValueError("Invalid simulated outcome.")
    metadata = dict(planning_version=VERSION, forecast_as_of=AS_OF, protocol="H28", horizon_days=28,
                    forecast_start="2026-08-14", forecast_end="2026-09-10", forecast_source=SOURCE,
                    forecast_data_version=data_version, forecast_model_versions=models,
                    forecast_scenario_id=report["forecast_scenario_id"],
                    forecast_archive_sha256=sha256((Path(root)/"data/responses.zip").read_bytes()).hexdigest(),
                    saved_report_source="assignment/reports/onboarding-recommendations.json",
                    saved_report_sha256=artifacts.PINS["planning"]["sha256"],
                    weekly_precision_differences=differences)
    return weekly, daily, actuals, metadata


def calculate(weekly, assumptions=DEFAULT):
    """Re-use the original heuristic, always with the full category roster."""
    result = []
    starts = sorted({r["week_start"] for r in weekly})
    if not starts:
        raise ValueError("Weekly forecasts are missing.")
    with localcontext() as ctx:
        ctx.prec = 60
        for start in starts:
            inputs = [r for r in weekly if r["week_start"] == start]
            if (len(inputs) != 2 or {r["category"] for r in inputs} != set(DOMAINS)
                    or any(r["covered_days"] != 7 or date.fromisoformat(r["week_end"]) != date.fromisoformat(start)+timedelta(days=6) for r in inputs)):
                raise ValueError("Recommendations require complete category pairs and seven-day weeks.")
            roster = {r["category"]: WeeklyDemand(Decimal(str(r["expected_registrations"])), assumptions.staffing(r["category"])) for r in inputs}
            planned = recommend_week(roster, capacity=assumptions.productivity,
                                     instructor_cost=assumptions.staff_cost_vnd, budget=assumptions.weekly_budget_vnd)
            for source in inputs:
                c = source["category"]
                t = planned["teams"][c]
                result.append({**source, "baseline_staff": assumptions.staffing(c),
                    "required_staff": t["required_instructors"], "additional_staff": t["additional_instructors"],
                    "current_capacity": t["existing_capacity"], "forecast_shortage": t["existing_deficit"],
                    "baseline_spare_capacity": t["existing_slack"],
                    "additional_capacity": t["capacity_after_staffing"]-t["existing_capacity"],
                    "planned_capacity": t["capacity_after_staffing"], "additional_staffing_cost_vnd": t["cost_incremental"],
                    "marketing_allocated_vnd": t["marketing_spend_vnd"],
                    "weekly_shared_budget_vnd": planned["budget_vnd"],
                    "weekly_retained_vnd": planned["unallocated_vnd"],
                    "marketing_share_pct": Decimal(t["marketing_spend_vnd"])*100/assumptions.weekly_budget_vnd if assumptions.weekly_budget_vnd else Decimal(0)})
    return result


def select(rows, category="All categories", week="All weeks"):
    if category not in ("All categories", *DOMAINS) or week not in ("All weeks", *{r["week_start"] for r in rows}):
        raise ValueError("Unknown planning filter.")
    return [r for r in rows if (category == "All categories" or r["category"] == category)
            and (week == "All weeks" or r["week_start"] == week)]


def summary(rows):
    weeks = {r["week_start"]: r for r in rows}
    sums = {key: sum((r[key] for r in rows), 0) for key in ["expected_registrations", "additional_staff", "additional_capacity", "additional_staffing_cost_vnd", "marketing_allocated_vnd"]}
    reserved = sum(r["weekly_shared_budget_vnd"] for r in weeks.values())
    sums.update(marketing_reserved_vnd=reserved,
                marketing_retained_vnd=sum(r["weekly_retained_vnd"] for r in weeks.values()),
                combined_planning_budget_vnd=sums["additional_staffing_cost_vnd"]+reserved,
                selected_weeks=len(weeks), category_week_cases=len(rows))
    return sums


def compare_outcomes(rows, actuals):
    lookup = {(r["week_start"], r["domain"]): r["actual_simulated"] for r in actuals}
    result = []
    for row in rows:
        actual = lookup[row["week_start"], row["category"]]
        capacity = row["planned_capacity"]
        result.append(dict(week_start=row["week_start"], category=row["category"], planned_capacity=capacity,
                           simulated_registrations=actual, remaining_shortage=max(0, actual-capacity),
                           unused_capacity=max(0, capacity-actual)))
    return result


def csv_bytes(rows):
    stream = io.StringIO(newline="")
    if rows:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return stream.getvalue().encode("utf-8")
