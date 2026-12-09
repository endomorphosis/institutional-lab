"""A sourced stage replay, not an individual eligibility or receipt model."""
from datetime import date
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text())


def lexical_replay(directory):
    """Check selected literals against exact originals; fail on byte drift."""
    directory = Path(directory)
    source = {}
    manifest = read("sources.json")
    observed = read("observed.json")
    paid = observed["retroactive_people_paid"]
    sent = observed["dispatch_milestone"]
    records = observed["existing_beneficiary_records"]
    claims = observed["new_claims"]

    def pretty(iso, abbr=False):
        day = date.fromisoformat(iso)
        return f"{day:%b}. {day.day}" if abbr else f"{day:%B} {day.day}, {day.year}"

    def month(iso):
        return date.fromisoformat(iso + "-01").strftime("%B %Y")

    def million(x):
        return f"{x / 10**6:g} million"

    def billion(x):
        return f"${x / 10**9:g} billion"

    required = {
        "law.html": (f"Public Law {observed['law']}",
                     "Legislative history--" + observed["measure"].replace("R.", "R. "),
                     f"{pretty(observed['house_passage'], True)}, considered and passed House",
                     f"{pretty(observed['senate_passage'], True)}, considered and passed Senate",
                     f"Approved {pretty(observed['enactment'])}",
                     "benefits payable under title II of the Social Security Act for months after December 2023"),
        "launch.html": (pretty(observed["payment_launch_announcement"]),
                        "immediately beginning to pay retroactive benefits",
                        "as of " + month(observed["first_applicable_benefit_month"])),
        "paid.html": (f"Through {pretty(paid['as_of'])}",
                      f"paid {paid['value']:,} people more than {billion(paid['dollars_strictly_over'])} in retroactive payments",
                      "beginning in April for people’s March benefit"),
        "sent.html": (pretty(sent["as_of"]),
                      f"completing over {million(sent['value_strictly_over'])} payments"),
        "followup.html": (pretty(sent["dollars_reported_on"]),
                          f"completed sending over {million(sent['value_strictly_over'])} payments, totaling {billion(sent['reported_dollars'])}",
                          f"identified about {million(records['approximate'])} current Social Security beneficiaries",
                          f"completed actions on these records by {pretty(records['as_of'])}",
                          f"received over {claims['value_strictly_over']:,} new claims",
                          f"processed {claims['reported_percent_processed']}% of these new claims",
                          "may still be working to process your application"),
    }
    if set(manifest) != set(required):
        raise ValueError("unexpected source set")
    for name, pin in manifest.items():
        raw = (directory / name).read_bytes()
        if len(raw) != pin["bytes"] or sha256(raw).hexdigest() != pin["sha256"]:
            raise ValueError(f"{name}: source byte mismatch")
        text = raw.decode("utf-8")
        if name != "law.html":
            tag = "main" if name == "followup.html" else "article"
            scoped = re.search(fr"<{tag}\b[^>]*>(.*?)</{tag}>", text, flags=re.S | re.I)
            if scoped is None:
                raise ValueError(f"{name}: missing body")
            text = scoped.group(1)
        source[name] = " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).upper().split())
        for literal in required[name]:
            if literal.upper() not in source[name]:
                raise ValueError(f"{name}: missing source phrase {literal}")
    if (claims["reported_on"] != sent["dollars_reported_on"] or
        records["reported_on"] != sent["dollars_reported_on"] or
        records["as_of"] != sent["as_of"]):
        raise ValueError("follow-up boundary mismatch")
    return len(source)


def elapsed(start, stop):
    """Day-level gaps only; YYYY-MM is not a date in this assay."""
    delta = (date.fromisoformat(stop) - date.fromisoformat(start)).days
    if delta < 0:
        raise ValueError("negative elapsed interval")
    return delta


def comparable_counts(earlier, later):
    """Require both a shared unit and an explicitly linked counting frame."""
    return (earlier["unit"] == later["unit"] and
            bool(earlier.get("linked_frame")) and
            earlier["linked_frame"] == later.get("linked_frame"))


def report(observed=None):
    observed = read("observed.json") if observed is None else observed
    old = HERE.parent / "house_discharge_cohort"
    prior = json.loads((old / "observed.json").read_text())
    baseline = json.loads((old / "report.json").read_text())
    matches = [r for r in prior["reached"] if r["petition"] == observed["petition"]]
    outcomes = [r for r in baseline["reached"] if r["petition"] == observed["petition"]]
    if len(matches) != 1 or len(outcomes) != 1:
        raise ValueError("nonunique House bridge")
    match, outcome = matches[0], outcomes[0]
    if (observed["congress"] != baseline["congress"] or
        observed["measure"] != f"H.R.{match['events']['bill']}" or
        observed["house_passage"] != match["passage"]["date"] or
        not outcome["suspension_passage_recorded"] or outcome["direct_passage_recorded"]):
        raise ValueError("House bridge mismatch")
    house, senate, enact = (observed[k] for k in ("house_passage", "senate_passage", "enactment"))
    launch = observed["payment_launch_announcement"]
    paid = observed["retroactive_people_paid"]
    sent = observed["dispatch_milestone"]
    follow = sent["dollars_reported_on"]
    spans = dict(
        house_to_senate=elapsed(house, senate), senate_to_enactment=elapsed(senate, enact),
        house_to_enactment=elapsed(house, enact), enactment_to_launch=elapsed(enact, launch),
        enactment_to_paid_report=elapsed(enact, paid["as_of"]),
        enactment_to_sent_milestone=elapsed(enact, sent["as_of"]),
        house_to_paid_report=elapsed(house, paid["as_of"]),
        house_to_sent_milestone=elapsed(house, sent["as_of"]),
        launch_to_paid_report=elapsed(launch, paid["as_of"]),
        paid_report_to_sent_milestone=elapsed(paid["as_of"], sent["as_of"]),
        sent_to_followup=elapsed(sent["as_of"], follow),
    )
    return {"record": observed, "route": "same_measure_house_suspension_not_own_discharge",
            "house_roll": match["passage"]["roll"], "elapsed_civil_days": spans,
            "paid_to_sent_counts_comparable": comparable_counts(paid, sent),
            "individual_receipt_identified": False,
            "boundary": "aggregate agency reports; no linkage, causal effect, or regime parameter"}


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("use: python -m empirical.hr82_payment_delivery.replay [source_dir]")
    if len(sys.argv) == 2:
        lexical_replay(sys.argv[1])
    print(json.dumps(report(), indent=2, sort_keys=True))
