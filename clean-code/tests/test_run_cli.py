from __future__ import annotations

from click.testing import CliRunner

import run as run_mod


def test_help_shows_with_sonar_and_not_full() -> None:
    result = CliRunner().invoke(run_mod.main, ["--help"])
    assert result.exit_code == 0
    assert "--with-sonar" in result.output
    assert "--full" not in result.output


def test_default_invocation_passes_with_sonar_false(monkeypatch) -> None:
    observed: dict[str, object] = {}

    def _fake_load_env_file(path) -> None:
        observed["env_path"] = path

    def _fake_run_skill(args) -> int:
        observed["with_sonar"] = args.with_sonar
        observed["scope"] = args.scope
        observed["min_coverage"] = args.min_coverage
        return 0

    monkeypatch.setattr(run_mod, "load_env_file", _fake_load_env_file)
    monkeypatch.setattr(run_mod, "run_skill", _fake_run_skill)

    result = CliRunner().invoke(run_mod.main, [])

    assert result.exit_code == 0
    assert observed["with_sonar"] is False
    assert observed["scope"] == ""
    assert observed["min_coverage"] is None


def test_with_sonar_flag_passes_with_sonar_true(monkeypatch) -> None:
    observed: dict[str, object] = {}

    def _fake_run_skill(args) -> int:
        observed["with_sonar"] = args.with_sonar
        return 0

    monkeypatch.setattr(run_mod, "load_env_file", lambda path: None)
    monkeypatch.setattr(run_mod, "run_skill", _fake_run_skill)

    result = CliRunner().invoke(run_mod.main, ["--with-sonar"])

    assert result.exit_code == 0
    assert observed["with_sonar"] is True


def test_json_flag_passes_as_json_true(monkeypatch) -> None:
    """Pass the complete-report switch through to the runner."""
    observed: dict[str, object] = {}

    def _fake_run_skill(args) -> int:
        observed["as_json"] = args.as_json
        return 0

    monkeypatch.setattr(run_mod, "load_env_file", lambda path: None)
    monkeypatch.setattr(run_mod, "run_skill", _fake_run_skill)

    result = CliRunner().invoke(run_mod.main, ["--json"])

    assert result.exit_code == 0
    assert observed["as_json"] is True


def test_review_flag_passes_review_true(monkeypatch) -> None:
    observed: dict[str, object] = {}

    def _fake_run_skill(args) -> int:
        observed["review"] = args.review
        return 0

    monkeypatch.setattr(run_mod, "load_env_file", lambda path: None)
    monkeypatch.setattr(run_mod, "run_skill", _fake_run_skill)

    result = CliRunner().invoke(run_mod.main, ["--review"])

    assert result.exit_code == 0
    assert observed["review"] is True
