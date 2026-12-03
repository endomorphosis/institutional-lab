"""Compare two Cohesion budget records and report a separate preliminary RRF assessment."""

import argparse
from datetime import date
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess

SOURCE = Path(__file__).with_name("source_observations.json")
SOURCE_SHA256 = "61913870d913cee2559a392e1f64f64b42fdf9776999ea133d0d06ba2d82d962"
PRIOR_PATH = "empirical/eu_commitment_vintages/benchmark.json"
PRIOR = SOURCE.parents[2] / PRIOR_PATH
PRIOR_SHA256 = "385db8a484a1383886c0ac683b0da5e4420c9e8f3d2b5910d7ffc26df948a571"
FIELDS = ("additional_commitment_appropriations_eur", "additional_payment_appropriations_eur")
LINES = ("05.02.01", "05.03.01", "07.02.01", "09.03.01")


def _read(path, expected, size=None):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected or (size is not None and len(raw) != size):
        raise ValueError(f"source byte pin mismatch: {path.name}")
    return raw


def _fields(obj, keys, label):
    if type(obj) is not dict or obj.keys() != set(keys):
        raise ValueError(f"unexpected fields: {label}")


def _count(value):
    if type(value) is not int or value < 0:
        raise ValueError("expected nonnegative integer count or EUR amount")
    return value


def _date(text):
    if type(text) is not str or re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text) is None:
        raise ValueError("expected ISO calendar date")
    return date.fromisoformat(text)


def _prior_amounts(prior):
    if prior["schema"] != "eu-conditionality-commitment-vintages-benchmark-v1":
        raise ValueError("unexpected Run375 benchmark schema")
    transfer = prior["commission_transfer_reconciliation"]
    if transfer["target_budget_year"] != 2026 or transfer["price_basis"] != "current_prices":
        raise ValueError("incompatible Run375 budget year or price basis")
    rows = {}
    for row in transfer["lines_as_transcribed"]:
        key = row["budget_line"]
        amounts = row["eur_by_original_commitment_year"]
        if key in rows or key not in LINES:
            raise ValueError("unexpected or duplicate Run375 line")
        _fields(amounts, ("2024", "2025"), "Run375 source vintages")
        rows[key] = {year: _count(amount) for year, amount in amounts.items()}
    if set(rows) != set(LINES):
        raise ValueError("incomplete Run375 lines")
    if sum(sum(v.values()) for v in rows.values()) != transfer["published_and_recomputed_eur_combined"]:
        raise ValueError("inconsistent combined amount in Run375")
    return rows


def _cohesion(draft, prior):
    _fields(draft, ("budget_year", "rows", "reported_total"), "Cohesion draft section 2.2")
    if type(draft["budget_year"]) is not int or draft["budget_year"] != 2026:
        raise ValueError("unexpected draft budget year")
    previous = _prior_amounts(prior)
    _fields(draft["reported_total"], FIELDS, "Cohesion printed total")
    lines, sums = {}, dict.fromkeys(FIELDS, 0)
    for row in draft["rows"]:
        _fields(row, ("budget_line", *FIELDS), "Cohesion draft row")
        key = row["budget_line"]
        if key in lines or key not in previous:
            raise ValueError("unexpected or duplicate Cohesion reinstatement line")
        commitment, payment = (_count(row[f]) for f in FIELDS)
        expected = sum(previous[key].values())
        if commitment != expected:
            raise ValueError(f"cross-document commitment mismatch at {key}")
        if payment != 0:
            raise ValueError(f"nonzero incremental payment appropriation at {key}")
        sums[FIELDS[0]] += commitment
        sums[FIELDS[1]] += payment
        lines[key] = {**row, "run375_original_vintage_amounts_eur": previous[key],
                      "run375_commitment_amount_sum_eur": expected}
    if set(lines) != set(previous):
        raise ValueError("incomplete four-line Cohesion reconciliation")
    if any(sums[f] != _count(draft["reported_total"][f]) for f in FIELDS):
        raise ValueError("recomputed Cohesion totals differ from the printed total")
    return {
        "record": "commission_draft_amending_budget_section_2_2",
        "budget_year": draft["budget_year"],
        "lines": [lines[key] for key in LINES],
        "printed_and_recomputed_total": sums,
        "zero_incremental_payment_appropriation_rows": len(lines),
        "existing_payment_appropriations_eur_observed": None,
        "actual_disbursement_eur_observed": None,
        "scope": ("Changes proposed on these four lines, not the entire draft budget, "
                  "a payment-authorisation decision, or a cash receipt."),
    }


DATES = (
    "completion_deadline", "request_submission_deadline", "preliminary_assessment_indicative_by",
    "efc_opinion_indicative_by", "payment_authorisation_indicative_by", "commission_payment_deadline",
    "observed_request_submitted", "observed_preliminary_assessment_dated",
)


