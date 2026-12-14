"""Validate a public-record register and verify its local snapshots offline."""

import csv
import hashlib
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

FIELDS = "id jurisdiction publisher url release retrieved period geography measure unit scale status locator snapshot sha256".split()


def check(register):
    errors = []
    seen = set()
    with register.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        headers = rows.fieldnames or []
        if len(headers) != len(set(headers)) or not set(FIELDS).issubset(headers):
            return ["Expected unique headers including " + ", ".join(FIELDS)]
        for row in rows:
            prefix = f"{register}:{rows.line_num}"
            missing = [key for key in FIELDS if not (row[key] or "").strip()]
            if missing or None in row:
                errors.append(f"{prefix}: missing {missing} or extra cells")
                continue
            item = {key: row[key].strip() for key in FIELDS}
            if item["id"] in seen:
                errors.append(f"{prefix}: duplicate id {item['id']}")
            seen.add(item["id"])
            if item["jurisdiction"] not in {"AB", "CA"}:
                errors.append(f"{prefix}: expected AB or CA publisher jurisdiction")
            try:
                url = urlsplit(item["url"])
                if url.scheme != "https" or not url.hostname or url.username is not None:
                    raise ValueError
            except ValueError:
                errors.append(f"{prefix}: expected HTTPS source URL")
            try:
                if date.fromisoformat(item["retrieved"]).isoformat() != item["retrieved"]:
                    raise ValueError
            except ValueError:
                errors.append(f"{prefix}: expected YYYY-MM-DD retrieval date")
            if not re.fullmatch(r"[0-9a-fA-F]{64}", item["sha256"]):
                errors.append(f"{prefix}: invalid SHA-256")
                continue
            try:
                path = (register.parent / item["snapshot"]).resolve()
                if not path.is_relative_to(register.parent.resolve()) or not path.is_file():
                    raise ValueError("expected a file inside the register directory")
                with path.open("rb") as source:
                    digest = hashlib.file_digest(source, "sha256").hexdigest()
                if digest != item["sha256"].lower():
                    errors.append(f"{prefix}: snapshot hash mismatch")
            except (OSError, ValueError, RuntimeError) as error:
                errors.append(f"{prefix}: {error}")
    if not seen:
        errors.append("No complete source rows")
    return errors


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python tools/check_sources.py path/to/sources.csv")
    try:
        failures = check(Path(sys.argv[1]))
    except (OSError, UnicodeError, csv.Error) as error:
        sys.exit(str(error))
    if failures:
        sys.exit("\n".join(failures))
    print("Required metadata present and local snapshot hashes match.")
