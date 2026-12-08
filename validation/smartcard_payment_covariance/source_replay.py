"""Reproduce the exact printed treatment, SE, means and count rows."""

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys


def verify(pdf, source):
    if sha256(pdf.read_bytes()).hexdigest()!=source["pdf_sha256"]:
        raise ValueError("unexpected source PDF bytes")
    pg=str(source["pdf_page"])
    text=subprocess.check_output(
        ["pdftotext","-f",pg,"-l",pg,"-layout",str(pdf),"-"],text=True
    )
    if ("Table 3: Official and survey reports of program benefits" not in text
            or not re.search(rf"\s{source['printed_page']}\s*\Z",text)):
        raise ValueError("unexpected Table 3 location")
    parts=re.split(r"^\s*\([ab]\) (?:NREGS|SSP)\s*$",text.split("This table reports",1)[0],flags=re.M)
    if len(parts)!=3:
        raise ValueError("missing expected panels")
    observed={}
    num=r"-?(?:\d+(?:\.\d+)?|\.\d+)"
    for name,panel in zip(("NREGS","SSP"),parts[1:],strict=True):
        effects=re.search(r"^\s*Treatment\s+([^\n]+)\n\s*([^\n]+)",panel,re.M)
        means=re.search(r"^\s*Control Mean\s+([^\n]+)",panel,re.M)
        counts=re.search(r"^\s*N\. of cases\s+([^\n]+)",panel,re.M)
        if not (effects and means and counts) or "BL GP Mean" not in panel:
            raise ValueError(f"{name}: required table row absent")
        d=dict(effect=re.findall(num,effects[1]),se=re.findall(num,effects[2]),
               control_mean=re.findall(num,means[1]),cases=[int(x) for x in re.findall(r"\d+",counts[1])])
        if any(source["panels"][name][k]!=v for k,v in d.items()):
            raise ValueError(f"{name}: printed data mismatch")
        observed[name]=d
    return observed


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: python -m validation.smartcard_payment_covariance.source_replay PDF")
    source=json.loads(Path(__file__).with_name("source.json").read_bytes())
    print(json.dumps(verify(Path(sys.argv[1]),source),sort_keys=True))
