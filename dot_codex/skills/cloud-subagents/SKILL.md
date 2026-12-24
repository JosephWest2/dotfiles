---
name: cloud-subagents
description: Launch and resume Codex Cloud sessions through the Codex CLI, track completion, and verify remote results. Use for Codex cloud workers. Claude delegation uses claude-subagents.
---

# Codex Cloud sessions

Use the installed CLI with the user's ChatGPT login when the user requests
Codex Cloud. The worker has its own filesystem and conversation. Give it the
goal, repository and revision, relevant constraints, checks and expected result.
Keep changes, publication and communication within the user's authorization.

## Start and resume

Check `codex --version`, `codex login status` and `codex exec --help`. Use
ChatGPT sign-in. Do not read credentials or switch to API billing.
From the intended GitHub checkout, use a tracked shell process:

```sh
env -u CODEX_THREAD_ID -u OPENAI_API_KEY -u CODEX_API_KEY -u OPENAI_BASE_URL \
  codex exec --cloud --json 'Read-only check: report git rev-parse HEAD and the branch.' </dev/null
```

- Add `--env ENV_ID` when starting a new thread in a saved environment.
  For interactive use, run `codex --cloud` and use `/cloud-environment`.
- For a task without a repository, run outside a checkout and add
  `--skip-git-repo-check`. Close stdin when passing a prompt as an argument.
- Record the UUID in `thread.started`. Follow the process to exit. Look for
  `item.completed` with `item.type == "agent_message"` and
  `item.phase == "final_answer"`, then `turn.completed` and exit 0.
  Read the answer for blockers and verify results independently. An early
  commentary message or a started thread does not establish success.
- For a follow-up use the same environment-variable cleanup and
  `codex exec resume --cloud --json UUID 'Follow-up' </dev/null`.
  This sends another turn. If a connection drops, check the existing
  conversation before repeating any action. Keep the process handle for
  foreground monitoring. The legacy queue watcher does not track these runs.

## What was verified

On 2026-12-23 with CLI 0.180.0, a new Cloud run outside Git started without
a checkout and a resumed turn recalled the first answer. Running from a
GitHub repository without `--env` provisioned the remote default branch's
commit on a branch called `work`, even though the local branch and HEAD
differed. Verify the remote SHA before relying on a particular revision.
Local changes and personal skills should not be assumed present.

[CLI 0.175.0](https://learn.chatgpt.com/docs/changelog) removed `codex cloud`
and `codex apply`. The bundled Python runner depends on those commands.
Use [legacy instructions](references/legacy-cli.md) only for old runs.
See [Cloud environments](https://learn.chatgpt.com/docs/environments/cloud-environments)
for preparing, publishing and testing reusable private environments.
