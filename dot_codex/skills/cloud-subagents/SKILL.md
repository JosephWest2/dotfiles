---
name: cloud-subagents
description: Launch and resume Codex Cloud sessions through the Codex CLI, select a saved environment, track completion, and verify remote results. Use for Codex Cloud workers. Claude delegation uses claude-subagents.
---

# Codex Cloud sessions

Use the installed CLI with the user's ChatGPT login when the user requests
Codex Cloud. A new session has its own filesystem and conversation. Give it
the goal, repository and revision, constraints, checks and expected result.
Include the scope of any authorized edits, commits, pushes or PRs.

## Start a session

Check `codex --version`, `codex login status` and `codex exec --help`. Use
ChatGPT sign-in. Do not read credentials or switch to API billing.

For interactive use, run `codex --cloud`. Use `/cloud-environment` to choose an
environment, or pass `--env ENV_ID` on launch. Reopen a conversation with
`codex resume --cloud UUID`.

For scripts, run from the intended GitHub checkout on a tracked process handle.
This example asks the worker to verify its starting point.

```sh
env -u CODEX_THREAD_ID -u OPENAI_API_KEY -u CODEX_API_KEY -u OPENAI_BASE_URL \
  codex exec --cloud --json 'Read-only check: report git rev-parse HEAD and the branch.' </dev/null
```

- Add `--env ENV_ID` to select a published environment for a new session.
  Supply the saved environment ID. The old runner's `cloud-agent.environment`
  Git setting has no effect on this command.
- Without `--env`, the CLI can infer the repository from the GitHub origin.
  For a repository-free task, run outside Git with `--skip-git-repo-check`.
  Keep that flag when resuming from outside a checkout.
- To send a longer brief, use `codex exec --cloud --json - < brief.md` with
  the same environment cleanup. Check that the brief is suitable for upload.
  With an argument prompt, close stdin to prevent extra input or a wait for EOF.
- Check the actual remote SHA against the requested revision. A local checkout,
  worktree and unpublished edits may differ from what Cloud receives.
  Include relevant local instructions in the brief.

## Track and follow up

Record the UUID from `thread.started` and follow the process to exit. Read
`item.completed` events for `item.type == "agent_message"`. The final response
has `item.phase == "final_answer"`. Look for `turn.completed` and exit 0,
then check the answer for blockers and verify results independently.
A commentary message can arrive well before the work finishes.

To send another turn to that same workspace and conversation, substitute
the recorded UUID. A resume sends new input. If a connection drops, inspect
the existing conversation before repeating an action.

```sh
env -u CODEX_THREAD_ID -u OPENAI_API_KEY -u CODEX_API_KEY -u OPENAI_BASE_URL \
  codex exec resume --cloud --json UUID 'Report the checks and git status.' </dev/null
```

Use the host's process completion notifications if available. The CLI streams
the answer directly. The legacy runner's parent queue, report file and patch
retrieval do not apply. Have the worker return a commit or PR link when
publication was authorized. Otherwise inspect the diff in the Cloud session.

## Prepare and verify a reusable environment

In the web or desktop app, open **Settings → Codex Cloud → Environments**.
Choose **Create environment**, select the repositories and use the setup
chat to install and test dependencies. For private use check **Only me**.
Review the install script, startup instructions and network settings, then
publish the prepared environment. Saving settings in a regular chat does
not capture the packages or files installed there.

Start a **new** session with the same environment cleanup as above.

```sh
env -u CODEX_THREAD_ID -u OPENAI_API_KEY -u CODEX_API_KEY -u OPENAI_BASE_URL \
  codex exec --cloud --env ENV_ID --json - < verification-brief.md
```

Ask for the checkout revision, required tool versions and installed dependencies.
Check that Git LFS assets contain real files. Then run the project's documented
checks in its required isolation.
An existing session retains its own workspace across publication.

## Evidence and compatibility

Live checks on 2026-12-23 with CLI 0.180.0 verified a repository-free
launch, a resumed turn recalling the first answer, and automatic GitHub
checkout. The default environment checked out the remote default branch's
commit on a branch called `work` even though local HEAD differed. The
provisioned checkout had LFS pointers. `git lfs install --local` and
`git lfs pull` restored the assets. The client build and locked Cargo
fetch passed. These checks used the default environment.

[CLI 0.175.0](https://learn.chatgpt.com/docs/changelog) introduced scripted
Cloud runs and removed `codex cloud` and `codex apply`. The bundled
[legacy runner](references/legacy-cli.md) uses that removed interface.
Its environment discovery limitation and offline tests concern old runs.
See [Cloud environments](https://learn.chatgpt.com/docs/environments/cloud-environments)
for publication and [the CLI change](https://github.com/openai/codex/pull/65586)
for streaming and recovery behavior. Use the installed CLI's help for flag names.
