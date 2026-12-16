"""Compare platform-neutral layout fields from packaged UI checks."""
import json
import sys
from pathlib import Path


def load(folder):
    data = json.loads((Path(folder) / "layout.json").read_text(encoding="utf-8"))
    if len(data) != 18:
        raise ValueError(f"Incomplete UI report in {folder}")
    return data


def compare(reference, folder):
    other = load(folder)
    for page, original in reference.items():
        current = other[page]
        for field in ("page", "night", "title", "nav", "rail", "metrics", "chart", "table"):
            if original.get(field) != current.get(field):
                raise ValueError(f"{folder}/{page}: mismatch in {field}")
        for field in ("width", "ticket"):
            if abs(original.get(field, 0) - current.get(field, 0)) > 10:
                raise ValueError(f"{folder}/{page}: mismatch in {field}")
    print(f"{folder}: all {len(other)} screen layouts match")


if __name__ == "__main__":
    baseline = load(sys.argv[1])
    for candidate in sys.argv[2:]:
        compare(baseline, candidate)