def _rrf(assessment, stage_dates):
    request_g = "first_non_repayable_support_installment_items_in_request"
    request_l = "first_loan_support_installment_items_in_request"
    procedure = "procedure_may_lead_to_proportionate_reduction"
    suspend = "payment_time_limit_suspended_for_amount_that_may_be_reduced_from_grant"
    period = "months_to_submit_observations_from_communication"
    _fields(assessment, ("country", "assessment_stage", request_g, request_l, "overall_items_in_request",
                         "overall_preliminarily_positive", "sole_preliminarily_unsatisfactory",
                         procedure, suspend, period), "RRF preliminary")
    if (assessment["country"] != "Hungary" or
            assessment["assessment_stage"] != "preliminary_commission_assessment_transmitted_to_efc"
            or assessment[procedure] is not True or assessment[suspend] is not True
            or _count(assessment[period]) != 2):
        raise ValueError("unexpected RRF assessment stage or scope")
    exception = assessment["sole_preliminarily_unsatisfactory"]
    _fields(exception, ("milestone_id", "installment"), "sole RRF exception")
    if _count(exception["milestone_id"]) != 93 or exception["installment"] != "non_repayable_support":
        raise ValueError("unexpected RRF exception")
    grant, loan, all_items, all_positive = map(_count, (
        assessment[request_g], assessment[request_l], assessment["overall_items_in_request"],
        assessment["overall_preliminarily_positive"],
    ))
    if grant < 1 or loan < 1 or grant + loan != all_items or grant + loan - 1 != all_positive:
        raise ValueError("RRF count partition does not reconcile")

    _fields(stage_dates, DATES, "RRF dates")
    dates = {key: _date(stage_dates[key]) for key in DATES}
    planned = [dates[key] for key in DATES[:6]]
    submitted, preliminary = (dates[key] for key in DATES[6:])
    if any(a >= b for a, b in zip(planned, planned[1:])) or not submitted <= planned[1] or submitted >= preliminary:
        raise ValueError("invalid planned or observed chronology")
    return {
        "assessment": assessment,
        "preliminary_item_count_breakdown": {
            "first_non_repayable_support_installment": {"positive": grant-1, "items_in_request": grant},
            "first_loan_support_installment": {"positive": loan, "items_in_request": loan},
            "combined": {"positive": all_positive, "items_in_request": all_items},
            "interpretation": "Grant and loan positives derived from overall counts and sole grant exception; not euro weights.",
        },
        "closure_calendar_not_case_outcomes": {
            "completion_deadline": stage_dates[DATES[0]],
            "request_submission_deadline": stage_dates[DATES[1]],
            "preliminary_assessment_indicative_by": stage_dates[DATES[2]],
            "efc_opinion_indicative_by": stage_dates[DATES[3]],
            "payment_authorisation_indicative_by": stage_dates[DATES[4]],
            "commission_payment_deadline": stage_dates[DATES[5]],
        },
        "observed_dates_and_unobserved_stages_in_this_record": {
            "request_submitted": stage_dates[DATES[6]],
            "preliminary_assessment_dated": stage_dates[DATES[7]],
            "efc_opinion_date": None,
            "observations_period_communication_date": None,
            "final_reduction_decision_date": None,
            "payment_authorisation_date": None,
            "disbursement_date": None,
        },
        "amounts_not_identified_by_this_record": {
            "affected_grant_amount_eur": None,
            "final_reduction_eur": None,
            "authorised_payment_eur": None,
            "disbursement_eur": None,
        },
        "scope": ("A payment time-limit suspension for the potentially reduced non-repayable amount "
                  "is not a final reduction, a whole-installment suspension, or an authorised or paid amount. "
                  "The applicable methodology differentiates weights and adjustments by item; "
                  "counts cannot be used as shares of the request's money."),
    }


def evaluate(doc, prior):
    _fields(doc, ("schema", "sources", "cohesion_draft_reinstatement", "rrf_assessment",
                  "rrf_calendar_and_observed_events"), "normalized record")
    if doc["schema"] != "eu-hungary-payment-stage-transcription-v1":
        raise ValueError("unexpected normalized record schema")
    return {
        "schema": "eu-hungary-payment-stages-benchmark-v1",
        "sources": doc["sources"],
        "cohesion_commitment_and_payment_appropriation_changes": _cohesion(doc["cohesion_draft_reinstatement"], prior),
        "rrf_preliminary_payment_request_assessment": _rrf(doc["rrf_assessment"], doc["rrf_calendar_and_observed_events"]),
        "comparison_scope": ("Only the two Cohesion source tables are joined, by four budget lines. "
                             "The RRF request is a different instrument and unit of analysis. "
                             "No cross-instrument money totals, probabilities, cash or causal effects are inferred. "
                             "Null means the value is not established in these records, not zero or no event."),
    }


class _Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.stack = []

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.stack.append({"rows": [], "row": None, "cell": None})
        if not self.stack:
            return
        current = self.stack[-1]
        if tag == "tr":
            current["row"] = []
        elif tag in ("th", "td"):
            current["cell"] = []

    def handle_endtag(self, tag):
        if not self.stack:
            return
        current = self.stack[-1]
        if tag in ("td", "th") and current["cell"] is not None and current["row"] is not None:
            current["row"].append(" ".join("".join(current["cell"]).split()))
            current["cell"] = None
        elif tag == "tr" and current["row"] is not None:
            current["rows"].append(current["row"])
            current["row"] = None
        elif tag == "table":
            self.tables.append(self.stack.pop()["rows"])

    def handle_data(self, text):
        if self.stack and self.stack[-1]["cell"] is not None:
            self.stack[-1]["cell"].append(text)


