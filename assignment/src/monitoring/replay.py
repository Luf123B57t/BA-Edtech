"""Replay saved daily forecasts against a timestamped, versioned actual stream."""

from bisect import bisect_right
from collections import defaultdict, deque
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from math import isfinite, log
from statistics import mean


@dataclass(frozen=True)
class Forecast:
    scenario_id: str
    series_id: str
    protocol: str
    as_of: date
    target_date: date
    horizon_day: int
    model_version: str
    data_version: str
    prediction_version: str
    saved_at: datetime
    predicted: float

    @property
    def actual_key(self):
        return self.scenario_id, self.series_id, self.target_date

    @property
    def key(self):
        return (
            *self.actual_key, self.protocol, self.as_of, self.horizon_day,
            self.model_version, self.data_version, self.prediction_version,
        )


@dataclass(frozen=True)
class Arrival:
    scenario_id: str
    series_id: str
    target_date: date
    actual_version: int
    arrived_at: datetime
    actual: int

    @property
    def key(self):
        return self.scenario_id, self.series_id, self.target_date


def index_stream(forecasts, arrivals):
    """Validate immutable forecast IDs and monotonic actual revisions."""
    selected = {}
    forecast_keys = set()
    for forecast in forecasts:
        if (
            forecast.horizon_day != (forecast.target_date - forecast.as_of).days
            or forecast.horizon_day <= 0
            or not forecast.as_of <= forecast.saved_at.date() < forecast.target_date
            or not isfinite(forecast.predicted)
            or forecast.predicted < 0
        ):
            raise ValueError(f"Invalid forecast: {forecast.key}")
        if forecast.key in forecast_keys:
            raise ValueError(f"Duplicate forecast ID: {forecast.key}")
        forecast_keys.add(forecast.key)
        # The caller supplies a predeclared schedule with one prediction per target.
        if forecast.actual_key in selected:
            raise ValueError(f"Ambiguous target schedule: {forecast.actual_key}")
        selected[forecast.actual_key] = forecast

    history = defaultdict(list)
    for arrival in sorted(arrivals, key=lambda a: (a.arrived_at, a.actual_version)):
        versions = history[arrival.key]
        if (
            arrival.arrived_at.date() < arrival.target_date
            or arrival.actual_version < 1
            or not isinstance(arrival.actual, int)
            or arrival.actual < 0
            or (versions and (
                arrival.actual_version <= versions[-1].actual_version
                or arrival.arrived_at <= versions[-1].arrived_at
            ))
        ):
            raise ValueError(f"Invalid actual revision: {arrival.key}/{arrival.actual_version}")
        versions.append(arrival)
    return selected, history


def mature_pairs(selected, history, watermark):
    for key, forecast in sorted(selected.items()):
        versions = history.get(key)
        if not versions or not forecast.saved_at < versions[0].arrived_at:
            continue
        latest = next((version for version in reversed(versions)
                       if version.arrived_at <= watermark), None)
        if latest is not None:
            yield forecast, latest


def error_metrics(pairs):
    errors = [abs(forecast.predicted - arrival.actual) for forecast, arrival in pairs]
    relative = [error / arrival.actual for error, (_, arrival) in zip(errors, pairs)
                if arrival.actual > 0]
    return {
        "n_pairs": len(pairs), "n_positive": len(relative),
        "n_zero": len(pairs) - len(relative),
        "mape_coverage": len(relative) / len(pairs) if pairs else None,
        "mae": mean(errors) if errors else None,
        "mape_pct": 100 * mean(relative) if relative else None,
    }


def psi(reference, current, edges, minimum):
    if min(len(reference), len(current)) < minimum:
        return None
    # Half-count smoothing gives finite contributions for empty bins.
    def proportions(values):
        counts = [0.5] * (len(edges) + 1)
        for value in values:
            counts[bisect_right(edges, value)] += 1
        total = sum(counts)
        return [count / total for count in counts]

    return sum((now - prior) * log(now / prior)
               for prior, now in zip(proportions(reference), proportions(current)))


def threshold(reference, absolute, policy):
    if reference is None:
        return None, "REFERENCE_UNAVAILABLE"
    if reference <= policy["reference_epsilon"]:
        return absolute, "ABSOLUTE_REFERENCE_NEAR_ZERO"
    return reference * policy["relative_threshold"], "RELATIVE_TO_VALIDATION"


