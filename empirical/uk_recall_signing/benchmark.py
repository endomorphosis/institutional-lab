"""Reported UK recall signing margins, not an estimate of behavior or substitution."""

import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
RUTHERGLEN = "Rutherglen and Hamilton West"


def as_count(n):
    if type(n) is not int or n < 0:
        raise ValueError("Counts must be nonnegative integers")
    return n


def threshold(eligible):
    return (as_count(eligible)+9)//10


def channels(row):
    """Conditionally partition the final count into postal and nonpostal."""
    valid, rejects, included, returned = (as_count(row[key]) for key in
        ("valid","final_rejected","postal_included","postal_returned"))
    other_included = valid+rejects-included
    if not included <= returned or other_included < 0:
        raise ValueError("Channel counts have incompatible denominators")
    low = max(0,rejects-other_included)
    high = min(rejects,included)
    observed = row["postal_final_rejected"]
    if observed is not None:
        if not low <= as_count(observed) <= high:
            raise ValueError("Postal final rejections outside feasible range")
        low = high = observed

    def witness(postal_rejected):
        other_rejected = rejects-postal_rejected
        return {
            "postal_rejected": postal_rejected, "postal_valid": included-postal_rejected,
            "nonpostal_rejected": other_rejected,
            "nonpostal_valid": other_included-other_rejected,
        }

    witnesses = [witness(high),witness(low)]
    return {"postal_pre_count_excluded":returned-included, "nonpostal_included":other_included,
            "postal_valid_bounds":[included-high,included-low],
            "nonpostal_valid_bounds":[witnesses[1]["nonpostal_valid"],witnesses[0]["nonpostal_valid"]],
            "endpoint_witness_order":["minimum_valid_postal","maximum_valid_postal"],
            "endpoint_witnesses":witnesses}


def corrected_register(row):
    """Sensitivity if exactly those entries are removed with no other changes."""
    n,v,k = (as_count(row[key]) for key in ("eligible","valid","erroneous_entries"))
    if not v <= n or not k <= n:
        raise ValueError("Incompatible conditional correction")
    min_removed, max_removed = max(0,k-(n-v)), min(k,v)
    corrected = n-k
    t = threshold(corrected)
    low,high = v-max_removed,v-min_removed
    return {"register_after_removal":corrected, "threshold":t,
            "valid_signers_removed_bounds":[min_removed,max_removed],
            "remaining_valid_bounds":[low,high], "margin_bounds":[low-t,high-t],
            "endpoint_witnesses":[
                {"valid_removed":removed, "other_removed":k-removed,
                 "valid_kept":v-removed, "other_kept":(n-v)-(k-removed)}
                for removed in (max_removed,min_removed)]}


def derive(rows):
    if set(rows) != {"Blackpool South",RUTHERGLEN,"Wellingborough"}:
        raise ValueError("Unexpected case frame")
    out = {}
    for case,row in rows.items():
        state = row["status"]
        if case == "Blackpool South":
            if state != "terminated_early_after_resignation" or any(row[k] is not None
                    for k in ("eligible","valid","final_rejected")):
                raise ValueError("Early closure cannot be scored as a completed petition")
            out[case] = {"observed":row, "threshold":None, "margin":None,
                         "valid_channel_bounds":None, "outcome_classification":None}
            continue
        if state != "completed" or not as_count(row["valid"]) <= as_count(row["eligible"]):
            raise ValueError("Incompatible completed petition totals")
        t = threshold(row["eligible"])
        result = channels(row)
        if row["valid"] + row["final_rejected"] > row["eligible"]:
            raise ValueError("Count exceeds eligible denominator")
        result["fixed_deletion_either_channel_sufficient"] = {
            k: result[k+"_valid_bounds"][1]>=t for k in ("postal","nonpostal")
        }
        result["minimum_contribution_with_other_at_its_maximum"] = {
            "postal":max(0,t-result["nonpostal_valid_bounds"][1]),
            "nonpostal":max(0,t-result["postal_valid_bounds"][1]),
        }
        out[case] = {"observed":row, "threshold":t, "margin":row["valid"]-t,
                     "computed_minus_reported_threshold":t-as_count(row["reported_threshold"]),
                     "channels":result}
        if case == RUTHERGLEN:
            out[case]["alternate_eligible_threshold_only"] = threshold(row["alternate_eligible"])
            out[case]["conditional_register_correction"] = corrected_register(row)
    return {
        "schema":"institutional-lab/uk-recall-signing/v1",
        "cases":out,
        "scope":("Nonpostal is the complement and may include proxy/other; bounds depend on aligned "
                 "final count and reported channel totals. Fixed deletion only, no substitution, "
                 "time-shortening, replacement-vote, causal or regime inference."),
    }


