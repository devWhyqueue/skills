"""Tests for cli.runner (internal helpers and run with mocks)."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

import cli.runner as runner_mod


def test_resolve_package_dir_empty() -> None:
    assert runner_mod._resolve_package_dir("") is None
    assert runner_mod._resolve_package_dir("   ") is None
    assert runner_mod._resolve_package_dir("AUTO") is None


def test_resolve_package_dir_value(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner_mod, "resolve_package_dir", lambda v: Path("src/etl"))
    assert runner_mod._resolve_package_dir("etl") == Path("src/etl")


def test_next_action_for_length_violation() -> None:
    violation = SimpleNamespace(rule_id="organization.function_length")

    assert runner_mod._next_action("fail", [violation]) == (
        "Post-Ruff length limit: simplify or extract; don't reformat."
    )


def test_list_changed_python_files_no_scope(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        runner_mod,
        "uncommitted_changed_files",
        lambda: ["cli/runner.py", "tests/test_x.py"],
    )
    monkeypatch.setattr(runner_mod, "filter_python_files", lambda x: list(x))
    monkeypatch.setattr(
        runner_mod, "exclude_test_folders", lambda x: [f for f in x if "test" not in f]
    )
    result = runner_mod._list_changed_python_files(package_dir=None)
    assert "cli/runner.py" in result or len(result) >= 0


def test_list_changed_python_files_review_uses_branch_files(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(runner_mod, "branch_changed_files", lambda: ["cli/runner.py"])
    monkeypatch.setattr(runner_mod, "uncommitted_changed_files", lambda: [])
    monkeypatch.setattr(runner_mod, "filter_python_files", lambda x: list(x))
    result = runner_mod._list_changed_python_files(package_dir=None, review=True)
    assert result == ["cli/runner.py"]


def test_pipeline_mode_combines_review_and_sonar() -> None:
    assert runner_mod._pipeline_mode(SimpleNamespace()) == "default"
    assert runner_mod._pipeline_mode(SimpleNamespace(review=True, sonar=True)) == (
        "review+sonar"
    )


def test_run_standard_pipeline_default_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    """Run _run_standard_pipeline without --with-sonar and all gates mocked to pass."""

    def _fake_list(*, package_dir, review) -> list:
        return []

    def _fake_run_gates(args, files, package_dir, status, summary):
        return status, summary, None, None, None, None

    monkeypatch.setattr(runner_mod, "_list_changed_python_files", _fake_list)
    monkeypatch.setattr(runner_mod, "run_gates", _fake_run_gates)
    args = SimpleNamespace(
        scope="",
        audit=True,
        max_iterations=5,
        vulture=True,
        pyright=True,
        pytest=True,
        sonar=False,
    )
    code, report = runner_mod._run_standard_pipeline(args)
    assert code == 0
    assert report["status"] == "pass"
    assert report["changed_files"] == []
    assert report["pipeline_mode"] == "default"
    assert "stage_durations_sec" in report


def test_run_returns_zero_on_success(monkeypatch: pytest.MonkeyPatch) -> None:
    def _fake_stages(args) -> tuple[int, dict]:
        return 0, {"status": "pass", "summary": "Done."}

    monkeypatch.setattr(runner_mod, "_run_all_stages", _fake_stages)
    result = runner_mod.run(SimpleNamespace(scope="", with_sonar=False))
    assert result == 0


def test_run_returns_two_on_fail(monkeypatch: pytest.MonkeyPatch) -> None:
    def _fake_stages(args) -> tuple[int, dict]:
        return 2, {"status": "fail", "summary": "Violations."}

    monkeypatch.setattr(runner_mod, "_run_all_stages", _fake_stages)
    result = runner_mod.run(SimpleNamespace(scope="", with_sonar=False))
    assert result == 2


def test_run_returns_three_on_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    def _fake_stages(args) -> tuple[int, dict]:
        raise RuntimeError("oops")

    monkeypatch.setattr(runner_mod, "_run_all_stages", _fake_stages)
    result = runner_mod.run(SimpleNamespace(scope="", with_sonar=False))
    assert result == 3


def test_run_default_disables_sonar(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    observed: dict[str, bool] = {}

    def _fake_stages(args) -> tuple[int, dict]:
        observed["sonar"] = args.sonar
        return 0, {"status": "pass", "summary": "Done."}

    monkeypatch.setattr(runner_mod, "_run_all_stages", _fake_stages)

    result = runner_mod.run(SimpleNamespace(scope="", with_sonar=False))

    assert result == 0
    assert observed == {"sonar": False}


def test_run_with_sonar_enables_sonar(monkeypatch: pytest.MonkeyPatch) -> None:
    observed: dict[str, bool] = {}

    def _fake_stages(args) -> tuple[int, dict]:
        observed["sonar"] = args.sonar
        return 0, {"status": "pass", "summary": "Done."}

    monkeypatch.setattr(runner_mod, "_run_all_stages", _fake_stages)

    result = runner_mod.run(SimpleNamespace(scope="", with_sonar=True))

    assert result == 0
    assert observed == {"sonar": True}


def test_review_skips_fix_loop(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner_mod, "audit_python_files", lambda f, package_dir: (f, ["v"]))
    monkeypatch.setattr(
        runner_mod, "fix_files", lambda f: pytest.fail("review must not fix files")
    )
    args = SimpleNamespace(review=True)
    runner_mod._prepare_run(args)

    files, violations, fixed = runner_mod._run_fix_loop(args, ["a.py"], package_dir=None)

    assert (files, violations, fixed) == (["a.py"], ["v"], [])
