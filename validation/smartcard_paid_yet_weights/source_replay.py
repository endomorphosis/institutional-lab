"""Reproduce the exact published payment block without worksite counts."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys


def verify(pdf, source):
    if sha256(pdf.read_bytes()).hexdigest()!=source["pdf_sha256"]:
        raise ValueError("unexpected Smartcards manuscript bytes")

    def page(number):
        n=str(number)
        return subprocess.check_output(
            ["pdftotext","-f",n,"-l",n,"-layout",str(pdf),"-"],text=True
        )

    text=page(source["table_pdf_page"])
    normalized=" ".join(text.split())
    if ("Table E.2: Other leakage robustness results" not in text
        or not re.search(rf"^\s*{source['table_printed_page']}[ \t]*$",text,re.M)
        or "Paid yet for a given period" not in normalized
        or "at the time of the survey, weighted by the official payment amount" not in normalized
        or "Level GP GP Indiv-Week Indiv-Week Indiv-Week Indiv-Week" not in normalized
        or not re.search(r"\(3\)\s+\(4\)\s+\(5\)\s+\(6\)",text)):
        raise ValueError("wrong table, unit, weight or endpoint")
    method=" ".join(page(source["appendix_text_page"]).split())
    if ("E.4 Payment timing" not in method or "whether they have been paid yet" not in method
        or "an average of ten weeks" not in method):
        raise ValueError("interview endpoint not verified")
    if source["columns"]!=[3,4,5,6]:
        raise ValueError("wrong column block")
    number=r"-?(?:\d+(?:\.\d+)?|\.\d+)"

    def values(label,next_line=False):
        pattern=r"^[ \t]*"+re.escape(label)+r"[ \t]+([^\n]+)"
        if next_line:
            pattern+=r"\n[ \t]+([^\n]+)"
        rows=re.search(pattern,text,re.M)
        if not rows:
            raise ValueError(f"missing table row {label}")
        return tuple(re.findall(number,x) for x in rows.groups())

    effect,se=values("Treatment",True)
    means,=values("Control Mean")
    counts,=values("N. of cases")
    first,fse=values("Treatment X First 4 weeks",True)
    last,lse=values("Treatment X Last 3 weeks",True)
    eq,=values("p-value: first 4 weeks = last 3 weeks")
    if tuple(map(len,(effect,se,means,counts,first,fse,last,lse,eq)))!=(4,4,6,6,2,2,2,2,2):
        raise ValueError("cell count drift")
    observed=dict(control_mean=means[2:],cases=[int(x) for x in counts[2:]],
                  all_weeks_effect=effect[2:],all_weeks_se=se[2:],first_four_effect=first,
                  first_four_se=fse,last_three_effect=last,last_three_se=lse,first_vs_last_p=eq)
    if any(v!=source[k] for k,v in observed.items()):
        raise ValueError("transcription mismatch")
    return observed


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: python -m validation.smartcard_paid_yet_weights.source_replay PDF")
    source=json.loads(Path(__file__).with_name("source.json").read_bytes())
    print(json.dumps(verify(Path(sys.argv[1]),source),sort_keys=True))
