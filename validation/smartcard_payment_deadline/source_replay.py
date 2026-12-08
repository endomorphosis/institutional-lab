"""Audit the pinned manuscript's exact timing endpoint and printed rows."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys


def verify(pdf, source):
    if sha256(pdf.read_bytes()).hexdigest() != source["pdf_sha256"]:
        raise ValueError("unexpected Smartcards manuscript bytes")
    def page(number):
        n = str(number)
        return subprocess.check_output(
            ["pdftotext","-f",n,"-l",n,"-layout",str(pdf),"-"], text=True
        )

    text = page(source["pdf_page"])
    if ("Table 2: Access to payments" not in text
        or not re.search(rf"\s{source['printed_page']}\s*\Z", text)
        or "average lag (in days) between work done and payment received on NREGS" not in text
        or "deviation from the week-specific median mandal-level lag" not in text
        or not re.search(r"^\s*Level[ \t]+.*(?:Indiv-Week[ \t]*){4}$", text, re.M)
        or not re.search(r"^\s*Survey[ \t]+.*NREGS(?:[ \t]+NREGS){3}[ \t]*$", text, re.M)):
        raise ValueError("wrong timing table or endpoint")
    header, _ = text.split("The dependent variable",1)
    if source["columns"] != [5,6,7,8] or not re.search(r"\(5\)\s+\(6\)\s+\(7\)\s+\(8\)", header):
        raise ValueError("timing columns missing")
    num = r"-?(?:\d+(?:\.\d+)?|\.\d+)"
    t = re.search(r"^\s*Treatment\s+([^\n]+)\n\s*([^\n]+)", header, re.M)
    m = re.search(r"^\s*Control Mean\s+([^\n]+)", header, re.M)
    c = re.search(r"^\s*N\. of cases\s+([^\n]+)", header, re.M)
    if not (t and m and c):
        raise ValueError("timing rows not found")
    rows = dict(effect=re.findall(num,t[1]),se=re.findall(num,t[2]),control_mean=re.findall(num,m[1]),
                cases=[int(i) for i in re.findall(r"\d+",c[1])])
    if not all(len(v)==8 for v in rows.values()):
        raise ValueError("wrong table column count")
    observed = {k:v[4:] for k,v in rows.items()}
    if any(v != source[k] for k,v in observed.items()):
        raise ValueError("transcription mismatch")
    threshold = source["deadline_inclusive_days"]
    if f"{threshold} days prescribed by law (Table 2)" not in page(source["threshold_pdf_page"]):
        raise ValueError("paper's comparison deadline differs")
    figure = page(source["figure4_pdf_page"])
    if ("(b) Payment Lag: NREGS" not in figure or "Figure 4: Quantile Treatment Effects on Key Outcomes" not in figure
        or "vector of residuals from a linear regression" not in figure):
        raise ValueError("figure outcome scope not verified")
    method = ' '.join(page(source['appendix_definition_pdf_page']).split())
    if ('Payment Lag:' not in method or 'the respective study week' not in method
        or 'the date of the payment' not in method):
        raise ValueError('lag start and end not verified')
    return observed


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: python -m validation.smartcard_payment_deadline.source_replay PDF")
    source=json.loads(Path(__file__).with_name("source.json").read_bytes())
    print(json.dumps(verify(Path(sys.argv[1]),source),sort_keys=True))
