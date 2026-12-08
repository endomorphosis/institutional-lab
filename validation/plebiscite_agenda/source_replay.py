"""Read the printed type-row counts, not data on individual choices."""

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys


def verify(pdf, source):
    if sha256(pdf.read_bytes()).hexdigest() != source["pdf_sha256"]:
        raise ValueError("unexpected source PDF bytes")
    pg = str(source["pdf_page"])
    text = subprocess.check_output(
        ["pdftotext", "-f", pg, "-l", pg, "-layout", str(pdf), "-"], text=True
    )
    header = re.search(r"TABLE\s+4\.\s+Impact of Plebiscites on Project Type", text)
    if not header:
        raise ValueError("missing expected source table")
    table = text[header.end():].split("Notes:", 1)[0]
    if "Available Project Types" not in table or "Whole Sample" not in table:
        raise ValueError("missing alternative-set specifications")
    values = {}
    for label, parser in (("Observations", int), ("p value from joint test", str)):
        match = re.search(rf"^\s*{label}\s+([0-9. ]+)$", table, re.MULTILINE)
        if not match:
            raise ValueError(f"source lacks {label} row")
        values[label] = [parser(x) for x in match.group(1).split()]
    if values["Observations"] != source["observation_counts"] or values["p value from joint test"] != source["printed_joint_p"]:
        raise ValueError("source transcription differs")
    if not re.search(rf"\s{source['journal_page']}\s*\Z", text):
        raise ValueError("unexpected journal page")
    return values


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -m validation.plebiscite_agenda.source_replay PDF")
    source = json.loads(Path(__file__).with_name("source.json").read_bytes())
    print(json.dumps(verify(Path(sys.argv[1]), source), sort_keys=True))
