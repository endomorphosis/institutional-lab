"""Independently recover the printed possession rates from the pinned PDFs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


DISTRICT_SHA = "9db51c09807c04483a50d6805ee0a6f1bb76794144b3eed6878147d63e0b6a33"
HOUSING_SHA = "b82b46a2270a0b44ed503d43a589e3a985ed995967c69893f15113ddbbd10ae1"
RATE = r"0?\.([0-9]{2})(?![0-9])"


def read_pages(pdf: Path, first: int, last: int) -> str:
    return subprocess.run(
        ["pdftotext", "-layout", "-enc", "UTF-8", "-f", str(first),
         "-l", str(last), str(pdf.resolve()), "-"],
        check=True, capture_output=True, encoding="utf-8",
    ).stdout


def rates(text: str, pattern: str) -> tuple[int, int]:
    hits = re.findall(pattern, text, flags=re.MULTILINE)
    if len(hits) != 1:
        raise ValueError(f"Expected exactly one printed rate pair: {pattern!r}")
    treatment, control = hits[0]
    return int(treatment), int(control)


def table_row(text: str, label: str) -> tuple[int, int]:
    return rates(text, rf"^[ \t]*{re.escape(label)}\s+{RATE}[ \t]+{RATE}")


def extract(district: Path, housing: Path) -> dict[str, tuple[int, int]]:
    if sha256(district.read_bytes()).hexdigest() != DISTRICT_SHA:
        raise ValueError("Unexpected District Court PDF SHA-256")
    if sha256(housing.read_bytes()).hexdigest() != HOUSING_SHA:
        raise ValueError("Unexpected Housing Court PDF SHA-256")
    d27 = read_pages(district, 27, 27).split("TABLE 3: RESULTS FOR POSSESSION VARIABLES,", 1)[1]
    d28 = read_pages(district, 28, 28)
    h26 = read_pages(housing, 26, 26)
    h43, h44, _ = read_pages(housing, 43, 44).split("\f")
    if not re.search(
        r"^\s*40\s+For the actual possession variable, the Housing Court Study figures "
        r"include both notice to quit and\s+43\s*$", h43, re.MULTILINE,
    ):
        raise ValueError("Housing Court footnote 40 does not lead into the next page as expected")
    return {
        "district_actual": table_row(d27, "Actual Possession, Evictor"),
        "district_judgment": table_row(d27, "Judgment of Possession, Evictor"),
        "district_writ": table_row(
            d28.split("Table 3: Results for Possession Variables:", 1)[0],
            "Execution Writ for Possession Issued,",
        ),
        "district_weighted_actual": rates(
            d28, r"^[ \t]*88 Weighted figures [^\n]*\n[ \t]*weighted figures for the "
            rf"“Actual Possession, Evictor” variable are {RATE} treated versus {RATE} control,",
        ),
        "housing_all_actual": table_row(h26, "Actual Possession, Evictor"),
        "housing_judgment": table_row(h26, "Judgment Possession, Evictor"),
        "housing_writ": table_row(h26, "Writ Execution Possession, Evictor"),
        "housing_complaint_actual": rates(
            h44,
            r"^complaint cases\. If we limit the analysis to complaint cases only, the results "
            rf"are even less favorable to the\s+occupants: in {RATE} of treated group complaint "
            rf"cases, versus {RATE} of the control group, the evictor obtained\s+possession\.",
        ),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("district", type=Path)
    cli.add_argument("housing", type=Path)
    args = cli.parse_args()
    print(json.dumps(extract(args.district, args.housing), sort_keys=True))
