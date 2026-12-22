---
name: commit-msg
description: Stage changes and return a commit message in chat without committing. Use only when the user types /commit-msg.
disable-model-invocation: true
---

Invoke the `caveman:caveman-commit` skill through the Skill tool with these args:

> Stage changes and return English commit message with max. 3 lines of body in chat. Do not commit anything.

These args override that skill wherever they conflict, including any rule against staging.

- Write the commit message in English, even if the repo history or the chat uses another language.
- Before staging, check `git status`. Leave out files that likely contain secrets and name them in chat.
- Never run `git commit`, `git commit --amend` or `git push`.
