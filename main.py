#!/usr/bin/env python3
"""Cat's Out-of-Office: one funny auto-reply line, written by the cat.

The joke is built from concrete feline facts rather than a generic pun:
the cat's exact weight, the hour it will sit on the inbox, and what
happens to urgent mail on the desk. Deterministic, stdlib only.
"""

import os
import sys

# The scene, as facts. Keeping them named makes the line easy to audit:
# a small cat, a very specific hour, a hard return date for the human.
CAT_WEIGHT_KG = "4.2kg"
SITTING_HOUR = "3:17 a.m."
HUMAN_RETURNS = "Monday"
DESK_DEADLINE = "Friday"

LINE = (
    f"Out of office: my human is on vacation until {HUMAN_RETURNS}, so I, "
    f"a {CAT_WEIGHT_KG} cat, am acting CEO. Urgent emails will be sat on "
    f"at {SITTING_HOUR}, then knocked off the desk by {DESK_DEADLINE}."
)

# Gate from RULES.txt: UTF-8 text of 1 to 200 characters, not only
# white space. The judge brief adds: one line, on subject (cat,
# vacation, out-of-office), and it must sound like a cat wrote it.
GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 200
REQUIRED_WORDS = ("Out of office", "vacation", "cat", "sat on", "knocked off")


def check_gate(text: str) -> list[str]:
    """Return every gate or brief problem found; empty means it passes."""
    problems = []
    if not GATE_MIN_CHARS <= len(text) <= GATE_MAX_CHARS:
        problems.append(f"length {len(text)} outside 1-200 characters")
    if not text.strip():
        problems.append("text is only white space")
    if "\n" in text.strip():
        problems.append("text is not one line")
    # A single visual line can still be spoiled without a newline:
    # carriage returns and tabs break the one-line rendering, other
    # control characters can corrupt the UTF-8 text for the judge,
    # and leading/trailing or doubled spaces waste the 200-char
    # budget on nothing. Reject all of them up front.
    if text != text.strip():
        problems.append("text has leading or trailing white space")
    if "  " in text:
        problems.append("text contains a double space")
    for char in text:
        if ord(char) < 32 or ord(char) == 127:
            problems.append(f"text contains control character U+{ord(char):04X}")
            break
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("text is not encodable as UTF-8")
    for word in REQUIRED_WORDS:
        if word not in text:
            problems.append(f"missing on-subject phrase: {word!r}")
    return problems


def main() -> int:
    problems = check_gate(LINE)
    if problems:
        for problem in problems:
            print(f"gate check failed: {problem}", file=sys.stderr)
        return 1

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    entry_path = os.path.join(output_dir, "entry.txt")
    with open(entry_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(LINE + "\n")

    print(LINE)
    print(f"gate ok: {len(LINE)} chars, 1 line, wrote {entry_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
