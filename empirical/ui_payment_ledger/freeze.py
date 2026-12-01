"""Project the official ETA 8401 CSV to the selected state-month ledger panel."""
import argparse
from calendar import monthrange
import csv
from datetime import date
from hashlib import sha256
import io
import json
from pathlib import Path
import re


SOURCE = "https://oui.doleta.gov/unemploy/csv/ar8401.csv"
MAP = "https://oui.doleta.gov/dmstree/handbooks/402/402_4/4024c6/4024c6.pdf#page=66"
STATES = ("OR", "WA")
YEARS = (2019, 2020)
BALANCE_FIELDS = ("c5", "c6", "c7", "c8", "c18", "c9")
DEPOSIT_FIELDS = ("c11", "c12", "c13", "c14")
ISSUE_FIELDS = ("c15", "c16", "c17")
FIELDS = (*BALANCE_FIELDS, *DEPOSIT_FIELDS, *ISSUE_FIELDS)
DATES = tuple(date(y, m, monthrange(y, m)[1]).isoformat()
              for y in YEARS for m in range(1, 13))
FRAME = {(s, d) for s in STATES for d in DATES}


def project(raw):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    header = reader.fieldnames or []
    if not {"st", "rptdate", *FIELDS} <= set(header) or len(set(header)) != len(header):
        raise ValueError("unexpected ETA 8401 columns")
    selected = {}
    for row in reader:
        s, d = row["st"], row["rptdate"]
        if s not in STATES or not d or d[:4] not in {"2019", "2020"}:
            continue
        if (s, d) not in FRAME or (s, d) in selected:
            raise ValueError("unexpected date or duplicate panel row")
        values = {}
        for k in FIELDS:
            v = row[k]
            if v is None or not re.fullmatch(r"-?[0-9]+", v):
                raise ValueError(f"invalid whole-dollar amount: {s} {d} {k}")
            values[k] = int(v)
        selected[s, d] = {"state": s, "end": d, **values}
    if set(selected) != FRAME:
        raise ValueError("missing state-month rows in the selected panel")
    return {
        "schema": "institutional-lab/eta-8401-or-wa/v1",
        "source": SOURCE,
        "map": MAP,
        "source_sha256": sha256(raw).hexdigest(),
        "rows": [selected[k] for k in sorted(selected)],
    }


def render(payload):
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("raw_csv", type=Path)
    print(render(project(cli.parse_args().raw_csv.read_bytes())), end="")
