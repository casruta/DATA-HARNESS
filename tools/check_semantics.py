"""Check paragraph patterns and verify independent reviews against the current inputs."""
from hashlib import sha256
import json

from build_lexicon import concordance, load, read_text
from check_terminology import questions, run


def scan(text, lang, book):
    """Check word choice and paragraph logic. Exit 1 for open questions."""
    yield from questions(text, lang, book)
    yield from questions(text, lang, book, "reasoning")


def fingerprints(drafts, lexicon, passages):
    inputs = dict(drafts, lexicon=read_text(lexicon), passages=read_text(passages))
    return {key: sha256(value.encode()).hexdigest() for key, value in inputs.items()}


def verify(drafts, lexicon, passages, review):
    book = load(lexicon)
    if set(drafts) != set(book["languages"]) or not all(s.strip() for s in drafts.values()):
        raise ValueError("Review every edition")
    concordance(book, passages)
    flags = [item for lang, text in drafts.items() for item in scan(text, lang, book)]
    if flags:
        raise ValueError(json.dumps(flags, ensure_ascii=False, indent=2))
    record = load(review)
    if fingerprints(drafts, lexicon, passages) != record["sha256"]:
        raise ValueError("Draft or evidence changed. Repeat the reading and verification.")
    identities = set()
    for role in ("reader", "verifier"):
        decision = record[role]
        name = decision["name"].strip().casefold()
        if not name or name in identities or decision["decision"] != "pass" or not decision["notes"].strip():
            raise ValueError(f"Need a separate completed review by the {role}")
        identities.add(name)


if __name__ == "__main__":
    run(scan)
