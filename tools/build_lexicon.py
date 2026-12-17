"""Check a curated lexicon against a source_id,excerpt CSV and show usage."""
import argparse
import csv
import json
from pathlib import Path
import re


def read_text(path):
    return Path(path).read_text(encoding="utf-8")


def load(path):
    return json.loads(read_text(path))


def concordance(book, passages):
    rows = {}
    with Path(passages).open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key, excerpt = row["source_id"].strip(), row["excerpt"].strip()
            if not key or key in rows or not excerpt:
                raise ValueError(f"Missing or duplicate evidence at {key!r}")
            rows[key] = excerpt
    counts = {}
    if not book["terms"] or not book["languages"]:
        raise ValueError("Specify terms and languages")
    for term, entry in book["terms"].items():
        if not entry["evidence"] or not entry["forms"]:
            raise ValueError(f"{term} needs dated or identifiable evidence and search forms")
        for lang in book["languages"]:
            for field in ("meaning", "example"):
                if not entry[lang][field].strip():
                    raise ValueError(f"{term} needs {field} in {lang}")
        for key, quote in entry["evidence"].items():
            if not quote.strip() or quote not in rows.get(key, ""):
                raise ValueError(f"{term} | {key} | check the exact passage")
        counts[term] = {}
        for form in entry["forms"]:
            pattern = re.compile(r"(?<!\w)" + re.escape(form) + r"(?!\w)", re.I)
            counts[term][form] = sum(bool(pattern.search(row)) for row in rows.values())
    return {"passages": len(rows), "distinct_texts": len(set(rows.values())),
            "matching_rows": counts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lexicon")
    parser.add_argument("passages")
    args = parser.parse_args()
    print(json.dumps(concordance(load(args.lexicon), args.passages), ensure_ascii=False, indent=2))
