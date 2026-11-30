"""The commit-message hook accepts clean messages and rejects layout faults."""

from utils.check_commit_message import MAX_LENGTH, problems_for_message


def test_a_wrapped_message_passes():
    text = "Subject\n\nFirst paragraph.\n\nTrailer: value\n"
    assert problems_for_message(text, "message") == []


def test_a_long_line_is_reported():
    text = "Subject\n\n" + ("x" * (MAX_LENGTH + 1)) + "\n"
    problems = problems_for_message(text, "message")
    assert any("73" in problem and "max 72" in problem for problem in problems)


def test_a_blank_line_after_the_subject_is_required():
    text = "Subject\nBody without a break.\n"
    problems = problems_for_message(text, "message")
    assert any("blank line after subject" in problem for problem in problems)


def test_consecutive_blank_lines_are_reported():
    text = "Subject\n\nBody.\n\n\nTrailer: value\n"
    problems = problems_for_message(text, "message")
    assert any("consecutive blank lines" in problem for problem in problems)


def test_comment_lines_are_ignored():
    text = "Subject\n\nBody.\n" + ("# " + "x" * 100) + "\n"
    assert problems_for_message(text, "message") == []


def test_an_empty_message_is_rejected():
    assert problems_for_message("\n\n", "message") == [
        "message: empty commit message"
    ]
