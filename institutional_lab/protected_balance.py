"""Date-only replay of the 2025 CFR Part 212 Appendix C examples, not operational advice."""

import argparse
from calendar import monthrange
from dataclasses import dataclass
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path


SOURCE_URL = "https://www.govinfo.gov/content/pkg/CFR-2025-title31-vol2/xhtml/CFR-2025-title31-vol2-part212.html"
SOURCE_SHA256 = "795aa4d07b8e4d5c7c7424479bb14d9783386de8cd289add44d6398eaae87e93"
NORMALIZATION_YEAR = 2025


def _date(value):
    if type(value) is not date:
        raise ValueError("expected date-only book or review date")
    return value


def _cents(value):
    if type(value) is not int or value < 0:
        raise ValueError("expected nonnegative integer cents")
    return value


def lookback(review_date):
    """Return (earliest, latest) inclusive book dates, not intraday timestamps."""
    try:
        latest = _date(review_date) - timedelta(days=1)
        shifted = latest.year*12 + latest.month-1-2
        year, month0 = divmod(shifted, 12)
        month = month0 + 1
        earliest = date(year, month, min(latest.day, monthrange(year, month)[1]))
    except OverflowError as exc:
        raise ValueError("review date outside supported calendar") from exc
    return earliest, latest


@dataclass(frozen=True)
class Deposit:
    book_date: date
    cents: int
    qualifying: bool = True
    beneficiary: str | None = None  # descriptive only; never used to filter the account

    def __post_init__(self):
        _date(self.book_date)
        _cents(self.cents)
        if self.cents == 0 or type(self.qualifying) is not bool:
            raise ValueError("expected positive deposit and an explicit Boolean qualification")
        if self.beneficiary is not None and (type(self.beneficiary) is not str or not self.beneficiary):
            raise ValueError("invalid beneficiary label")


def amounts(balance_cents, in_window_benefit_cents):
    """Compute the protected path from an already known qualifying in-window sum."""
    balance, total = _cents(balance_cents), _cents(in_window_benefit_cents)
    if total == 0:
        raise ValueError("protected path requires a qualifying benefit deposit")
    protected = min(balance, total)
    excess = balance-protected
    return {
        "balance_at_review_cents": balance, "qualifying_in_window_cents": total,
        "protected_cents": protected, "arithmetic_excess_cents": excess,
        "appendix_a_account_holder_notice_required": balance > 0 and excess > 0,
    }


def _routes(route, *, review, notice=None, window=None, in_window=None, balance=None):
    lo, hi = (d.isoformat() for d in window) if window is not None else (None, None)
    return {
        "route": route, "part_212_account_review_performed": review,
        "lookback_earliest_inclusive": lo, "lookback_latest_inclusive": hi,
        "balance_at_review_cents": balance, "qualifying_in_window_cents": in_window,
        "protected_cents": None, "arithmetic_excess_cents": None,
        "appendix_a_account_holder_notice_required": notice,
    }


def review_account(*, order_id, reviewed_order_ids=(), qualified_attached_appendix_b=False,
                   review_date=None, balance_cents=None, deposits=()):
    """Replay one account using upstream-validated identity and deposit facts.

    reviewed_order_ids names completed qualifying reviews on the §212.6 path
    for this account, not customary handling. Book dates and the review-time
    balance are assumed already resolved; no intraday ordering is inferred.
    """
    if type(order_id) is not str or not order_id or type(qualified_attached_appendix_b) is not bool:
        raise ValueError("invalid upstream order facts")
    if type(reviewed_order_ids) not in (set, frozenset, tuple, list) or any(
        type(value) is not str or not value for value in reviewed_order_ids
    ):
        raise ValueError("invalid previously reviewed order IDs")
    if order_id in reviewed_order_ids:
        return _routes("no_new_review_or_action_same_order", review=False, notice=False)
    if qualified_attached_appendix_b:
        return _routes("customary_qualified_attached_appendix_b", review=False)
    window = lookback(review_date)
    balance = _cents(balance_cents)
    total = 0
    for deposit in deposits:
        if type(deposit) is not Deposit:
            raise ValueError("expected typed Deposit records")
        if deposit.qualifying and window[0] <= deposit.book_date <= window[1]:
            total += deposit.cents
    if not total:
        return _routes("customary_no_qualifying_in_window_deposit", review=True,
                       notice=False, window=window, in_window=0, balance=balance)
    return {
        **_routes("part_212_protected_amount", review=True, window=window),
        **amounts(balance, total),
    }