def replay(forecasts, arrivals, references, drift_references, policy, watermarks):
    """Evaluate a fixed forecast schedule at strictly increasing UTC watermarks."""
    selected, history = index_stream(forecasts, arrivals)
    if any(b <= a for a, b in zip(watermarks, watermarks[1:])):
        raise ValueError("Watermarks must be strictly increasing")
    series_keys = sorted({(f.scenario_id, f.series_id, f.protocol) for f in forecasts})
    if len({key[:2] for key in series_keys}) != len(series_keys):
        raise ValueError("A series replay must use one protocol")
    streaks = defaultdict(lambda: deque(maxlen=policy["consecutive_windows"]))
    rows, alerts = [], []
    terminal = []
    last_signatures = {}
    for watermark in watermarks:
        terminal = list(mature_pairs(selected, history, watermark))
        by_series = defaultdict(list)
        for pair in terminal:
            forecast = pair[0]
            by_series[forecast.scenario_id, forecast.series_id, forecast.protocol].append(pair)
        for key in series_keys:
            pairs = by_series[key]
            end = max((a.target_date for _, a in pairs), default=None)
            start = end - timedelta(days=policy["rolling_days"] - 1) if end else None
            window = [(f, a) for f, a in pairs if start <= a.target_date <= end] if end else []
            recent = [(f, a) for f, a in pairs
                      if a.target_date > end - timedelta(days=policy["drift_days"])] if end else []
            reference = references[key]
            metrics = error_metrics(window)
            current = [arrival.actual for _, arrival in recent]
            baseline = drift_references[key]
            drift = psi(baseline, current, policy["drift_bin_edges"], policy["min_drift_samples"])
            values = {"mae": metrics["mae"], "mape": metrics["mape_pct"], "psi": drift}
            limits = {
                "mae": threshold(reference["mae"], policy["absolute_mae_threshold"], policy),
                "mape": threshold(reference["mape_pct"], policy["absolute_mape_threshold_pct"], policy),
                "psi": (policy["drift_psi_threshold"], "PSI_LIMIT"),
            }
            eligible = {
                "mae": metrics["n_pairs"] >= policy["min_error_pairs"],
                "mape": metrics["n_pairs"] >= policy["min_error_pairs"]
                and metrics["mape_coverage"] is not None
                and metrics["mape_coverage"] >= policy["min_mape_coverage"],
                "psi": drift is not None,
            }
            versions = sorted({f.model_version for f, _ in recent})
            row = {
                "scenario_id": key[0], "series_id": key[1], "protocol": key[2],
                "watermark": watermark, "window_start": start, "window_end": end,
                **metrics, "psi": drift, "psi_reference_n": len(baseline), "psi_current_n": len(current),
                "model_versions": versions,
                "breaches": {},
            }
            # Identical windows at successive watermarks count once. A revision can
            # change a reading but cannot satisfy a second distinct window by itself.
            for name, (limit, mode) in limits.items():
                value = values[name]
                breach = eligible[name] and value is not None and limit is not None and value > limit
                row["breaches"][name] = {
                    "value": value, "limit": limit, "mode": mode,
                    "eligible": eligible[name] and value is not None and limit is not None,
                    "breach": breach,
                }
                state_key = key, name
                signature_pairs = recent if name == "psi" else window
                signature = (end, tuple((a.target_date, a.actual_version) for _, a in signature_pairs))
                if last_signatures.get(state_key) == signature:
                    continue
                last_signatures[state_key] = signature
                streak = streaks[state_key]
                if not breach:
                    streak.clear()
                    continue
                if streak and end == streak[-1]:
                    continue
                needed = 1 if name == "psi" else policy["consecutive_windows"]
                should_emit = len(streak) < needed <= len(streak) + 1
                streak.append(end)
                if should_emit:
                    alert_pairs = recent if name == "psi" else window
                    alerts.append({
                        "scenario_id": key[0], "series_id": key[1], "protocol": key[2],
                        "metric": name, "value": value, "threshold": limit, "threshold_mode": mode,
                        "window_ends": list(streak)[-needed:], "watermark": watermark,
                        "model_versions": sorted({f.model_version for f, _ in alert_pairs}),
                        "data_versions": sorted({f.data_version for f, _ in alert_pairs}),
                        "monitoring_policy_version": policy["policy_version"],
                        "action": "REVIEW_AND_CONSIDER_RETRAIN",
                    })
            rows.append(row)
    return {
        "windows": rows, "alerts": alerts,
        "pairs": [{"forecast": asdict(f), "actual": asdict(a),
                   "error": a.actual - f.predicted} for f, a in terminal],
    }
