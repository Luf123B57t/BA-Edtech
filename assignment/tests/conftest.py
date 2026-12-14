"""Public clone tests run by default. Private-source checks remain opt-in-verifiable."""

import json
from pathlib import Path

import pytest

from scripts.stage_research import PDF, stage_research

ROOT = Path(__file__).resolve().parents[1]
RAW = tuple(item["path"] for item in json.loads((ROOT / "data/raw-source-manifest.json").read_text())["files"])
PRIVATE_INPUTS = (*RAW, PDF)


def pytest_addoption(parser):
    parser.addoption("--require-private-inputs", action="store_true",
                     help="Fail before running if the original OULAD CSVs or assignment PDF are missing")


def pytest_sessionstart(session):
    if session.config.getoption("--require-private-inputs"):
        missing = [name for name in PRIVATE_INPUTS if not (ROOT / name).is_file()]
        if missing:
            raise pytest.UsageError("Missing private research inputs: " + ", ".join(missing))


@pytest.fixture(scope="session")
def private_inputs():
    missing = [name for name in PRIVATE_INPUTS if not (ROOT / name).is_file()]
    if missing:
        pytest.skip("Original OULAD CSVs and assignment PDF are required")
    return PRIVATE_INPUTS


@pytest.fixture(scope="session")
def research_root(private_inputs, tmp_path_factory):
    return stage_research(ROOT, tmp_path_factory.mktemp("research") / "workspace")
