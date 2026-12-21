"""Check paragraph patterns and verify independent reviews against the current inputs."""
import csv
from io import StringIO
from hashlib import sha256
import json

from build_lexicon import concordance, load, read_text
from check_coherence import narrative
from check_terminology import questions, run


def scan(text, lang, book):
    """Check word choice and paragraph logic. Exit 1 for open questions."""
    yield from questions(text, lang, book)
    yield from questions(text, lang, book, "reasoning")



# Standard navigation and summary headings are not independent evidence sections.
SUMMARY_HEADINGS = {
    "introduction", "key findings", "conclusion", "data", "sources", "read next",
    "principaux constats", "principaux résultats", "constats clés",
    "résultats clés", "faits saillants", "données", "sources et méthodes", "à lire ensuite",
}


def _evidence_sections(draft):
    headings, paragraphs = narrative(draft)
    sections = [(line, level, title) for line, level, title in headings if level in (2, 3)]
    for index, (line, level, title) in enumerate(sections):
        # When Results contains named cases, review those cases, not the container.
        if level == 2 and title.casefold().strip() in {"results", "résultats"}:
            if index + 1 < len(sections) and sections[index + 1][1] == 3:
                continue
        if level == 2 and title.casefold().strip() in SUMMARY_HEADINGS:
            continue
        end = sections[index + 1][0] if index + 1 < len(sections) else float("inf")
        if any(line < n < end for n, _ in paragraphs):
            yield line


def verify_argument(drafts, passages, argument):
    """Check map coverage and valid evidence IDs, not the truth of the argument."""
    if not isinstance(argument, dict) or set(argument) != set(drafts):
        raise ValueError("Argument review must cover every edition")
    rows = csv.DictReader(StringIO(read_text(passages).lstrip("\ufeff")))
    if not {"source_id", "excerpt"} <= set(rows.fieldnames or []):
        raise ValueError("Argument evidence CSV needs source_id and excerpt columns")
    evidence = set()
    for row in rows:
        key, excerpt = ((row.get(field) or "").strip() for field in ("source_id", "excerpt"))
        if not key or not excerpt:
            raise ValueError("Argument evidence needs a nonempty source_id and excerpt")
        evidence.add(key)
    editorial_roles = {"supports", "qualifies", "challenges"}
    shape = None
    for lang, draft in drafts.items():
        entry = argument[lang]
        if not isinstance(entry, dict) or not all(
            isinstance(entry.get(f), str) and entry[f].strip()
            for f in ("conclusion", "headline_limit")
        ):
            raise ValueError(f"{lang} needs a reviewed conclusion and headline limit")
        sections = entry.get("sections")
        if not isinstance(sections, list):
            raise ValueError(f"{lang} needs argument section records")
        expected = set(_evidence_sections(draft))
        if not expected:
            raise ValueError(f"{lang} needs at least one evidence section")
        covered, roles = set(), {}
        for section in sections:
            if not isinstance(section, dict):
                raise ValueError(f"{lang} has an invalid argument section")
            line = section.get("line")
            if type(line) is not int or line not in expected or line in covered:
                raise ValueError(f"{lang} invalid or duplicate argument section line: {line}")
            covered.add(line)
            key = section.get("id")
            role = section.get("relationship")
            if (not isinstance(key, str) or not key.strip() or key in roles
                    or not isinstance(role, str) or role not in editorial_roles):
                raise ValueError(f"{lang} line {line} needs a unique ID and valid relationship")
            roles[key] = role
            links = section.get("evidence_ids")
            if (not isinstance(links, list) or not links
                    or not all(isinstance(link, str) and link in evidence for link in links)
                    or len(set(links)) != len(links)):
                raise ValueError(f"{lang} line {line} needs distinct known evidence IDs")
            for field in ("reason", "limit"):
                if not isinstance(section.get(field), str) or not section[field].strip():
                    raise ValueError(f"{lang} line {line} needs an argument {field}")
        if covered != expected:
            raise ValueError(f"{lang} missing argument sections at lines {sorted(expected - covered)}")
        if shape is not None and shape != roles:
            raise ValueError("Editions must agree on section IDs and argument relationships")
        shape = roles


def fingerprints(drafts, lexicon, passages, *, argument=None):
    inputs = dict(drafts, lexicon=read_text(lexicon), passages=read_text(passages))
    if argument is not None:
        inputs["argument"] = json.dumps(argument, sort_keys=True, ensure_ascii=False)
    return {key: sha256(value.encode()).hexdigest() for key, value in inputs.items()}


def verify(drafts, lexicon, passages, review, *, require_argument=False):
    book = load(lexicon)
    if set(drafts) != set(book["languages"]) or not all(s.strip() for s in drafts.values()):
        raise ValueError("Review every edition")
    record = load(review)
    argument = record.get("argument")
    if require_argument or "argument" in record:
        verify_argument(drafts, passages, argument)
    concordance(book, passages)
    flags = [item for lang, text in drafts.items() for item in scan(text, lang, book)]
    if flags:
        raise ValueError(json.dumps(flags, ensure_ascii=False, indent=2))
    if fingerprints(drafts, lexicon, passages, argument=argument) != record["sha256"]:
        raise ValueError("Draft, evidence or argument review changed. Repeat the reading and verification.")
    identities = set()
    for role in ("reader", "verifier"):
        decision = record[role]
        name = decision["name"].strip().casefold()
        if not name or name in identities or decision["decision"] != "pass" or not decision["notes"].strip():
            raise ValueError(f"Need a separate completed review by the {role}")
        identities.add(name)


if __name__ == "__main__":
    run(scan)
