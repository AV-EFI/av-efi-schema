"""The in-memory entry points agree with the file entry point."""

import json

from avefi_validate import (
    PLACEHOLDER_ISSUER_ID,
    Limits,
    check_bytes,
    check_file,
    check_text,
    io,
)

from helpers import ITEM, MANIFESTATION, WORK, broken_hierarchy, with_issuer


def _document(*dicts):
    return json.dumps(list(dicts))


def test_check_text_and_check_file_agree(tmp_path, validator):
    target = tmp_path / "records.json"
    target.write_text(
        _document(WORK, MANIFESTATION, ITEM), encoding="utf-8"
    )
    from_file = check_file(target, schema_validator=validator)
    from_text = check_text(
        target.read_text(encoding="utf-8"),
        name=str(target),
        schema_validator=validator,
    )
    assert from_text.report.to_dict() == from_file.report.to_dict()
    assert from_text.report.sha256 == from_file.report.sha256


def test_check_text_accepts_a_single_record(validator):
    """A JSON object is one record; it is not required to be a list."""
    outcome = check_text(json.dumps(WORK), schema_validator=validator)
    assert outcome.report.initial == 1
    assert len(outcome.records) == 1
    assert "record.unparseable" not in [
        str(d.code) for d in outcome.report.diagnostics
    ]


def test_check_text_reports_invalid_json(validator):
    outcome = check_text("{", schema_validator=validator)
    assert outcome.report.passed is False
    assert [d.code for d in outcome.report.diagnostics] == [
        "file.invalid_json"
    ]


def test_check_bytes_reports_non_utf8(validator):
    outcome = check_bytes(b"\xff", schema_validator=validator)
    assert outcome.report.passed is False
    assert [d.code for d in outcome.report.diagnostics] == [
        "file.unreadable"
    ]
    assert outcome.report.sha256 is not None


def test_check_text_needs_no_file(tmp_path, monkeypatch, validator):
    monkeypatch.chdir(tmp_path)
    before = set(tmp_path.iterdir())
    outcome = check_text(
        io.dumps(broken_hierarchy()),
        schema_validator=validator,
        remove_invalid=True,
    )
    assert outcome.report.passed is False
    assert set(tmp_path.iterdir()) == before


def test_check_text_honours_placeholder_and_limits(validator):
    placeholder = io.dumps(with_issuer(PLACEHOLDER_ISSUER_ID))
    rejected = check_text(
        placeholder,
        schema_validator=validator,
        placeholder_issuer_id=PLACEHOLDER_ISSUER_ID,
    )
    assert "issuer.placeholder" in [
        str(d.code) for d in rejected.report.diagnostics
    ]

    accepted = check_text(placeholder, schema_validator=validator)
    assert "issuer.placeholder" not in [
        str(d.code) for d in accepted.report.diagnostics
    ]

    small = Limits(line_limit=10)
    outcome = check_text(
        io.dumps(broken_hierarchy()),
        schema_validator=validator,
        limits=small,
    )
    assert "field.too_long" in [
        str(d.code) for d in outcome.report.diagnostics
    ]
