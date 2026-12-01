<!-- harness:managed:start -->
<!-- harness:managed:meta source=AGENTS.md sha256=b203f7218426011a -->
<!-- NO EDITAR A MANO. Generado desde AGENTS.md por scripts/harness-sync.py -->
# AGENTS.md — kiss-ai-agents

Contrato de este proyecto para cualquier agente. Fuente única de verdad: `CLAUDE.md` y los adaptadores de Cursor/Codex/Copilot se generan desde aquí (`python3 scripts/harness-sync.py`).

Lee antes el `AGENTS.md` de la carpeta raíz (`../../AGENTS.md`): accesos (`.env`), memoria compartida y estructura común.

## Qué es

KISS Agents: agentes como carpetas de Markdown. Runtime mínimo en **Python stdlib** (`local/runtime/`) que carga la carpeta del agente, llama al proveedor (OpenAI / Anthropic / stub), aplica las escrituras y se dispara por cron o `POST /api/tick`. Repo: `github.com/Borja-d-ruano/kiss-ai-agents` (público).

## Comandos

```bash
cd local/runtime
python3 main.py run ../examples/daily-email-summary "Genera un resumen"   # one-shot (stub por defecto)
python3 main.py serve                                                    # HTTP :8787 (/api/run, /api/tick, /health)
python3 main.py tick                                                     # ejecuta los agentes que tocan según schedule.md
```

Proveedor real: `KISS_PROVIDER=openai|anthropic` + API key (del `.env` raíz). Tests: no hay suite todavía.

## Estructura

- `local/` — runtime, scripts de cron, ejemplos de agentes, docs técnicas. Tiene su propio `AGENTS.md`.
- `cloud/` — `agents-finder` (UI estática + servidor stdlib) y `code-executor-mcp` (Cloudflare Worker, TypeScript).
- `docs/` — tutoriales ES/EN.

## Convenciones

- Python **solo stdlib**; sin dependencias pip salvo decisión explícita.
- El presupuesto de líneas del runtime es parte del diseño (ver README).

## Planes

Planes ejecutables en `.pacto/plans/{current,to-implement,done,outdated,archive}/<slug>/`. Crear con la skill `create-plan`, ejecutar tarea a tarea con `plan-task`, uno a uno, nunca en bloque. `pacto status` para ver el estado.

## Gotchas

- `local/AGENTS.md` enlaza a `../../analisis-docs/KISS_agents-analisis-y-propuesta.md`, que no existe en este repo (venía de otro repo). Pendiente de decidir si se trae o se quita el enlace.
<!-- harness:managed:end -->