def _capture(text, pattern):
    hits = re.findall(pattern,text)
    if len(hits)!=1:
        raise ValueError(f"Expected unique official source clause: {pattern}")
    return hits[0]


def _integer(raw):
    return int(raw.replace(",",""))


def extract(texts):
    ec,r,w = (texts[k] for k in ("election_commission","rutherglen","wellingborough"))
    ec = " ".join(unescape(re.sub(r"<[^>]+>"," ",ec)).split())
    r,w = (" ".join(v.split()) for v in (r,w))
    eligible_r = _integer(_capture(r,r"The total electorate was ([\d,]+)"))
    valid_r = _integer(_capture(r,r"total number of valid signatures to the petition was ([\d,]+)"))
    final_r = _integer(_capture(r,r"rejected signing sheets on the grounds of being unmarked was ([\d,]+)"))
    threshold_r = _integer(_capture(r,r"threshold of 10% of electorate was ([\d,]+)"))
    eligible_w = _integer(_capture(w,r"Number of ([\d,]+) registered electors eligible to sign"))
    valid_w = _integer(_capture(w,r"Number of ([\d,]+) registered eligible electors who validly signed"))
    final_w = _integer(_capture(w,r"Total number of ([\d,]+) rejected signing sheets"))
    threshold_w = _integer(_capture(ec,r"79,402, meaning that the threshold for the petition to be successful was ([\d,]+)"))
    alt = _integer(_capture(ec,r"A total of ([\d,]+) people in Rutherglen and Hamilton West and 79,402"))
    wrong = _integer(_capture(ec,r"that ([\d,]+) people were erroneously included in the register for the recall petition"))
    r_post = tuple(map(_integer,_capture(ec,r"A total of ([\d,]+) completed postal ballot packs were returned and ([\d,]+) were included in the count \(62 were not included")))
    w_post = tuple(map(_integer,_capture(ec,r"A total of ([\d,]+) postal ballot packs were returned,.*?Of those, ([\d,]+) were included in the count \(([\d,]+) were then rejected")))
    _capture(ec,r"Blackpool South after.*?ended early on 25 March after Scott Benton’s resignation")
    return {
        "Blackpool South":{"status":"terminated_early_after_resignation",
                           "eligible":None,"valid":None,"final_rejected":None},
        RUTHERGLEN:{"status":"completed","eligible":eligible_r,"valid":valid_r,
                    "final_rejected":final_r,"reported_threshold":threshold_r,
                    "alternate_eligible":alt,"erroneous_entries":wrong,
                    "postal_returned":r_post[0],"postal_included":r_post[1],
                    "postal_final_rejected":None,
                    "reported_percent":_capture(ec,r"11,896 valid signers, amounting to ([\d.]+%)")},
        "Wellingborough":{"status":"completed","eligible":eligible_w,"valid":valid_w,
                          "final_rejected":final_w,"reported_threshold":threshold_w,
                          "postal_returned":w_post[0],"postal_included":w_post[1],
                          "postal_final_rejected":w_post[2],
                          "reported_percent":_capture(ec,r"10,505 valid signatures, equal to ([\d.]+%)")},
    }


def verify_sources(root):
    pins = json.loads((HERE/"sources.json").read_bytes())
    required = {"election_commission","rutherglen","wellingborough"}
    if not required <= pins.keys():
        raise ValueError("Missing source pins")
    texts = {}
    for key,pin in pins.items():
        p = root/pin["local_name"]
        data = p.read_bytes()
        if sha256(data).hexdigest()!=pin["sha256"] or len(data)!=pin["bytes"]:
            raise ValueError(f"{key}: source byte digest or size mismatch")
        if key in required:
            if p.suffix.lower()==".pdf":
                data = subprocess.run(["pdftotext","-layout","-","-"],input=data,
                                      check=True,capture_output=True).stdout
            texts[key] = data.decode()
    return extract(texts)

def encode(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"))+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir",type=Path)
    args = parser.parse_args()
    retained = json.loads((HERE/"source_rows.json").read_bytes())
    if args.source_dir is not None and verify_sources(args.source_dir)!=retained:
        raise ValueError("Raw replay differs from retained observations")
    print(encode(derive(retained)),end="")
