---
name: github-actions-log-checker
description: Diagnose a failing GitHub Actions run with the gh CLI, in tools that have no subagents (Codex, Cursor, Copilot). In Claude Code use the ci-logs subagent instead — it reads the same logs in its own window. Use only when no subagent is available and the user asks why CI or a workflow failed.
---
<!-- harness:managed:start -->
<!-- harness:managed:meta source=harness/skills/github-actions-log-checker/SKILL.md sha256=e19231744e155953 -->
<!-- NO EDITAR A MANO. Generado desde harness/skills/github-actions-log-checker/SKILL.md por scripts/harness-sync.py -->
# GitHub Actions Log Checker

Fast, read-only diagnosis of failing GitHub Actions runs.

**In Claude Code, stop and use the `ci-logs` subagent instead.** CI logs run to
tens of thousands of lines; this skill reads them in the main thread, which is
what the subagent exists to avoid. This procedure is the fallback for tools
without subagents.

## Scope

- Read-only inspection and summarization
- No workflow edits, reruns, cancellations, or pushes unless explicitly requested

## Quick Workflow

1. Identify recent runs:

```bash
gh run list -L 10
```

2. Open the target run summary:

```bash
gh run view <run-id>
```

3. Pull failed-step logs:

```bash
gh run view <run-id> --log-failed
```

4. If logs are large, narrow to a specific job:

```bash
gh run view <run-id> --job <job-id> --log-failed
```

## Diagnosis Checklist

- Confirm which workflow failed (`CI`, `CD`, etc.)
- Separate independent failures by job
- For each failing job, capture:
  - failing step
  - exact error line/message
  - likely root cause
  - whether issue is new or recurring (compare with a previous failed run)
- Distinguish:
  - code/test/lint failures
  - infra/environment failures (disk, secrets, network, auth, container startup)
  - policy/check script mismatches

## Output Format

Return concise findings in this structure:

- `Run`: id, workflow name, link
- `Status by Job`: pass/fail snapshot
- `Root Causes`:
  - one bullet per independent failure, with the key error text
- `Recommended Next Actions`:
  - shortest path to green CI
  - ordered by impact and effort

## Useful Follow-up Commands

Inspect PR context:

```bash
gh pr view <pr-number> --json number,title,headRefName,baseRefName,url,commits,files
```

Check for recurrence:

```bash
gh run list -L 20 --branch <branch-name>
gh run view <older-run-id> --log-failed
```

## Notes

- Prefer direct error lines over long log dumps.
- If multiple jobs fail, do not treat them as one root cause.
- Mention clearly when a reported failure is already fixed by newer commits.
<!-- harness:managed:end -->
