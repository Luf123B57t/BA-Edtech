"""Owner-approved TASK-208 only. Never rerun an existing final execution."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation import final_test as ft

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute-owner-approved-208-a-b", action="store_true")
    args = parser.parse_args()
    checked = ft.preflight(ROOT)
    if args.execute_owner_approved_208_a_b:
        result = ft.execute(ROOT, checked, ROOT/"reports/task208-run")
        print(json.dumps({k:v for k,v in result.items() if k not in ("access_events","interval_summary","protocol_metrics")},indent=2))
    else:
        print(json.dumps(checked,sort_keys=True,indent=2))
