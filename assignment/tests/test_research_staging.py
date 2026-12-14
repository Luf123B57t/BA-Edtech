import json
from pathlib import Path

import pytest

from scripts.stage_research import CONTEXT, PDF, stage_research
from src.data.audit import sha256
from src.models import ml

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("phase", ["serving", "ml"])
def test_reproducibility_stages_exact_historical_inputs(tmp_path, phase):
    staged = stage_research(ROOT, tmp_path / "staged", phase=phase)
    if phase == "ml":
        pins = ml.protected_pins(ROOT)
    else:
        closure = json.loads((ROOT / CONTEXT).read_text())
        pins = (json.loads((ROOT / "reports/task301-checks/protected-before.json").read_text())
                | closure["scientific_pins"] | closure["execution_source_hashes"]
                | closure["authorized_governance_hashes"])
    for path, expected in pins.items():
        if path == PDF or path.startswith("archive/"):
            continue
        assert sha256(staged / path) == expected, path
