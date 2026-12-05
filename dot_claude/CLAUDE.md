# Global Agent Instructions

- Never use vendor or agent prefixes such as `codex/`, `claude/`, or `t3code/` in Git branch names. Use descriptive, vendor-neutral branch names.
- On the Arch Linux desktop the interactive shell is fish. Give commands the user will type in fish syntax (`for x in a b; ...; end`, `set VAR value`), not bash. Claude Code `!` commands and agent tool shells run bash, so use bash syntax there.
- When you run into a bug, missing feature, or other problem in a repository the user owns (GitHub user `JosephWest2`) that is tied to the current work, such as the repo you are working in or a tool or dependency that comes from one of their repos, you may file an issue there with `gh issue create` as needed without asking first. Search existing issues first to avoid duplicates, include repro steps and context, and mention any issue you filed in your reply. Do not file issues in repositories the user does not own.
