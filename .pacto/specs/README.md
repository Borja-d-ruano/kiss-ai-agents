# Specs Baseline

This directory holds the persistent capability baseline for pacto.

## Structure

- one folder per capability slug — for example `auth/` or `billing/`
- each capability folder contains `spec.md` with `### Requirement:` and nested `#### Scenario:` blocks
- baseline files answer "what does the system already do?" — they survive plan completion
- pacto creates and merges baseline files mechanically on `pacto move done` from plan delta blocks

## Conventions

- Use lowercase dash-separated capability folder names
- Plans express changes via `## Capability: <slug>` plus `### ADDED|MODIFIED|REMOVED|RENAMED Requirements` blocks in their `spec.md`
- humans or agents may edit baseline files directly between plan moves