def _day(month, day):
    return date(NORMALIZATION_YEAR, month, day)


def _usd(dollars):
    return dollars * 100


def _post(month, day, dollars):
    return Deposit(_day(month, day), _usd(dollars))


def _date_examples():
    # (received, reviewed, expected earliest, expected latest): month-day only at source.
    cases = (
        ((3, 17), (3, 17), (1, 16), (3, 16)),
        ((11, 17), (11, 18), (9, 17), (11, 17)),
        ((8, 30), (9, 1), (6, 30), (8, 31)),
        ((12, 10), (12, 14), (10, 13), (12, 13)),
    )
    out = []
    for i, (received, reviewed, earliest, latest) in enumerate(cases, 1):
        lower, upper = lookback(_day(*reviewed))
        if (lower, upper) != (_day(*earliest), _day(*latest)):
            raise ValueError("Appendix C date example does not replay")
        out.append({
            "appendix_c_lookback_example": i,
            "received": _day(*received).isoformat(), "reviewed": _day(*reviewed).isoformat(),
            "lookback_earliest_inclusive": lower.isoformat(), "lookback_latest_inclusive": upper.isoformat(),
        })
    return out


def _amount_examples():
    all_cases = (
        ((5, 20), (5, 20), 2000, 1000, [_post(4, 30, 1250), _post(4, 1, 1250)], (2500, 1000, 0, False)),
        ((12, 2), (12, 2), 8000, 5000, [_post(12, 1, 1500), _post(11, 1, 1500), _post(10, 1, 1500)], (4500, 4500, 500, True)),
        ((9, 10), (9, 13), 4000, 5000, [_post(7, 21, 1500), _post(8, 18, 1500)], (3000, 3000, 2000, True)),
        ((7, 1), (7, 1), 5000, 3000, [_post(4, 30, 1000), _post(6, 1, 1000), _post(7, 1, 1000)], (2000, 2000, 1000, True)),
    )
    replay = []
    for i, (received, reviewed, order_usd, balance, deposits, expected) in enumerate(all_cases, 1):
        answer = review_account(order_id=f"appendix-c-{i}", review_date=_day(*reviewed),
                                balance_cents=_usd(balance), deposits=deposits)
        got = tuple(answer[k] for k in ("qualifying_in_window_cents", "protected_cents", "arithmetic_excess_cents",
                                         "appendix_a_account_holder_notice_required"))
        if got != (*map(_usd, expected[:3]), expected[3]):
            raise ValueError("Appendix C monetary example does not replay")
        row = {
            "appendix_c_protected_amount_example": i,
            "order_face_amount_context_only_cents": _usd(order_usd),
            "received": _day(*received).isoformat(), "reviewed": _day(*reviewed).isoformat(),
            "reported_deposits": [{"book_date": d.book_date.isoformat(), "cents": d.cents} for d in deposits],
            "result": answer,
        }
        if i == 3:
            row["opening_balance_cents"] = _usd(6000)
            row["withdrawal_before_review_cents"] = _usd(1000)
        if i == 4:
            row["review_day_deposit_included_in_review_balance_cents"] = _usd(1000)
        replay.append(row)

    # Appendix C's last example prints two holder totals, not four amounts/dates.
    joint_received = _day(3, 22)
    joint_groups = [
        {"qualifying_beneficiary": "order_target", "reported_in_window_deposit_count": 2,
         "reported_in_window_subtotal_cents": _usd(3000)},
        {"qualifying_beneficiary": "account_co_owner", "reported_in_window_deposit_count": 2,
         "reported_in_window_subtotal_cents": _usd(4000)},
    ]
    joint = amounts(_usd(7000), sum(x["reported_in_window_subtotal_cents"] for x in joint_groups))
    replay.append({
        "appendix_c_protected_amount_example": 5,
        "order_face_amount_context_only_cents": _usd(3800),
        "received": joint_received.isoformat(), "reviewed": joint_received.isoformat(),
        "reported_in_window_beneficiary_groups": joint_groups,
        "source_resolution": "Four dates and individual amounts not supplied; only two in-window subtotals.",
        "result": {
            **_routes("part_212_protected_amount", review=True, window=lookback(joint_received)),
            **joint,
        },
    })
    return replay


