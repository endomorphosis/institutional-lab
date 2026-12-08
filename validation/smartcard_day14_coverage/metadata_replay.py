"""Check the pinned author PDF and four public DDI metadata responses.

Uses no participant files, DDI values/frequencies, download, or external
dependency. The input directory is local, outside the tracked repository.
"""
import argparse
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET


PAPER_SHA = "02a331c0c9e5556b09d081a2d17b36e4a0bb22e42f8620206c65596147992d38"
WEEKS = range(2, 9)
DICTIONARIES = {
    # local designator: (Dataverse ID, file name, SHA-256, variable count)
    "c1": (3454626, "nregs survey section c1.tab",
           "161e402ed0a4e6fb949b83388352ec92fec7177e3da392996758cd7a8934e429", 192),
    "c2": (3454540, "nregs survey section c2.tab",
           "63189232eed64907c887b98ea5c7d0a5581a34813dc30ddfc3975e8629674dbb", 70),
    "general": (3454531, "nregs survey general section.tab",
                "8cc7f817f430dace28022df62cc8ff43623a61fa36305d116fa96fdd9d31b190", 480),
    "muster": (3454635, "jcard muster data complete.tab",
               "c5278539ff648574e4d10ec7e76be58d23ffe27a4c75edbcddbaaea00d932701", 14),
}


def checked_bytes(path: Path, sha: str) -> bytes:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"{path.name}: source digest changed")
    return data


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def inspect_metadata(directory: Path) -> None:
    checked_bytes(directory / "smartcards.pdf", PAPER_SHA)
    tables = {}
    for key, (_, filename, sha, n) in DICTIONARIES.items():
        root = ET.fromstring(checked_bytes(directory / f"atanda-{key}-ddi.xml", sha))
        # Harvard DDI is namespaced. Ignore namespaces without relying on prefix names.
        for node in root.iter():
            node.tag = node.tag.rsplit("}", 1)[-1]
        require(root.findtext("./fileDscr/fileTxt/fileName") == filename, f"{key}: file name")
        variables = root.findall("./dataDscr/var")
        table = {v.attrib["name"]: v for v in variables}
        require(len(table) == len(variables) == n, f"{key}: unique variable count")
        tables[key] = table
    for week in WEEKS:
        for stem, label, dtype in (
            ("c6", f"C6_W{week} - How many days did you work", "numeric"),
            ("c10", f"C10_W{week} - Have you been paid yet", "numeric"),
            ("c12", f"C12_W{week} - On what date were you paid", "character"),
            ("c13", f"C13_W{week} - How much were you paid", "numeric"),
        ):
            name = f"{stem}_w{week}"
            variable = tables["c1"][name]
            require((variable.findtext("labl") or "").startswith(label), f"{name}: label")
            require(variable.find("varFormat").get("type") == dtype, f"{name}: type")
        require(f"c12_paymentDelay_w{week}" in tables["c1"], "missing derived delay")
    require("c10_w1" not in tables["c1"] and "c12_w1" in tables["c1"],
            "week 1 cannot use the same paid-status crosswalk")
    require({"c4_w1", "c5_w1", "c6_w1"} <= tables["c1"].keys(), "week 1 clock/work fields")
    require("most recent payment" in (tables["c2"]["c35_1"].findtext("labl") or ""),
            "C2 recent receipt is a different endpoint")
    for number, name in ((1, "First Visit"), (2, "Last Visit")):
        for unit in ("dd", "mm", "yy"):
            field = f"v{number}_{unit}"
            require(name in (tables["general"][field].findtext("labl") or ""), f"{field}: label")
    require({"id_copy", "jcard_numberSpells", "jcard_atLeast1Spell"} <= tables["muster"].keys(),
            "muster jobcard scope")
    require(not any(any(marker in key.lower() for marker in ("week", "date")) for key in tables["muster"]),
            "muster candidate unexpectedly has a week/date field")
    print("Pinned metadata verified: 4 dictionaries; no participant records or rates.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_directory", type=Path)
    inspect_metadata(parser.parse_args().source_directory)
