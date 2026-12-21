"""Compare author-marked Markdown against an original; never change the source."""
import re

OPEN = {"<!-- my-words -->": "comment", "#!#": "short"}
CLOSE = {"<!-- /my-words -->": "comment", r"\#!#": "short"}
WHOLE = "<!-- my-words-file -->"
MARKER = re.compile(r"\\?#!#|<!--\s*/?my-words\b")
ATX = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)\s*$")
FENCE = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")


def inspect(text):
    """Return prose with protected content masked and position-aware snapshots."""
    lines = text.splitlines(keepends=True)
    start = 0
    whole = False
    if lines and lines[0].strip().lstrip("\ufeff") == "---":
        end = next((i for i, row in enumerate(lines[1:], 1)
                    if row.strip() in ("---", "...")), None)
        items = lines[1:end]
        whole = any(re.fullmatch(r"""authorship\s*:\s*(['"]?)human-written\1\s*(?:#.*)?""",
                                 row.rstrip()) for row in items)
        if whole and end is None:
            raise ValueError("Unclosed author-marked front matter")
        if end is not None:
            start = end + 1
    first = next((i for i in range(start, len(lines)) if lines[i].strip()), None)
    if whole or (first is not None and lines[first].strip() == WHOLE):
        return "\n" * len(lines), [((), text)]

    # Remove code examples from marker/heading recognition, not from snapshots.
    masked = list(lines)
    fence = None
    for i in range(start, len(lines)):
        row = lines[i].rstrip("\r\n")
        # Recognize fenced examples in ordinary Markdown and blockquotes.
        stripped = re.sub(r"^(?: {0,3}> ?)+", "", row)
        tok = FENCE.fullmatch(stripped)
        if fence:
            masked[i] = "\n"
            if re.fullmatch(r" {0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}[ \t]*", stripped):
                fence = None
        elif tok and not (tok[2][0] == "`" and "`" in tok[3]):
            fence = tok[2]
            masked[i] = "\n"
        elif row.startswith(("    ", "\t")):
            masked[i] = "\n"
    code = re.compile(r"(?<!`)(`+)(?!`)(?:(?!\n[ \t]*\n).)*?(?<!`)\1(?!`)", re.S)
    def blank_code(match):
        return "".join("\n" if char == "\n" else " " for char in match[0])
    visible_tags = code.sub(blank_code, "".join(masked[start:])).splitlines()
    output = list(lines)
    sections, seen, snapshots = [], {}, []
    opened = None
    for i, row in enumerate(visible_tags, start):
        token = row.strip()
        if token in OPEN:
            if opened:
                raise ValueError(f"Nested authorship marker on line {i + 1}")
            if i > start and lines[i - 1].strip() and not ATX.match(lines[i - 1]):
                raise ValueError(f"Start author protection at a paragraph boundary on line {i + 1}")
            opened = (i, tuple(sections), OPEN[token])
        elif token in CLOSE:
            if not opened or opened[2] != CLOSE[token]:
                raise ValueError(f"Unexpected authorship closer on line {i + 1}")
            if i + 1 < len(lines) and lines[i + 1].strip() and not ATX.match(lines[i + 1]):
                raise ValueError(f"End author protection at a paragraph boundary on line {i + 1}")
            begin, anchor, _ = opened
            snapshots.append((anchor, "".join(lines[begin:i + 1])))
            output[begin:i + 1] = ["\n"] * (i + 1 - begin)
            opened = None
        elif MARKER.search(row):
            raise ValueError(f"Put authorship markers on standalone lines on line {i + 1}")
        else:
            match = ATX.match(row)
            pair = (len(match[1]), match[2]) if match else None
            if i > start and re.fullmatch(r" {0,3}(?:=+|-+)", row) and masked[i - 1].strip() and not ATX.match(masked[i - 1]):
                pair = (1 if token[0] == "=" else 2, masked[i - 1].strip())
            if pair:
                level, heading = pair
                sections = [item for item in sections if item[0] < level]
                key = (tuple(sections), level, heading)
                seen[key] = seen.get(key, 0) + 1
                sections.append((level, heading, seen[key]))
    if opened:
        raise ValueError(f"Unclosed authorship marker on line {opened[0] + 1}")
    return "".join(output), snapshots
