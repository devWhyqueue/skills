"""Comment checks: flag comments added in the current change and cap comment size."""

from __future__ import annotations

import io
import re
import tokenize

MAX_COMMENT_LENGTH = 100
_TOOL_DIRECTIVE = re.compile(
    r"#!|#\s*(noqa|type:|pragma|pyright:|fmt:|isort:|ruff:|-\*-)"
)

ViolationTuple = tuple[str, int | None, str, str | None]


def _comments(source: str) -> list[tuple[int, str, bool]]:
    """Return (line, text, own_line) for each comment that is not a tool directive."""
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (tokenize.TokenError, SyntaxError):
        return []
    return [
        (tok.start[0], tok.string, not tok.line[: tok.start[1]].strip())
        for tok in tokens
        if tok.type == tokenize.COMMENT and not _TOOL_DIRECTIVE.match(tok.string)
    ]


def _block_violations(comments: list[tuple[int, str, bool]]) -> list[ViolationTuple]:
    own_line = [(line, text) for line, text, own in comments if own]
    out: list[ViolationTuple] = []
    start = 0
    while start < len(own_line):
        end = start
        while end + 1 < len(own_line) and own_line[end + 1][0] == own_line[end][0] + 1:
            end += 1
        if end > start:
            out.append(
                (
                    "comments.single_line",
                    own_line[start][0],
                    (
                        f"Comment block spans {end - start + 1} lines (max 1); "
                        "cut it to one line or delete it."
                    ),
                    own_line[start][1],
                )
            )
        start = end + 1
    return out


def comment_violation_tuples(
    source: str, added_lines: set[int]
) -> list[ViolationTuple]:
    """Return (rule_id, line, message, evidence) for added, overlong and multi-line comments."""
    comments = _comments(source)
    out: list[ViolationTuple] = []
    for line, text, _ in comments:
        if line in added_lines:
            out.append(
                (
                    "comments.added_in_change",
                    line,
                    (
                        "Comment added in this change: delete it "
                        "(developer comments pass once committed)."
                    ),
                    text,
                )
            )
        if len(text) > MAX_COMMENT_LENGTH:
            out.append(
                (
                    "comments.max_length",
                    line,
                    (
                        f"Comment has {len(text)} chars (max {MAX_COMMENT_LENGTH}); "
                        "shorten or delete it."
                    ),
                    text,
                )
            )
    out.extend(_block_violations(comments))
    return out
