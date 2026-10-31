"""Regenerate deterministic accountability sensitivity data from project root."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from institutional_lab.accountability import accountability_experiment

if __name__ == "__main__":
    target = Path(__file__).with_name("accountability_sensitivity.json")
    target.write_text(json.dumps(accountability_experiment(), indent=2) + "\n")
    print(target)
