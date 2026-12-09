"""Check the exact printed case counts, not a reconstruction of person-level records."""

import argparse
from hashlib import sha256
from pathlib import Path
import re
import subprocess

from validation.ccrb_charge_enforcement.assay import read_source


SERVED_LABELS = {
    "discipline": (
        "Resolved by Plea - Command Discipline A", "Resolved by Plea - Command Discipline B",
        "Resolved by Plea - Formalized Training", "Resolved by Plea - Charges and Specifications",
        "Retained by PC with Discipline",
    ),
    "no_discipline": (
        "Retained by PC without Discipline", "Case Dismissed by APU", "Went to Trial, MOS Found not Guilty",
        "Resolved by Plea - No Discipline", "MOS Resigned",
    ),
    "pending": ("Decision Pending with APU", "Decision Pending by NYPD"),
}
RETAINED_LABELS = {
    "discipline": ("Formalized Training", "Command Discipline A", "Command Discipline B"),
    "no_discipline": ("Retained without Discipline",),
    "pending": (),
}


def require(condition, why):
    if not condition:
        raise ValueError(why)


def verify(path: Path):
    s, _ = read_source()
    require(sha256(path.read_bytes()).hexdigest() == s["sha256"], "raw audit PDF digest changed")

    def page(key):
        n = str(s["pdf_pages"][key])
        raw = subprocess.run(["pdftotext", "-f", n, "-l", n, "-layout", str(path), "-"],
                             check=True, capture_output=True, text=True).stdout
        on_page = raw.strip().splitlines()[-1].strip()
        require(re.search(rf"\b{s['printed_pages'][key]}\b", on_page) is not None, "printed page changed")
        return raw.replace("–", "-").replace("−", "-")

    narrative = " ".join(page("footnote19").split())
    require("Between January 4, 2024 and May 29, 2025" in narrative, "frame issuance window changed")
    for fragment in (
        f"{s['served_total']} (86.3%) of {s['service_status_known']} cases",
        f"made against {s['officers_described']} MOS and recommended Charges and Specifications in {s['recommended']} cases.",
        f"no available information for {s['service_status_missing']} of the {s['recommended']} cases",
    ):
        require(fragment in narrative, f"cohort narrative count missing: {fragment}")
    methods = " ".join(page("scope").split())
    require("The scope of this audit was January 1, 2024 through September 30, 2025." in methods,
            "audit scope window changed")

    def count(body, label):
        values = re.findall(rf"^.*?{re.escape(label)}\s+(\d+)\s*$", body, re.MULTILINE)
        require(len(values) == 1, f"ambiguous or missing audit row: {label}")
        return int(values[0])

    for key, group, title, labels, total in (
        ("table10", "served", "Table 10: Cases Outcomes Where Charges Were Served", SERVED_LABELS,
         ("Grand Total", s["served_total"])),
        ("table11", "internally_retained_without_service", "Table 11: Case Outcomes Where Charges Were Not Served",
         RETAINED_LABELS, ("Charges not Served Grand Total", s["internally_retained_without_service_total"])),
    ):
        body = page(key)
        require(title in body, "unexpected disposition table")
        for status, rows in labels.items():
            raw_counts = tuple(count(body, label) for label in rows)
            expected = tuple(n for _, n in s[group][status])
            require(raw_counts == expected, f"{key}: {status} has different values")
        require(count(body, total[0]) == total[1], f"{key}: printed total changed")
    print("Exact PDF verified: footnote 19, Tables 10–11, and audit scope; no person records.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audit_pdf", type=Path)
    verify(parser.parse_args().audit_pdf)
