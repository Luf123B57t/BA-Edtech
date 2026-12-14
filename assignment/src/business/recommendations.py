"""Weekly onboarding staffing and marketing for an explicitly declared roster."""

from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from math import ceil, floor


@dataclass(frozen=True)
class WeeklyDemand:
    point: Decimal
    existing_instructors: int | None


def recommend_week(roster, *, capacity, instructor_cost, budget, covered_days=7):
    """Run the complete-week heuristic with exact payment and capacity arithmetic."""
    if (
        type(capacity) is not int or capacity <= 0
        or type(instructor_cost) is not int or instructor_cost < 0
        or type(budget) is not int or budget < 0
        or not roster or type(covered_days) is not int or not 1 <= covered_days <= 7
    ):
        raise ValueError("Invalid assumptions, roster, or week length")
    teams = {}
    for team, demand in sorted(roster.items()):
        existing = demand.existing_instructors
        if not demand.point.is_finite() or demand.point < 0 or (
            existing is not None and (type(existing) is not int or existing < 0)
        ):
            raise ValueError(f"Invalid point or existing staff: {team}")

        row = {"point": demand.point, "existing_instructors": existing}
        if covered_days != 7:
            row["status"] = "PARTIAL_WEEK"
        elif existing is None:
            row["status"] = "EXISTING_CAPACITY_MISSING"
        else:
            point = Fraction(demand.point)
            required = ceil(point / capacity)
            additional = max(0, required - existing)
            after = existing + additional
            existing_capacity = capacity * existing
            after_capacity = capacity * after
            row.update(
                status="AVAILABLE",
                required_instructors=required, additional_instructors=additional, instructors_after=after,
                existing_capacity=existing_capacity, capacity_after_staffing=after_capacity,
                existing_deficit=max(Decimal(0), demand.point - existing_capacity),
                existing_slack=max(Decimal(0), existing_capacity - demand.point),
                post_staffing_slack=max(Decimal(0), after_capacity - demand.point),
                cost_existing=instructor_cost * existing, cost_after_staffing=instructor_cost * after,
                cost_incremental=instructor_cost * additional,
            )
        teams[team] = row

    if covered_days != 7:
        status = "PARTIAL_WEEK"
    elif any(row["status"] == "EXISTING_CAPACITY_MISSING" for row in teams.values()):
        status = "EXISTING_CAPACITY_MISSING"
    else:
        total_slack = sum(Fraction(row["existing_slack"]) for row in teams.values())
        status = "AVAILABLE" if total_slack else "NO_EXISTING_SLACK"
        for row in teams.values():
            row["marketing_spend_vnd"] = (
                floor(budget * Fraction(row["existing_slack"]) / total_slack) if total_slack else 0
            )
    unallocated = budget - sum(row.get("marketing_spend_vnd", 0) for row in teams.values())
    return {"covered_days": covered_days, "teams": teams, "marketing_status": status,
            "budget_vnd": budget, "unallocated_vnd": unallocated}
