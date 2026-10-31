"""Optional upstream reproducibility check; no key, credentials or silent revision.

python empirical/v21/fetch_sources.py --check-upstream
python empirical/v21/fetch_sources.py --original-directory /path/to/downloads

Official full downloads are kept in memory, not added to the release. Each must
match its pinned original SHA256; re-extraction must match the retained bytes.
An upstream revision fails loudly and must be reviewed, not auto-accepted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TABLES = {"B01001", "B11001", "B11002", "B11016", "B26001", "B19001", "B19013", "B19083", "B23025"}


def retained_bytes(source: dict, full: bytes) -> bytes:
    retention = source["retention"]
    if retention == "complete official file":
        return full
    lines = full.splitlines(keepends=True)
    if retention == "exact header and national row excerpt":
        selected = [line for line in lines[1:] if line.split(b"|")[0] == b"0100000US"]
        if len(selected) != 1:
            raise ValueError("No unique ACS national row")
    elif retention == "exact header and rows for nine retained tables":
        selected = [line for line in lines[1:] if line.split(b"|")[0].decode() in TABLES]
    else:
        raise ValueError(f"Unknown retention contract: {retention}")
    return lines[0] + b"".join(selected)


def check_originals(original_directory: Path | None = None, root: Path = ROOT) -> int:
    manifest = json.loads((root / "manifest.json").read_text())
    for source in manifest["sources"]:
        if original_directory is None:
            with urllib.request.urlopen(source["url"], timeout=60) as response:
                content = response.read()
        else:
            content = (original_directory / source["id"]).read_bytes()
        if hashlib.sha256(content).hexdigest() != source["original_sha256"]:
            raise ValueError(f"Original checksum mismatch (revision or invalid response): {source['id']}")
        extracted = retained_bytes(source, content)
        if hashlib.sha256(extracted).hexdigest() != source["retained_sha256"]:
            raise ValueError(f"Re-extraction mismatch: {source['id']}")
        if extracted != (root / source["path"]).read_bytes():
            raise ValueError(f"Retained bytes differ: {source['path']}")
    return len(manifest["sources"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check-upstream", action="store_true")
    group.add_argument("--original-directory", type=Path)
    args = parser.parse_args()
    print(f"Verified original hashes and byte-exact re-extraction for {check_originals(args.original_directory)} sources.")
