"""Apply the onboarding heuristic to full weeks in a packaged forecast."""

import argparse
import csv
from hashlib import sha256
from datetime import date, timedelta
from decimal import Decimal
import json
from pathlib import Path
from zipfile import ZipFile

import yaml

from src.business.recommendations import WeeklyDemand, recommend_week

ASSIGNMENT = Path(__file__).resolve().parents[1]

FINAL_FORECASTS = ASSIGNMENT / "reports/task208-run/final-forecasts.csv"


def assess_capacity(config, forecasts, weeks):
    """Compare the fixed plan with signed-off simulation counts after the event."""
    selected = {}
    with FINAL_FORECASTS.open(newline="") as stream:
        for row in csv.DictReader(stream):
            domain = row["published_domain"]
            if (domain not in forecasts or row["protocol"] != config["protocol"]
                    or int(row["origin"]) != config["forecast_origin"]
                    or row["model"] != config["evaluation_model"]
                    or row["scenario_id"] != forecasts[domain]["scenario_id"]):
                continue
            key = domain, row["target_date"]
            if key in selected:
                raise ValueError(f"Duplicate simulated final-test identity: {key}")
            selected[key] = row
    if not selected:
        return {"status": "NO_FINAL_TEST_MATCH"}
    expected = {(domain, row["date"]): row for domain, payload in forecasts.items()
                for row in payload["predictions"]}
    if selected.keys() != expected.keys():
        raise ValueError("Incomplete simulated final-test forecast keys")
    for key, point in expected.items():
        row = selected[key]
        if (int(row["horizon_day"]) != point["horizon_day"]
                or float(row["prediction"]) != float(point["point"]) or int(row["actual"]) < 0):
            raise ValueError(f"Final-test forecast identity mismatch: {key}")

    rows = []
    for week in weeks:
        start = date.fromisoformat(week["start_date"])
        for domain, plan in week["teams"].items():
            if plan["status"] != "AVAILABLE":
                continue
            actual = sum(int(selected[domain, (start + timedelta(days=offset)).isoformat()]["actual"])
                         for offset in range(week["covered_days"]))
            capacity = plan["capacity_after_staffing"]
            rows.append({
                "week_start": week["start_date"], "domain": domain,
                "actual_simulated": actual, "capacity_after_staffing": capacity,
                "shortfall": max(0, actual - capacity), "spare_capacity": max(0, capacity - actual),
                "marketing_spend_vnd": plan.get("marketing_spend_vnd"),
            })
    return {
        "status": "RETROSPECTIVE_SYNTHETIC_ONLY",
        "source": FINAL_FORECASTS.relative_to(ASSIGNMENT).as_posix(),
        "source_sha256": sha256(FINAL_FORECASTS.read_bytes()).hexdigest(),
        "cases": len(rows), "shortfall_cases": sum(row["shortfall"] > 0 for row in rows),
        "total_shortfall": sum(row["shortfall"] for row in rows), "rows": rows,
    }


def build_report(config):
    queues = config["existing_instructors"]
    forecasts = {}
    with ZipFile(ASSIGNMENT.parent / "data/responses.zip") as archive:
        for queue in queues:
            key = f"{config['protocol']}/{config['forecast_origin']}/{queue}/28.json"
            forecasts[queue] = json.loads(archive.read(key), parse_float=Decimal)
    reference = next(iter(forecasts.values()))
    forecast_keys = {q: {(x["start_date"], x["end_date"], x["covered_days"]): x
                         for x in payload["weekly_predictions"]} for q, payload in forecasts.items()}
    if any(
        payload["as_of"] != reference["as_of"] or payload["scenario_id"] != reference["scenario_id"]
        or payload["data_version"] != reference["data_version"]
        or set(forecast_keys[q]) != set(next(iter(forecast_keys.values())))
        for q, payload in forecasts.items()
    ):
        raise ValueError("Queue forecasts must share a scenario, origin, data version, and weekly windows")

    capacity = config["signups_per_instructor_week"]
    cost = config["instructor_cost_vnd"]
    budget = config["weekly_budget_vnd"]
    weeks, sensitivity = [], {}
    for start, end, days in sorted(next(iter(forecast_keys.values()))):
        roster = {
            queue: WeeklyDemand(by_week[start, end, days]["point_sum"], queues[queue])
            for queue, by_week in forecast_keys.items()
        }
        result = recommend_week(roster, capacity=capacity, instructor_cost=cost, budget=budget, covered_days=days)
        weeks.append({"start_date": start, "end_date": end, **result})
        if not sensitivity and days == 7:
            sensitivity = {
                "week_start": start,
                "capacity": {str(q): recommend_week(roster, capacity=q, instructor_cost=cost, budget=budget)
                             for q in dict.fromkeys([max(1, capacity // 2), capacity, capacity * 2])},
                "cost": {str(c): recommend_week(roster, capacity=capacity, instructor_cost=c, budget=budget)
                         for c in dict.fromkeys([cost // 2, cost, cost * 2])},
                "budget": {str(b): recommend_week(roster, capacity=capacity, instructor_cost=cost, budget=b)
                           for b in dict.fromkeys([budget // 2, budget, budget * 2])},
            }
    return {
        "scenario": config, "forecast_as_of": reference["as_of"],
        "forecast_scenario_id": reference["scenario_id"], "forecast_data_version": reference["data_version"],
        "forecast_model_versions": {q: payload["model_version"] for q, payload in forecasts.items()},
        "weeks": weeks, "first_full_week_sensitivity": sensitivity,
        "retrospective_capacity": assess_capacity(config, forecasts, weeks),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    config = yaml.safe_load((ASSIGNMENT / "config/onboarding-scenario.yaml").read_text())
    result = build_report(config)
    args.output.write_text(json.dumps(result, default=str, ensure_ascii=False, indent=2) + "\n")
    print(f"{result['scenario']['scenario_id']}: {len(result['weeks'])} forecast weeks")


if __name__ == "__main__":
    main()
