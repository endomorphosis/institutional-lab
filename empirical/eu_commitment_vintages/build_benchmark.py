"""Replay a bounded, manually transcribed EU commitment-vintage comparison."""

import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

SOURCE = Path(__file__).with_name("source_observations.json")
SOURCE_SHA256 = "9246df7aee547ec13ca82c2cb9092171630fd348c3bdaa7cc4711142015de3d1"
SOURCE_SCHEMA = "eu-conditionality-commitment-vintages-transcription-v1"
FUND_LINES = {"05.03.01", "05.02.01", "09.03.01", "07.02.01"}


def _fields(obj, expected, label):
    if type(obj) is not dict or obj.keys() != set(expected):
        raise ValueError(f"unexpected fields: {label}")


def _integer(n, label, minimum=0):
    if type(n) is not int or n < minimum:
        raise ValueError(f"invalid integer: {label}")
    return n


def _year(year):
    if _integer(year, "budget year", 1) > 9999:
        raise ValueError("budget year outside 1–9999")
    return year


def timing_screen(original_year, target_year):
    """Calendar-year timing only; assumes this is a post-lift transfer inquiry."""
    n, y = _year(original_year), _year(target_year)
    elapsed = y - n
    if elapsed <= 0:
        return "not_a_later_budget_year"
    if elapsed > 2:
        return "beyond_n_plus_2"
    return "within_later_year_window"


def _year_view(n, y):
    return {
        "original_commitment_year": n,
        "examined_budget_year": y,
        "last_year_under_n_plus_2": n + 2,
        "budget_year_minus_original_year": y - n,
        "post_lift_calendar_year_timing_only": timing_screen(n, y),
    }


def _transfer(transfer):
    _fields(transfer, ("source", "target_budget_year", "price_basis", "table_rows",
                       "published_eur_totals_by_original_commitment_year", "published_eur_combined_transfer"),
            "Commission transfer")
    if transfer["source"] != "mff_2026" or transfer["price_basis"] != "current_prices":
        raise ValueError("incompatible transfer source or price basis")
    target = _year(transfer["target_budget_year"])
    official = transfer["published_eur_totals_by_original_commitment_year"]
    _fields(official, ("2024", "2025"), "transferred vintages")
    if type(transfer["table_rows"]) is not list:
        raise ValueError("transfer lines must be a list")
    calculated = dict.fromkeys(official, 0)
    found = set()
    for line in transfer["table_rows"]:
        _fields(line, ("budget_line", "fund", "eur_by_original_commitment_year"), "fund line")
        code, amounts = line["budget_line"], line["eur_by_original_commitment_year"]
        if type(code) is not str or code not in FUND_LINES or code in found:
            raise ValueError("unknown or duplicate fund line")
        if type(line["fund"]) is not str or not line["fund"].strip():
            raise ValueError("missing fund label")
        found.add(code)
        _fields(amounts, official, "fund year amounts")
        for year, amount in amounts.items():
            calculated[year] += _integer(amount, "fund EUR amount")
    if found != FUND_LINES:
        raise ValueError("missing fund line")
    for year, amount in official.items():
        if _integer(amount, "published vintage EUR total") != calculated[year]:
            raise ValueError("fund rows do not sum to the published vintage total")
        if timing_screen(int(year), target) != "within_later_year_window":
            raise ValueError("reported transfer is outside the later-year timing window")
    combined = _integer(transfer["published_eur_combined_transfer"], "published combined EUR total")
    if sum(calculated.values()) != combined:
        raise ValueError("vintage totals do not sum to the published combined transfer")
    return target, calculated


def _cancellations(rows, target):
    if type(rows) is not list or len(rows) != 2:
        raise ValueError("need both annual-accounts cancellation records")
    found = {}
    for row in rows:
        _fields(row, ("original_commitment_year", "annual_accounts_financial_year", "cancelled_by_end_of_year",
                      "total_reported_eur_million", "of_which_ngeu_reported_eur_million", "source"),
                "annual-accounts cancellation")
        n = _year(row["original_commitment_year"])
        outturn = _year(row["cancelled_by_end_of_year"])
        if (n not in (2022, 2023) or n in found or outturn != n + 2
                or _year(row["annual_accounts_financial_year"]) != outturn
                or row["source"] != f"accounts_{outturn}"):
            raise ValueError("invalid, duplicate, or inconsistent cancellation vintage")
        total = _integer(row["total_reported_eur_million"], "reported cancellation EUR million")
        ngeu = _integer(row["of_which_ngeu_reported_eur_million"], "reported NGEU EUR million")
        if not 0 <= ngeu <= total or timing_screen(n, target) != "beyond_n_plus_2":
            raise ValueError("invalid cancellation subset or later-year timing")
        found[n] = {"observed_commitment_status": "definitively_cancelled_by_outturn_year",
                    "annual_accounts_amount_at_published_million_scale": row,
                    **_year_view(n, target)}
    return found


def _chronology(row, target):
    _fields(row, ("source", "adopted", "official_journal_publication", "effective_date_basis",
                  "notified_and_effective", "notification_date_source"), "Council action")
    adopt, effective, publish = (date.fromisoformat(row[k])
                                for k in ("adopted", "notified_and_effective", "official_journal_publication"))
    if (row["source"] != "council_lift" or row["notification_date_source"] != "notification_notice"
            or row["effective_date_basis"] != "on_notification"
            or not adopt <= effective <= publish or effective.year != target):
        raise ValueError("inconsistent Council action chronology")
    return row


