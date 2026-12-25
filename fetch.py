"""Reconstruct a normalized CSV from US Treasury XML. Never overwrite the snapshot."""
import argparse
import csv
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

FEED = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value=")
YEARS = (1, 2, 3, 5, 7, 10, 20, 30)


def extract(directory=None):
    for y in range(2022, 2026):
        if directory is None:
            with urlopen(FEED + str(y), timeout=40) as response:
                raw = response.read()
        else:
            raw = (directory / f"tsy{y}.xml").read_bytes()
        for entry in ET.fromstring(raw).findall("{*}entry"):
            stamp = entry.findtext(".//{*}NEW_DATE")[:10]
            fields = [entry.findtext(".//{*}BC_" + str(t) + "YEAR") for t in YEARS]
            if not stamp.startswith(str(y)) or not all(fields):
                raise ValueError("Unexpected year or missing rate")
            yield [stamp, *[f"{float(x):.2f}" for x in fields]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--directory", type=Path)
    args = parser.parse_args()
    rows = sorted(extract(args.directory))
    if len(rows) != 998 or len({row[0] for row in rows}) != len(rows):
        raise ValueError("Check the feed for revisions")
    with args.out.open("x", newline="", encoding="utf8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["date", *[str(t) + "y" for t in YEARS]])
        writer.writerows(rows)
