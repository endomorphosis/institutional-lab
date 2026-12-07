"""Reconcile the fixed NHS transfer-choice assay with literal actions."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
from html.parser import HTMLParser
from itertools import product
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def check(ok):
    if not ok:
        raise ValueError("independent transfer-choice check failed")


class Visible(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def normalized(text):
    return " ".join(text.lower().split())


def source(directory):
    expected = {
        "nhs_esht_switch_2023.html": "1b547ae38b1b3e25f35c1ccc87d5748e29cbd27cfd3aeefe35291e977848f603",
        "nhs_hny_2024.pdf": "2b59960f9d5f039b109261b328892462e0de9108d056394ca6538c7449bc9c4b",
        "nhs_uhn_dec2023.pdf": "865234c678dda1db109db8a7c7b91a0bf6d89e2fa9e60fedcacd694d3a23bd43",
    }
    for name, digest in expected.items():
        check(sha256((directory / name).read_bytes()).hexdigest() == digest)
    html = Visible()
    html.feed((directory / "nhs_esht_switch_2023.html").read_text(encoding="utf-8"))
    sussex = normalized(" ".join(html.parts))
    check("found within eight weeks of starting the process" in sussex
          and "keep their position" in sussex and "opportunity to submit their details" in sussex)
    extract = subprocess.check_output(
        ["pdftotext", "-layout", "-f", "13", "-l", "13",
         str(directory / "nhs_hny_2024.pdf"), "-"], text=True
    )
    # Isolate the middle column: the third column has unrelated text.
    middle = normalized(" ".join(line[108:151] for line in extract.splitlines()))
    check("offers of mutual aid" in middle and "over 200 patients moved" in middle)
    with TemporaryDirectory() as work:
        image = str(Path(work) / "p")
        subprocess.run(["pdftoppm", "-f", "127", "-l", "127", "-r", "120",
                        "-singlefile", "-png", str(directory / "nhs_uhn_dec2023.pdf"), image],
                       check=True)
        ocr = subprocess.check_output(["tesseract", image + ".png", "stdout"],
                                      text=True, stderr=subprocess.DEVNULL,
                                      env={**os.environ, "OMP_THREAD_LIMIT": "1"})
    check("pidmas 200 patients opted for alternative provision" in normalized(ocr))


def patient(case, fallback):
    fast, burden, _, search_cost, gain, loss = case
    worlds = ((fast, gain), (burden, -loss), (4-fast-burden, None))
    ev = moves = beneficial = 0
    for frequency, alternative in worlds:
        # Keep fallback on ties; a no-offer branch permits no other action.
        use_offer = alternative is not None and alternative > fallback
        paid_change = alternative if use_offer else fallback
        ev += frequency * paid_change
        if use_offer:
            moves += frequency
            beneficial += frequency * (alternative > 0)
    ev = Q(ev, 4) - search_cost
    select = ev > 0
    return dict(potential_gain=str(ev), requests=select, realized_gain=str(ev if select else 0),
                moves=str(Q(moves, 4) if select else 0),
                improving_moves=str(Q(beneficial, 4) if select else 0))


def cases():
    probabilities = [(f, b) for f in range(5) for b in range(5) if f+b <= 4]
    for (f, b), l, c, g, d in product(probabilities, (0, 1, 3, 6), (0, Q(1, 2), 1, 2),
                                    (2, 4, 8), (0, 1, 3, 6)):
        yield f, b, l, c, g, d


def run(directory):
    source(directory)
    report = json.loads((HERE / "report.json").read_bytes())
    totals = dict.fromkeys((
        "both_request_released_more_moves", "move_ties", "protected_more_improving_moves",
        "protected_more_moves", "protected_more_requests", "protection_strict_gain",
        "release_strict_gain", "released_more_improving_moves", "released_more_moves",
        "released_more_requests",
    ), 0)
    count = 0
    for case in cases():
        count += 1
        p, r = patient(case, 0), patient(case, -case[2])
        for column, left, right in (
            ("moves", "protected_more_moves", "released_more_moves"),
            ("improving_moves", "protected_more_improving_moves", "released_more_improving_moves"),
            ("requests", "protected_more_requests", "released_more_requests"),
            ("realized_gain", "protection_strict_gain", "release_strict_gain"),
        ):
            delta = Q(p[column]) - Q(r[column])
            totals[left] += delta > 0
            totals[right] += delta < 0
            if column == "moves":
                totals["move_ties"] += delta == 0
                totals["both_request_released_more_moves"] += delta < 0 and p["requests"] and r["requests"]
        check(Q(p["potential_gain"]) >= Q(r["potential_gain"]))
    witnesses = {}
    for key, c in (("protected_more_moves", Q(1, 2)), ("released_more_moves", 0), ("tie_stays", 2)):
        case = (1, 1, 3, c, 8, 1)
        witnesses[key] = dict(case=[1, 1, 3, str(c), 8, 1],
                              protected=patient(case, 0), released=patient(case, -3))
    check(report == dict(grid_pairs=count, totals=totals, witnesses=witnesses,
                         observations=json.loads((HERE / "observations.json").read_bytes())))
    print("verified official historical sources; three stages/scopes not linked")
    print(f"independent action replay: {count} matched points, {2*count} arms, {len(witnesses)} worked pairs")
    print(json.dumps(totals, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source-dir", type=Path, required=True)
    run(cli.parse_args().source_dir)