def evaluate(observations):
    _fields(observations, ("schema", "sources", "observations"), "transcription")
    if observations["schema"] != SOURCE_SCHEMA:
        raise ValueError("incompatible transcription schema")
    _fields(observations["sources"], ("accounts_2024", "accounts_2025", "mff_2026", "council_lift",
                                     "notification_notice", "mff_rule", "conditionality_corrigendum"), "sources")
    observed = observations["observations"]
    _fields(observed, ("annual_accounts_cancellations", "commission_transfer", "council_lift"), "observations")
    transfer = observed["commission_transfer"]
    target, amounts = _transfer(transfer)
    vintages = _cancellations(observed["annual_accounts_cancellations"], target)
    for year, amount in amounts.items():
        n = int(year)
        vintages[n] = {
            **_year_view(n, target),
            "observed_commitment_status": "commission_mff_transfer_to_2026",
            "transfer_amount_eur_current_prices": amount,
            "ngeu_breakout_in_four_fund_transfer_table": None,
        }
    return {
        "schema": "eu-conditionality-commitment-vintages-benchmark-v1",
        "source_provenance": {
            "kind": "manual_structured_transcription",
            "all_raw_publisher_document_bytes_pinned": False,
            "official_mirror_pdf_pinned_for_mff_2026": True,
            "publications_office_pdf_byte_reference_for_accounts_2025": True,
            "sources": observations["sources"],
        },
        "council_lift_chronology": _chronology(observed["council_lift"], target),
        "commitment_vintages": [vintages[n] for n in sorted(vintages)],
        "commission_transfer_reconciliation": {
            "source": transfer["source"],
            "price_basis": transfer["price_basis"],
            "target_budget_year": target,
            "lines_as_transcribed": transfer["table_rows"],
            "published_and_recomputed_eur_by_original_commitment_year": amounts,
            "published_and_recomputed_eur_combined": sum(amounts.values()),
        },
        "fixed_transfer_ledger_timing_sensitivity": {
            "scope": "Same two-vintage transfer ledger, vary budget entry year only; no payment or causal forecast.",
            "rows": [
                {
                    "examined_budget_year": budget_year,
                    "eur_within_later_year_window": sum(
                        amount for n, amount in amounts.items()
                        if timing_screen(int(n), budget_year) == "within_later_year_window"
                    ),
                }
                for budget_year in (target, target + 1, target + 2)
            ],
        },
        "scope": [
            "The original suspended commitment year is not the accounts year, political decision date, "
            "budget re-entry year, payment date, or cash recipient.",
            "The timing screen checks candidate later budget years up to and including n+2. It assumes "
            "a post-lift inquiry, not legal eligibility, approval, entry, or payment.",
            "The cancellations retain the published EUR-million scale; the NGEU amount is an included "
            "subset, not an additional amount. The later transfer uses exact current-price euro integers "
            "across four specified fund lines, without a separately identified NGEU subtotal.",
            "Neither an exact cross-status total nor a share of the initial announced suspension is computed. "
            "The different series, units, and scopes do not supply a matched denominator.",
            "A commitment-appropriation transfer and ceiling adjustment are not a disbursement or evidence "
            "of receipts for Hungary, a program, a beneficiary, or an officeholder. No causal mechanism "
            "or ruler payoff is estimated.",
        ],
    }


def _verify_mirror(path, source, transfer):
    pin = source["official_mirror_pdf"]
    raw = path.read_bytes()
    if len(raw) != pin["bytes"] or sha256(raw).hexdigest() != pin["sha256"]:
        raise ValueError("COM(2026) 822 official mirror PDF byte pin mismatch")
    page = str(pin["four_fund_table_pdf_page"])
    text = subprocess.run(["pdftotext", "-f", page, "-l", page, "-layout", "-", "-"],
                          input=raw, check=True, capture_output=True).stdout.decode("utf-8")

    def check_row(label, amounts):
        money = r"([0-9]{1,3}(?: [0-9]{3})*)"
        matches = re.findall(rf"^[ \t]*{label}[ \t]{{2,}}{money}[ \t]{{2,}}{money}[ \t]*$",
                             text, flags=re.M)
        if len(matches) != 1 or [int(v.replace(" ", "")) for v in matches[0]] != [amounts["2024"], amounts["2025"]]:
            raise ValueError("raw mirror table differs from normalized transcription")

    for row in transfer["table_rows"]:
        code, fund = re.escape(row["budget_line"]), re.escape(row["fund"])
        check_row(rf"{code}[ \t]{{2,}}{fund}", row["eur_by_original_commitment_year"])
    check_row("Total", transfer["published_eur_totals_by_original_commitment_year"])
    totals = re.findall(r"amount to EUR\s+([0-9]{1,3}(?:\s+[0-9]{3})+)\s+in current prices", text)
    if len(totals) != 1 or int("".join(totals[0].split())) != transfer["published_eur_combined_transfer"]:
        raise ValueError("raw mirror current-price total differs from normalized transcription")


def build(verify_mff_pdf=None):
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("normalized transcription SHA256 mismatch")
    doc = json.loads(raw)
    result = evaluate(doc)
    if verify_mff_pdf is not None:
        _verify_mirror(verify_mff_pdf, doc["sources"]["mff_2026"], doc["observations"]["commission_transfer"])
    result["source_provenance"]["normalized_transcription"] = {
        "path": "empirical/eu_commitment_vintages/source_observations.json",
        "sha256": SOURCE_SHA256,
        "bytes": len(raw),
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify-mff-pdf", type=Path, help="optional exact Austrian Parliament copy")
    args = parser.parse_args()
    if args.output and any(args.output.resolve() == p.resolve() or
                           (args.output.exists() and p.exists() and args.output.samefile(p))
                           for p in (SOURCE, args.verify_mff_pdf) if p is not None):
        parser.error("output aliases pinned input")
    report = json.dumps(build(args.verify_mff_pdf), sort_keys=True, indent=2) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
