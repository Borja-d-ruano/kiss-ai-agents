---
name: simplicity-audit
description: Hunts for concrete over-engineering in a bounded scope — dead config knobs that are read but never applied, unused code, speculative abstractions, duplicated logic, and oversized files. Use when asked to simplify, to check KISS/DRY/YAGNI, to find dead or unused code, to review whether something is over-engineered, or before extending an area that already feels bloated.
---
<!-- harness:managed:start -->
<!-- harness:managed:meta source=harness/skills/simplicity-audit/SKILL.md sha256=dd3cb8d40b6f7460 -->
<!-- NO EDITAR A MANO. Generado desde harness/skills/simplicity-audit/SKILL.md por scripts/harness-sync.py -->
# Simplicity Audit

Finds **specific, provable** over-engineering. Not a style opinion: every
finding must point at code and say what would change if it were removed.

"This could be simpler" is not a finding. "This setting is exposed to users,
documented in three places, and never read" is.

## Always Bound The Scope

Never audit the whole repo — it produces noise nobody acts on. Require one of:

- a directory (`src/sensors/`)
- a diff (`git diff main...HEAD`)
- a feature or symbol the user names

If the user did not bound it, ask before scanning. For a wide scope, delegate
the search to the `code-explorer` subagent so file bodies never enter the main
conversation.

## What To Look For

### 1. Disconnected knobs (the highest-value finding)

Config that is settable — model field, settings key, API parameter, CLI flag,
build define, preset — but never reaches the code that would act on it. Users
configure it and nothing changes.

```bash
rg -n "<candidate>" --glob '!*/.venv/*' -l
rg -n "<candidate>" path/to/module.py     # ¿solo la asignación?
```

A knob is dead when it is read into a variable, or stored on a model, and the
value never flows into a query, a filter, a request, or a branch. Confirm by
listing every occurrence — one hit inside the execution path is enough to
clear it.

### 2. Unused code

Functions, classes, components, endpoints and constants with no callers.

```bash
rg -n "def <name>|class <name>|const <name>" --glob '!*/.venv/*'
rg -n "\b<name>\b" --glob '!*/.venv/*' -l    # ¿solo el archivo que lo define?
```

### 3. Speculative abstraction (YAGNI)

- Base classes, interfaces or strategy registries with exactly one implementation
- Parameters that every caller passes with the same value, or never passes
- Branches gated on a flag that is always the same value
- Comments announcing future use ("por ahora", "de momento", "TODO: soportar")

```bash
rg -n "for future|por ahora|de momento|not implemented|TODO: soportar" --glob '!*/.venv/*'
```

### 4. Duplicated logic (DRY)

The same rule implemented in more than one place, where changing one and not
the other is a bug. Prioritise duplication that spans components — a
validation that lives in both the client and the server (or in the firmware
and the host tool) will drift.

### 5. Oversized files

Report only when the file is in scope and the audit found something concrete
inside it. Size alone is not a finding; it is context for one.

```bash
git ls-files "*.py" "*.ts" "*.tsx" "*.js" "*.c" "*.h" "*.cpp" "*.rs" "*.go" | xargs wc -l | sort -rn | awk '$1>1500'
```

## Before Reporting: Rule Out The False Positives

Most stacks resolve things dynamically. Check each candidate against the cases
that apply to this project before calling it dead:

- **Config read by name**: settings keys read via `getattr`/`os.environ`, env
  vars, build-time defines
- **Framework hooks**: signals, management commands, migrations, middleware,
  anything registered by decorator or in a registry and never called directly
- **UI**: components referenced only from a route table or lazy import
- **Firmware**: interrupt handlers, weak symbols, callbacks registered by
  name, symbols referenced from the linker script or the startup code
- **Serializers / API fields**: they are surface — used by clients, not by code
- **Tests**: something used only by tests is not dead; it is under-integrated
- **Public API**: an endpoint or command with no in-repo caller may have
  external ones

If you cannot rule these out, report it as `SOSPECHA`, not as confirmed.

## Report Format

Rank by cost of leaving it. Keep it under ~40 lines; a long list gets ignored.

```
SCOPE: <what was audited>

CONFIRMADO
  - path/file.py:123 — <what it is> — <evidence: every occurrence checked>
    Impacto: <what breaks or misleads today>
    Acción: <remove | wire it up | collapse into X>

SOSPECHA
  - path/file.py:456 — <what it is> — <what could not be ruled out>
    Para confirmar: <the exact check that would settle it>

LIMPIO: <what was audited and found justified — say this explicitly>
```

Always include `LIMPIO`. An audit that only lists problems reads as a
complaint; naming what is fine is what makes the rest credible.

## What Not To Do

- Do not report "this is complex" without naming what to remove
- Do not propose a rewrite; propose a deletion or a wiring fix
- Do not touch code — this skill only reports. Fixes are a separate decision
- Do not count lines as a proxy for quality
<!-- harness:managed:end -->