def _budget_table(raw):
    page = _Tables()
    page.feed(raw.decode("utf-8-sig"))
    header = ["Budget line", "Name", "Commitment appropriations", "Payment appropriations"]

    def code(row):
        return ".".join(row[0].split()) if row else ""

    candidates = [table for table in page.tables if header in table and
                  len(set(map(code, table)) & set(LINES)) >= 3]
    if len(candidates) != 1:
        raise ValueError("could not isolate unique draft reinstatement table")
    target, rows, total = candidates[0], [], None
    for row in target:
        if row == header or row in (["EUR"], ["Section III – Commission"]):
            continue
        key = code(row)
        if key in LINES and len(row) == 4:
            rows.append({"budget_line": key, **dict(zip(FIELDS, map(_euros, row[2:]), strict=True))})
        elif row and row[0].casefold() == "total" and len(row) == 3 and total is None:
            total = dict(zip(FIELDS, map(_euros, row[1:]), strict=True))
        else:
            raise ValueError("unexpected draft reinstatement table row")
    return {"budget_year": 2026, "rows": rows, "reported_total": total}


def _euros(cell):
    if re.fullmatch(r"(?:0|[1-9][0-9]{0,2}(?: [0-9]{3})*)", cell) is None:
        raise ValueError("invalid printed euro integer")
    return int(cell.replace(" ", ""))


def _verify_preliminary_pdf(raw, doc):
    run = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, check=True, capture_output=True)
    layout = run.stdout.decode("utf-8")
    text = " ".join(" ".join(layout.split("\f")[:2]).split())
    counts = doc["rrf_assessment"]
    grant = counts["first_non_repayable_support_installment_items_in_request"]
    loan = counts["first_loan_support_installment_items_in_request"]
    required = (
        "20 November 2026", "on 30 September 2026", "31 August 2026",
        f"{grant} milestones and targets of the non-repayable support instalment and {loan} milestones",
        f'{counts["overall_preliminarily_positive"]} out of {counts["overall_items_in_request"]} milestones and targets',
        f'milestone {counts["sole_preliminarily_unsatisfactory"]["milestone_id"]} has not been satisfactorily fulfilled',
        "decided to suspend the time limit for the payment of the amount that may be reduced",
        "observations within two months from the communication of those conclusions",
    )
    if any(part not in text for part in required):
        raise ValueError("RRF PDF executive summary does not match the transcribed record")
    if _positive_headings(layout) != (grant-1, loan):
        raise ValueError("RRF PDF grant and loan headings do not match the derived positive counts")


def _positive_headings(layout):
    sections = re.split(r"^[ \t\f]*Loan support[ \t\f]*$", layout, flags=re.M)
    if len(sections) != 2:
        raise ValueError("RRF PDF must have one standalone loan section heading")
    heading = re.compile(
        r"^[ \t\f]*4\. Commission preliminary assessment:[ \t]*"
        r"(?:satisfactorily|satisfactory|successfully)[ \t]+fulfilled\.?[ \t\f]*$",
        flags=re.M | re.I,
    )
    return tuple(len(heading.findall(section)) for section in sections)


def build(verify_source_dir=None):
    norm = _read(SOURCE, SOURCE_SHA256)
    previous = _read(PRIOR, PRIOR_SHA256)
    doc, prior = json.loads(norm), json.loads(previous)
    result = evaluate(doc, prior)
    if verify_source_dir is not None:
        sources = doc["sources"]
        dab, rrf = (_read(verify_source_dir / sources[key]["raw_file"], sources[key]["sha256"], sources[key]["bytes"])
                    for key in ("draft_amending_budget", "rrf_preliminary"))
        if _budget_table(dab) != doc["cohesion_draft_reinstatement"]:
            raise ValueError("raw draft reinstatement table does not match the transcribed record")
        _verify_preliminary_pdf(rrf, doc)
    result["input_receipts"] = {
        "normalized_transcription": {"sha256": SOURCE_SHA256, "bytes": len(norm)},
        "run375_benchmark": {"path": PRIOR_PATH, "sha256": PRIOR_SHA256, "bytes": len(previous)},
        "raw_optional_verification_scope": "Two byte-pinned sources only: draft budget HTML and preliminary RRF PDF. "
                                           "Calendar and methodology are manually referenced official sources.",
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-source-dir", type=Path, help="optional directory with dab.html and rrf.pdf")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    protect = [SOURCE, PRIOR]
    if args.verify_source_dir is not None:
        protect.extend(args.verify_source_dir / name for name in ("dab.html", "rrf.pdf"))
    if args.output and any(args.output.resolve() == p.resolve() or
                           (args.output.exists() and p.exists() and args.output.samefile(p)) for p in protect):
        parser.error("output aliases pinned input")
    report = json.dumps(build(args.verify_source_dir), sort_keys=True, indent=2) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
