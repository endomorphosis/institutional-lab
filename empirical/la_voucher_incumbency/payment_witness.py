"""Construct synthetic linked panels with the LA snapshot counts and reported means."""
import argparse
import json
from pathlib import Path

from .audit import evaluate


def payment_panels(source_dir=None):
    observed = evaluate(source_dir)
    earlier, later = observed["observations"]
    counts_and_means = tuple((row["participants_receiving_assistance"], row["mean_hap_cents"])
                             for row in (earlier, later))
    if counts_and_means != ((20, 90720), (15, 89881)):
        raise ValueError("witness construction requires the two pinned counts and means")
    panels = []
    for falling in range(16):
        # All 15 later recipients are linked to earlier recipients. The five
        # earlier-only amounts clear the opening mean after setting the links.
        linked_before = [90000] * falling + [89000] * (15 - falling)
        panels.append(dict(
            number_declining=falling, number_increasing=15 - falling,
            linked_before_cents=linked_before,
            linked_after_cents=[89881] * 15,
            earlier_only_cents=[95880 - 200 * falling] * 5))
    return dict(
        schema="institutional-lab/la-voucher-payment-witness/v1",
        assumptions="All 15 later recipients are linked; positive integer cents; reported means treated "
                    "as exact for these witnesses; no additional person-level payment constraints.",
        scope="Manufactured compatible panels, not participant records, obligations, spells or cash flows.",
        reported_observations=observed["observations"],
        verified_raw_pdfs=observed.get("verified_raw_pdfs"),
        synthetic_payment_panels=panels)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(payment_panels(args.source_dir), indent=2, sort_keys=True))
