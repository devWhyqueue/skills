---
name: clean-code
description: Review and automatically fix uncommitted or untracked Python files against the bundled clean-code rules. Use after editing Python code or when asked to check Python code quality.
---

First read `clean_code_rules.yml` in this skill's directory. The script enforces only `AUTO` rules. Apply the `MANUAL` rules yourself to the changed code.

Run from the calling project root, where `<skill-dir>` is this skill's directory:

`uv run python "<skill-dir>/run.py"`

Set the command timeout to at least 600000 ms (10 min).

- Default: audit, Pyright, Vulture, and pytest on changed non-test `*.py` files.
- Use `--review` to check all files changed on the branch since it forked from `main`, plus uncommitted ones. Review only reports: it does not autofix or format.
- Use `--scope <package-or-path>` to restrict files, `--vulture-scope <paths>` to set scan roots, `--test-scope <paths>` to limit pytest collection (comma-separated; default: whole project), and `--min-coverage <N>` to require coverage.
- Use `--with-sonar` to add the Sonar gate; use `--json` only when the complete machine-readable report is needed.
- Default output is concise text. Exit `0` passes, `2` fails, and `3` signals an internal error.

Fix reported violations without relaxing tools or rules, then rerun. Fix `comments.*` violations by deleting or shortening the comment; never commit to clear them.

Ruff formatting is canonical and length limits are checked afterward. Fix overages by simplifying or extracting code, never by manual reformatting.
