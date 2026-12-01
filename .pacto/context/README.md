# System Context

This directory holds the system source of truth for pacto.

## Structure

- `domains/` contains one folder per domain, for example `auth/` or `billing/`
- each domain folder has `context.md` (bounded context) and `decisions.md` (ADRs)
- pacto creates domain folders mechanically when plans complete
- humans or agents enrich the files — pacto never overwrites them after creation

## Conventions

- Use lowercase dash-separated domain folder names
- `context.md`: current-state snapshot — purpose, boundary, key terms, rules, collaborators
- `decisions.md`: append-only history of architectural decisions (why things are the way they are)
