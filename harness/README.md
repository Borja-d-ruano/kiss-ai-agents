# Harness

Contexto y capacidades para agentes de IA, con **una sola fuente de verdad** y adaptadores generados por herramienta (Claude Code, Cursor, Codex, Copilot, Kilocode). Adaptado del harness de Daniel en `muveran-saas-platform` para todos los proyectos de `PERSONAL_CODE_PROJECTS/PROJECTS/`.

> Este README vive en `HARNESS/README.md` (plantilla) y se copia a `<proyecto>/harness/README.md` al instalar. Se edita solo en `HARNESS/`.

## La regla

> Cada archivo es **canónico** (escrito a mano, existe una vez) o **generado** (marcadores `harness:managed`, nunca se edita a mano). No existen copias manuales.

Si un archivo no es ninguna de las dos cosas, es deuda.

## Dos niveles

| Nivel | Dónde | Qué es |
|---|---|---|
| Plantilla | `PERSONAL_CODE_PROJECTS/HARNESS/` | Skills, subagentes y scripts comunes. Se propaga con `install.sh`. |
| Proyecto | `PROJECTS/<proyecto>/` | Copia instalada de la plantilla + lo propio del proyecto. |

```bash
bash HARNESS/install.sh PROJECTS/<proyecto>   # instalar / actualizar uno
bash HARNESS/install.sh --all                 # propagar una mejora de la plantilla a todos
```

`install.sh` sobrescribe lo que viene de la plantilla y **nunca borra** lo propio del proyecto: una skill o subagente específico de un proyecto se crea en el proyecto y sobrevive a las actualizaciones. Si sirve a todos, se sube a `HARNESS/`.

## Qué es canónico (en el proyecto)

| Ruta | Qué contiene |
| --- | --- |
| `AGENTS.md` | El contrato: qué es, comandos, estructura, convenciones, gotchas. Siempre en contexto. |
| `<subcarpeta>/AGENTS.md` | Detalle por subárbol. Se carga on-demand al tocarlo. |
| `harness/skills/` | Skills en formato `SKILL.md` (compartido entre herramientas). |
| `.claude/agents/` | Subagentes de Claude Code. |

## Qué se genera

`python3 scripts/harness-sync.py` compila lo anterior a:

| Destino | Cómo |
| --- | --- |
| `CLAUDE.md`, `<subcarpeta>/CLAUDE.md` | **Puntero** a su `AGENTS.md`: import `@AGENTS.md` + instrucción de leerlo |
| `.github/copilot-instructions.md` | Copia completa (Copilot no tiene imports) |
| `.cursor/rules/harness.mdc` | Puntero al contrato (`alwaysApply: true`) |
| `.agent/rules/harness.md` | Puntero al contrato (`trigger: always_on`) |
| `.kilocode/rules/harness.md` | Puntero al contrato |
| `.claude/skills/`, `.cursor/skills/`, `.agents/skills/` | Copia de cada skill canónica |

**Diferencia con muveran:** allí `CLAUDE.md` es una copia completa de `AGENTS.md`. Aquí es un puntero (como en alloop-intelligence) para que nadie escriba reglas en `CLAUDE.md`. Contra el fallo silencioso que preocupaba a Daniel (que el import no se expanda y Claude arranque sin contexto) lleva dos seguros: el import nativo y la instrucción en prosa de leer `AGENTS.md` antes de actuar.

Codex y Cursor leen `AGENTS.md` de forma nativa. Codex toma las skills de `.agents/skills` (`.codex/skills` es legacy para pacto: si aparece, se borra).

**Sin symlinks a propósito.** Se rompen en Windows sin `core.symlinks` y en indexadores que no los resuelven. Todo adaptador es un archivo real. (La única excepción es la memoria de Claude, que vive fuera del repo: ver `AGENT_MEMORY/`.)

`--check` falla si un adaptador está desactualizado, si sobra algo en los árboles de skills que no salga de `harness/skills/` (excepto lo marcado `pacto:managed`) o si un `AGENTS.md` tiene secciones duplicadas.

## Pacto

El segundo generador. CLI instalada en `~/.local/bin/pacto` (v0.1.26; **0.1.26 o superior**: las anteriores generan las skills de Claude sin frontmatter). `install.sh` hace `pacto init` la primera vez y `pacto install --tools codex,cursor,claude` después (nunca `--tools all`, que añade `.opencode/`).

- Sus nueve skills `pacto-*` viven en `.claude/skills/` (Claude) y `.agents/skills/` (Codex y Cursor): 18 artefactos, ninguno bajo `.cursor/`. No falta nada.
- Drift: `pacto doctor` (debe dar `drift=0`). Actualizar: `pacto update --check`.
- Planes en `.pacto/plans/{current,to-implement,done,outdated,archive}/<slug>/`; ideas en `.pacto/ideas/`; contexto por dominio en `.pacto/context/`.
- `pacto init` deja un `prd.md` en la raíz del proyecto; `install.sh` lo quita (no es necesario para `pacto doctor`).

## Qué trae la plantilla

| Tipo | Contenido |
|---|---|
| Skills | `create-plan`, `plan-recon`, `plan-task`, `simplicity-audit`, `md-to-pdf`, `github-actions-log-checker` |
| Subagentes | `ci-logs`, `code-explorer`, `code-reviewer`, `design-reviewer`, `plan-explorer`, `test-reviewer`, `test-runner` |
| Scripts | `harness-sync.py`, `harness-autosync.py` (hook), `plans-check.py`, `plan-recon.py`, `plan-time.py` |

Lo específico de muveran (diseño MUVERAN, debug QA/prod, docker, endpoints, schema-impact) no se trajo.

## Uso

```bash
python3 scripts/harness-sync.py           # tras editar un canónico (el hook lo hace solo)
python3 scripts/harness-sync.py --check   # verifica
python3 scripts/plans-check.py            # obligaciones de los planes
pacto status                              # estado de los planes
```

### Hooks

| Dónde | Evento | Qué hace |
| --- | --- | --- |
| `<proyecto>/.claude/settings.json` | `PostToolUse` en `Write\|Edit` | `scripts/harness-autosync.py`: si el archivo tocado es un `AGENTS.md` o algo bajo `harness/skills/`, regenera los adaptadores |
| `PERSONAL_CODE_PROJECTS/.claude/settings.json` | igual | El mismo script desde `HARNESS/`: sube desde el archivo editado hasta su proyecto y lo sincroniza. Cubre las sesiones abiertas en la raíz. |

En otras herramientas hay que correr `harness-sync.py` a mano.

## Añadir una skill

1. `harness/skills/<nombre>/SKILL.md` (en el proyecto, o en `HARNESS/skills/` si sirve a todos) con frontmatter `name` y `description`. La `description` decide cuándo se invoca: escríbela con los disparadores reales, no como un título.
2. `python3 scripts/harness-sync.py` (o `install.sh --all` si es de la plantilla).
3. Commit de lo canónico **y** de lo generado.

Nunca copies una skill entre directorios de herramientas.

## Presupuesto de contexto

El coste always-on es `AGENTS.md` y nada más. Regla práctica: si algo hace falta en *toda* sesión, va en `AGENTS.md`. Si hace falta a veces, es una skill. Si hay que leer mucho para producir poco, es un subagente. Si es una regla que debe cumplirse siempre, es un hook.
