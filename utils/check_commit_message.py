"""Check commit messages for length and blank-line shape."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

MAX_LENGTH = 72
SCISSORS = "# ------------------------ >8 ------------------------"


def problems_for_message(text: str, label: str) -> list[str]:
    """Return every problem in one commit message."""
    problems: list[str] = []
    content: list[tuple[int, str]] = []
    for number, line in enumerate(text.splitlines(), 1):
        if line == SCISSORS:
            break
        if line.startswith("#"):
            continue
        content.append((number, line))

    while content and not content[-1][1].strip():
        content.pop()

    if not content:
        return [f"{label}: empty commit message"]

    number, subject = content[0]
    if not subject.strip():
        problems.append(f"{label}:{number}: empty subject")
    if len(subject) > MAX_LENGTH:
        problems.append(
            f"{label}:{number}: line is {len(subject)} characters;"
            f" max {MAX_LENGTH}"
        )

    if len(content) > 1 and content[1][1].strip():
        problems.append(
            f"{label}:{content[1][0]}: expected a blank line after subject"
        )

    previous_blank = False
    for number, line in content[1:]:
        if len(line) > MAX_LENGTH:
            problems.append(
                f"{label}:{number}: line is {len(line)} characters;"
                f" max {MAX_LENGTH}"
            )
        blank = not line.strip()
        if blank and previous_blank:
            problems.append(f"{label}:{number}: consecutive blank lines")
        previous_blank = blank

    return problems


def messages_in_range(
    revision_range: str,
) -> list[tuple[str, str]]:
    """Return the label and message of each commit in a revision range."""
    hashes = subprocess.run(
        ["git", "rev-list", revision_range],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()
    messages = []
    for sha in hashes:
        message = subprocess.run(
            ["git", "show", "-s", "--format=%B", sha],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        messages.append((sha[:12], message))
    return messages


def main(argv: list[str] | None = None) -> int:
    """Check message files or every commit in a git revision range."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("messages", nargs="*", type=Path)
    parser.add_argument("--range", dest="revision_range")
    args = parser.parse_args(argv)

    if args.revision_range:
        messages = messages_in_range(args.revision_range)
    elif args.messages:
        messages = [
            (str(path), path.read_text(encoding="utf-8"))
            for path in args.messages
        ]
    else:
        parser.error("give a commit message file or --range")

    problems = []
    for label, text in messages:
        problems.extend(problems_for_message(text, label))
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
