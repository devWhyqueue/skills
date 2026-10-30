"""Tests for audit.checks_comments."""

from __future__ import annotations

from audit.checks_comments import MAX_COMMENT_LENGTH, comment_violation_tuples


def _rules(
    source: str, added_lines: set[int] | None = None
) -> list[tuple[str, int | None]]:
    return [
        (rule, line)
        for rule, line, _, _ in comment_violation_tuples(source, added_lines or set())
    ]


def test_flags_only_added_comments() -> None:
    source = "# old\nx = 1  # new\n"
    assert _rules(source, {2}) == [("comments.added_in_change", 2)]


def test_ignores_tool_directives_and_hash_in_strings() -> None:
    source = 'x = "# not a comment"  # noqa: E501\ny = 1  # type: ignore\n'
    assert _rules(source, {1, 2}) == []


def test_flags_overlong_comment() -> None:
    source = "# " + "x" * MAX_COMMENT_LENGTH + "\n"
    assert _rules(source) == [("comments.max_length", 1)]


def test_flags_multi_line_block_once() -> None:
    source = "# one\n# two\n# three\nx = 1\n# alone\n"
    assert _rules(source) == [("comments.single_line", 1)]


def test_inline_comments_do_not_form_a_block() -> None:
    source = "x = 1  # a\ny = 2  # b\n"
    assert _rules(source) == []
