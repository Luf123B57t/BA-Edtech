"""Read allowlisted, pinned research reports. Missing evidence stays unavailable."""
import hashlib
import io
import json
from pathlib import Path

import pandas as pd

SOURCE_COMMIT = "4333ae5dfa6a3da4c6673f0d7d137497685aaaa1"
REPOSITORY = f"https://github.com/Luf123B57t/BA-Edtech/blob/{SOURCE_COMMIT}/assignment/"
PINS = json.loads(Path(__file__).with_name("report-sources.json").read_text())


class ReportUnavailable(ValueError):
    pass


def read(root, name):
    item = PINS[name]
    path = Path(root) / "assignment" / item["path"]
    try:
        data = path.read_bytes()
    except OSError:
        raise ReportUnavailable("Results are not available in this deployment.") from None
    if hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise ReportUnavailable("Report integrity could not be verified.")
    return data


def document(root, name):
    return json.loads(read(root, name))


def metrics(root, protocol, domain, origin=None):
    frame = pd.read_csv(io.BytesIO(read(root, "metrics")))
    origins = sorted(frame.loc[(frame.scope == "category_origin") & (frame.protocol == protocol) & (frame.category == domain), "origin"].dropna().astype(int).unique())
    if origin is None:
        selected = frame.loc[(frame.scope == "category") & (frame.protocol == protocol) & (frame.category == domain)].copy()
    else:
        if origin not in origins:
            raise ReportUnavailable("Evaluation period is not available.")
        selected = frame.loc[(frame.scope == "category_origin") & (frame.protocol == protocol) & (frame.category == domain) & (frame.origin == origin)].copy()
        origins = [origin]
    if selected.empty or not origins or selected.model.duplicated().any():
        raise ReportUnavailable("Comparable evaluation results are not available.")
    return selected, origins


def report_link(label, path):
    return f"[{label}]({REPOSITORY}{path})"
