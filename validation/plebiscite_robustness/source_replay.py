"""Read Table 9 directly from the pinned Olken plebiscite PDF."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


SOURCE_SHA256 = "f164a7432c949e6558975c8b3744394009558b31ad1edb50f07439db6d3c19b9"
ROW_STARTS = {
    "wishes": "Was the project chosen in accordance with",
    "benefit": "Will the proposal benefit you personally?",
    "use": "Will you use the project?",
    "fair": "Was the chosen proposal fair?",
    "aspirations": "Is the chosen proposal in accordance",
    "satisfaction": "Are you satisfied with KDP?",
    "labor": "Labor",
    "money": "Money",
    "anything": "Anything",
}
COEFFICIENT = re.compile(r"([−-]?)0\.([0-9]{3})[∗*]{0,3}")
STD_ERROR = re.compile(r"\(0\.([0-9]{3})\)")


def extract(path: Path) -> dict[str, tuple[tuple[int, int], ...]]:
    if sha256(path.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Wrong pinned Olken PDF SHA-256")
    page = subprocess.run(
        ["pdftotext", "-layout", "-enc", "UTF-8", "-f", "19", "-l", "19",
         str(path.resolve()), "-"],
        check=True, capture_output=True, encoding="utf-8",
    ).stdout
    table = re.findall(
        r"^\s*TABLE 9\.\s+Controlling for Project Selected$([\s\S]+?)^\s*Notes:",
        page, re.MULTILINE,
    )
    if len(table) != 1 or not re.search(r"^261\s*$", page, re.MULTILINE):
        raise ValueError("Table 9/page 261 not uniquely located")
    body = table[0].splitlines()
    result = {}
    for key, label in ROW_STARTS.items():
        labels = [i for i, line in enumerate(body)
                  if re.match(rf"^\s*{re.escape(label)}\s{{2,}}", line)]
        if len(labels) != 1:
            raise ValueError(f"{key}: expected one coefficient row")
        i = labels[0]
        coefficient_fields = body[i].strip()[len(label):].split()
        # Fits the split-layout rows whose label continues on the SE line.
        se_fields = [token for token in body[i + 1].split() if token.startswith("(0.")]
        coefficients = [COEFFICIENT.fullmatch(token) for token in coefficient_fields]
        standard_errors = [STD_ERROR.fullmatch(token) for token in se_fields]
        if (len(coefficients) != 7 or len(standard_errors) != 7 or
                None in coefficients or None in standard_errors):
            raise ValueError(f"{key}: expected seven coefficients and seven standard errors")
        result[key] = tuple(
            ((-1 if beta[1] else 1) * int(beta[2]), int(se[1]))
            for beta, se in zip(coefficients, standard_errors)
        )
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pdf", type=Path)
    print(json.dumps(extract(cli.parse_args().pdf), sort_keys=True))