def _controls():
    first_d = _day(12, 2)
    new_d = _day(12, 3)
    deposits = (_post(10, 1, 3), _post(12, 1, 5), _post(12, 2, 7),
                _post(9, 30, 11), Deposit(_day(11, 15), _usd(13), qualifying=False))
    return {
        "qualified_attached_appendix_b": review_account(order_id="notice", qualified_attached_appendix_b=True),
        "no_qualifying_in_window_deposit": review_account(
            order_id="outside", review_date=first_d, balance_cents=_usd(20),
            deposits=(_post(9, 30, 11), Deposit(_day(11, 15), _usd(13), qualifying=False)),
        ),
        "inclusive_book_endpoints_and_review_day_excluded": review_account(
            order_id="first", review_date=first_d, balance_cents=_usd(20), deposits=deposits,
        ),
        "covered_but_zero_review_balance": review_account(
            order_id="zero", review_date=first_d, balance_cents=0, deposits=deposits,
        ),
        "same_order_served_again_after_review": review_account(order_id="first", reviewed_order_ids=("first",)),
        "new_order_fresh_review_of_same_account": review_account(
            order_id="new", reviewed_order_ids=("first",), review_date=new_d, balance_cents=_usd(30), deposits=deposits,
        ),
    }


def report():
    return {
        "schema": "cfr-part-212-appendix-c-replay/v1",
        "source": {"url": SOURCE_URL, "sha256": SOURCE_SHA256, "edition_as_of": "2025-07-01",
                   "appendix": "C", "printed_pages": [66, 67],
                   "transcription": "Manually normalized short fixture data; not live parsing."},
        "scope": [
            "Historical date-only computation fixture, not a banking calendar, an authentication routine, "
            "or a determination about any actual account or order.",
            "Appendix C examples give no years. Use 2025 purely to serialize month-day dates; ignore printed "
            "weekdays (the first monetary example's April 1 and April 30 weekday labels cannot coexist). "
            "Lookback includes both book-date endpoints and excludes review date, even if a same-day credit "
            "is included in the supplied balance snapshot. This is a book-date abstraction with no intraday "
            "posting records, not a decision about actual open or close times.",
            "Appendix B is a prequalified attached Notice of Right to Garnish Federal Benefits; Appendix A "
            "is the different account-holder notice model. A customary route does not compute a protected "
            "amount or excess here, and is not a legal conclusion about garnishment or ordinary notices.",
            "Arithmetic excess is not an authorized hold or seizure; additional exemptions and "
            "state-law handling, exact intraday posting, fees, timing compliance and overdrafts are outside scope.",
            "Order identity, qualifying deposits and verified review-time balance are inputs. Prior reviewed "
            "IDs refer only to completed qualifying §212.6 reviews for this account. Account scope "
            "is held fixed; no continuing garnishment of later credits is modeled.",
        ],
        "appendix_c_lookback_examples": _date_examples(),
        "appendix_c_protected_amount_examples": _amount_examples(),
        "section_path_and_boundary_controls": _controls(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-source", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.verify_source is not None:
        if sha256(args.verify_source.read_bytes()).hexdigest() != SOURCE_SHA256:
            raise ValueError("pinned GovInfo source SHA256 mismatch")
        if args.output is not None and (
            args.output.resolve() == args.verify_source.resolve()
            or (args.output.exists() and args.output.samefile(args.verify_source))
        ):
            raise ValueError("output must not overwrite source")
    data = json.dumps(report(), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(data, end="")
    else:
        args.output.write_text(data, encoding="utf-8")


if __name__ == "__main__":
    main()
