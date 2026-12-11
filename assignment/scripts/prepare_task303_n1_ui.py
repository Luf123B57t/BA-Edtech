"""Copy immutable v2 into a local N1-only successor; no export/model/network/Git."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
PARENT_PIN = "ed8db8a3c7043c47dae7f24ccab47129f3df2af6b0f2d1017c7368b018b28a7e"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare():
    parent = ROOT / "build/task303-release-v2"
    dest = ROOT / "build/task303-release-v3"
    assert sha(parent / "release-manifest.json") == PARENT_PIN
    manifest = json.loads((parent / "release-manifest.json").read_text())
    assert len(manifest["files"]) == 14
    assert not dest.exists(), "Never overwrite an existing release"
    for item in manifest["files"]:
        source = parent / item["path"]
        assert source.stat().st_size == item["bytes"] and sha(source) == item["sha256"]
    dest.mkdir()
    for item in manifest["files"]:
        target = dest / item["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(parent / item["path"], target)

    target = dest / "app/dashboard.py"
    old_sha = sha(target)
    text = target.read_text()
    old = "    return alt.layer(area,lines,rule).properties(height=340)"
    new = '''    layers = [area, lines, rule]
    if len(daily) == 1:
        # A single value needs a visible mark; use only API-supplied bounds.
        single_bounds = alt.Chart(valid).mark_rule(
            color="#f97316", strokeWidth=4, opacity=.5
        ).encode(x="date:T", y="lower:Q", y2="upper:Q")
        single_point = alt.Chart(future).mark_point(
            color="#c2410c", filled=True, size=65
        ).encode(x="date:T", y="enrollments:Q",
                 tooltip=["date:T", alt.Tooltip("enrollments:Q", format=".3f")])
        layers.extend([single_bounds, single_point])
    return alt.layer(*layers).properties(height=340)'''
    assert text.count(old) == 1
    target.write_text(text.replace(old, new))
    manifest["release_revision"] = "TASK303-n1-ui-v3"
    manifest["parent_release"] = {
        "revision": "TASK303-public-notice-v2", "manifest_sha256": PARENT_PIN
    }
    manifest["ui_revision"] = {
        "issue": "UI-303-01", "scope": "N1 marker and API-supplied interval rule only",
        "parent_dashboard_sha256": old_sha,
        "dashboard_sha256": sha(target),
        "original_workspace_dashboard_unchanged": True,
    }
    manifest["publication_authorization"] = "LOCAL_SUCCESSOR_PREPARATION_ONLY; OWNER_HANDLES_GITHUB_AND_DEPLOYMENT"
    manifest["external_deployment"] = "NOT_STARTED"
    manifest["target_repository"] = "Luf123B57t/BA-Edtech"
    manifest["source_validation"] = "SCIENTIFIC_CONTEXT_INHERITED_FROM_V2; N1_UI_REVISION_SEPARATELY_VERIFIED"
    # source_hashes remain the original workspace source provenance.
    # files/ui_revision identify the successor payload and its derivation.
    for item in manifest["files"]:
        payload = dest / item["path"]
        item.update(bytes=payload.stat().st_size, sha256=sha(payload),
                    publication="LOCAL_CANDIDATE_FOR_OWNER_REVIEW_Luf123B57t/BA-Edtech")
    (dest / "release-manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n"
    )
    return dict(destination=str(dest), files=15,
                manifest_sha256=sha(dest / "release-manifest.json"),
                parent_sha256=PARENT_PIN, status="LOCAL_CANDIDATE_NOT_DEPLOYED")


if __name__ == "__main__":
    print(json.dumps(prepare()))
