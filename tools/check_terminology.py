"""Raise context questions in the author's prose, preserving Markdown line numbers."""
import argparse
import json
import re

from build_lexicon import load, read_text
from check_readability import prose


def paragraphs(text):
    if text.startswith("---\n"):
        end = re.search(r"^---[ \t]*$", text[4:], re.M)
        if end:
            stop = 4 + end.end()
            text = "\n" * text[:stop].count("\n") + text[stop:]
    for line, paragraph in prose(text, include_labels=True):
        yield line, re.sub(r'“[^”]*”|«[^»]*»|"[^"]*"', ' … ', paragraph)


def questions(text, lang, book, section="terminology"):
    """Check the project vocabulary in context. Exit 1 for open questions."""
    if lang not in book["languages"] or not book[section]:
        raise ValueError(f"Missing {section} for {lang}")
    blocks = list(paragraphs(text))
    for name, rule in book[section].items():
        term = book["terms"][rule["term"]]
        pattern, prompt = rule[lang]
        if not pattern.strip() or not prompt.strip():
            raise ValueError(f"Incomplete rule {name} in {lang}")
        regex = re.compile(pattern, re.I)
        for line, paragraph in blocks:
            match = regex.search(paragraph)
            if match:
                yield dict(language=lang, line=line, rule=name, phrase=match.group(),
                           paragraph=paragraph, question=prompt, sources=list(term["evidence"]),
                           meaning=term[lang]["meaning"], example=term[lang]["example"])


def run(scan):
    parser = argparse.ArgumentParser(description=scan.__doc__)
    parser.add_argument("lexicon")
    parser.add_argument("language")
    parser.add_argument("draft")
    args = parser.parse_args()
    flags = list(scan(read_text(args.draft), args.language, load(args.lexicon)))
    print(json.dumps(flags, indent=2, ensure_ascii=False))
    raise SystemExit(int(bool(flags)))


if __name__ == "__main__":
    run(questions)
