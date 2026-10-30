# clean-code

Script-backed skill to audit and clean up uncommitted and untracked Python files. Scope is uncommitted/untracked *.py only.

This skill is tracked in the standalone `skills` repo under `clean-code/`.

It enforces:
- your custom Clean Code Rules (see clean_code_rules.yml)
- comment checks: comments added in the change, comments over 100 chars, multi-line comment blocks (report only)
- ruff autofix + formatting
- vulture dead-code checks
- pyright type checks
- SonarQube Quality Gate (via pysonar), new-code scoped by default

Setup notes:
- Install the dependencies from this skill's `pyproject.toml` as dev deps in the calling project.
- Provide a `pyrightconfig.json` in the calling project that points at the project venv.

## Run
From the calling project’s venv, where `<skill-dir>` is this skill's directory:

**Default** (audit + pyright + vulture + pytest):
`uv run python "<skill-dir>/run.py"`

Default output is concise text for repeated agent runs. Add `--json` for the complete
machine-readable report, including raw tool output.

**With Sonar** (append `--with-sonar`):
`uv run python "<skill-dir>/run.py" --with-sonar`

**Review a branch** (report only, no autofix or formatting; files changed since forking from `main`, plus uncommitted ones):
`uv run python "<skill-dir>/run.py" --review`

Restrict to a package (name or path):
`uv run python "<skill-dir>/run.py" --scope etl`

Override Vulture scan roots (comma-separated) while still filtering findings to changed/scope files:
`uv run python "<skill-dir>/run.py" --scope experiments --vulture-scope experiments/class_imbalance_tcga_ut/scripts`

Tip: if you pipe JSON output to a file, write it to a temp location (e.g. `Tee-Object -FilePath $env:TEMP\\clean-code.json`) to avoid creating untracked files in your repo.
