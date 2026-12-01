---
name: plan-task
description: Execute one task of a Pacto plan end to end — read the task, implement it, run the tests, and record verifiable evidence with `pacto exec`. Use when working through a plan in `.pacto/plans/current`, when asked to advance or close a task `N.M`, or when a plan task needs to be marked done.
---
<!-- harness:managed:start -->
<!-- harness:managed:meta source=harness/skills/plan-task/SKILL.md sha256=64f323e011fc242e -->
<!-- NO EDITAR A MANO. Generado desde harness/skills/plan-task/SKILL.md por scripts/harness-sync.py -->
# Execute A Plan Task

One task at a time. A task is closed when the code works **and** the plan
carries evidence a machine can re-check — not when it merely says "done".

Creating a plan, or giving an old plan the structure this requires, is the
`create-plan` skill. This skill starts once `tasks.md` has numbered tasks.

## Preconditions

Ask the tool, do not eyeball the folder:

```bash
pacto status --root .pacto/plans --repo-root . --format table
```

The plan is executable when its **task count is greater than 0** — that count is
the `N.M` tasks parsed from `tasks.md`. `pacto exec` can only target `N.M`, and
only while the plan sits in `current`.

- Plan not in `current` → `pacto move <from-state> <slug> current --root .pacto/plans`
- 0 tasks, or phases written as prose → stop and bring it to contract first
  (`create-plan`). Do this for the one plan you are about to execute, never as a
  bulk pass over the workspace.
- Check the binary before executing: `pacto version` must be 0.1.26 or higher
  (older versions generate the Claude skills without YAML frontmatter).

Do **not** use `pacto normalize` as the gate: it analyses a single document per
plan, so it reports `missing_core_*` for sections that exist in a sibling file.
It is meaningful for legacy single-file plans only. And never run it with
`--write`, which rewrites every plan in scope at once — the bulk pass this
workflow exists to avoid.

## The Loop

```
plan-explorer    → what task N.M actually asks for, without loading the plan
code-explorer    → where that lives, returns file:line
design-reviewer  → first task of a phase only: is the approach sound against
                   the code that exists? Fix the design before coding
main thread      → implement it, tests included
test-reviewer    → would these tests fail if the code were wrong?
test-runner      → run the tests, get TEST_REFS back
pacto exec       → mark N.M and record the evidence
ci-logs          → only if the pipeline goes red after pushing
```

Every subagent is read-only by design: they return coordinates, verdicts
and conclusions, never edits. Implementation always happens in the main thread.

The commands to build and test are not here: they are in the «Comandos» section
of the project's `AGENTS.md` (tests included). `test-runner` reads them there.

## Revisar es parte de construir

Las puertas automáticas comprueban la **forma**: que el plan tenga su
estructura, que el linter pase. Ninguna comprueba que el diseño sea el adecuado
ni que los tests demuestren algo. Eso lo hacen tres revisores, en tres momentos:

| Momento | Revisor | Qué evita |
|---------|---------|-----------|
| Antes del primer código de cada fase | `design-reviewer` | Construir lo que ya existe, o algo que no cabe en el código de al lado |
| Al escribir los tests de una tarea | `test-reviewer` | Tests verdes que seguirían verdes con el código roto |
| Al cerrar cada fase, sobre su diff | `code-reviewer` + `test-reviewer` | Bugs, huecos de seguridad y deuda que entran sin que nadie lea el diff |

Cuesta tiempo por tarea, y es a propósito: un fallo de diseño encontrado antes
de escribir cuesta un párrafo; encontrado al cerrar el plan cuesta la fase.

**Lo que devuelvan se resuelve, no se archiva.** Cada hallazgo acaba en uno de
tres sitios: se arregla en la misma tarea, se convierte en una tarea nueva de la
fase, o se descarta diciendo por qué en la evidencia. Un hallazgo sin destino es
un hallazgo ignorado.

**Las mutaciones que el `test-reviewer` dice que nadie pilla se comprueban.**
Aplica las dos más probables a mano, corre el test, comprueba que se pone rojo y
deshaz el cambio. Si sigue verde, falta un test — y eso es lo que convierte la
opinión del revisor en evidencia.

### Sin salidas fáciles

Los revisores no tocan código, así que no ganan nada dejando pasar un fallo. El
atajo, si lo hay, está en quien arregla lo que encontraron. Estas salidas **no
cuentan como arreglo**:

- Un `try/except` o un valor por defecto que esconde el error en vez de
  resolverlo
- Un test que se debilita, se marca `skip`, se excluye de CI o deja de comprobar
  lo que comprobaba para que pase
- Una entrada nueva en una lista de deuda, un `noqa` o una excepción para que
  una puerta deje de quejarse
- Arreglar el caso que el revisor describió y no los iguales que tiene al lado
- Descartar un hallazgo porque «ya existía antes» o «lo hará otro plan» sin
  decirlo a quien decide

Descartar es válido solo cuando el hallazgo es falso, y se dice por qué con la
línea de código que lo refuta. Si es real pero no toca ahora, se convierte en
tarea con su número, y se le dice a quien manda.

**Y después de arreglar, se vuelve a revisar.** El `code-reviewer` y el
`test-reviewer` pasan otra vez, **frescos**, sobre el diff de los arreglos: así
quien juzga el arreglo no es quien lo hizo. Las mutaciones que antes salían
verdes se aplican de nuevo y tienen que salir rojas.

La tarea de revisión de fase se cierra con lo que se hizo con cada hallazgo:

```bash
pacto exec current <slug> --root .pacto/plans --step 9.11 \
  --evidence "[9.11] code-reviewer: 2 hallazgos, arreglados en src/billing/products.py; test-reviewer: 1 mutación sin pillar, test añadido en tests/test_products.py"
```

In tools without subagents (Codex, Cursor, Copilot), inline the constraints
instead — read each agent's definition in `.claude/agents/` and apply it in the
main thread.

## What Counts As Evidence

`pacto status` extracts claims from plan documents and validates them against
the repo, reporting each as `verified`, `partial` or `unverified`. It
understands four categories, so evidence is worth writing in those terms:

| Category | Write it as | Example |
| --- | --- | --- |
| `paths` | repo-relative file paths | `src/sensors/imu.c` |
| `symbols` | function/class names that exist | `ImuCalibrator` |
| `endpoints` | routes as the service exposes them | `POST /api/v1/readings/` |
| `test_refs` | test files or node ids that ran | `tests/test_imu.py::test_calibration` |

Prose like "se implementó la calibración" verifies as nothing. The same claim
written as a path plus a `test_ref` verifies on every later `pacto status`.

Minimum to close a task: the paths touched, and a `test_ref` that ran green.
If the task changed an API surface, name the endpoint too.

## Una capacidad sin declarar no existe

Si la tarea **añade una capacidad** —un endpoint, un comando, una herramienta,
un estado, un permiso, algo que un agente pueda usar o que un usuario pueda
pedir— no se cierra hasta que esa capacidad está declarada donde se consume: en
la documentación del proyecto que lee quien la va a usar (`AGENTS.md`, README o
`docs/`).

Esto **no se aplaza al final del plan**. Documentar en una tanda al terminar es
la forma habitual de no documentar: cuando llega el momento, nadie recuerda los
matices y lo que se escribe es genérico.

La prueba de que está bien hecha: **un agente que no estuvo en la tarea puede
explicar la capacidad nueva sin que nadie se lo cuente**. Si no puede, no está
declarada, está anotada.

### Qué escribir: seis campos, siempre los mismos

Sin formato fijo cada uno escribe algo distinto y la documentación se llena de
prosa que no se puede consultar. Toda capacidad se declara con estos seis
campos, y solo estos:

| Campo | Qué responde | Ejemplo |
|-------|--------------|---------|
| **Nombre** | Cómo se llama, en el vocabulario del usuario | «Calibrar el sensor» |
| **Qué hace** | Una frase, sin jerga interna | Recalcula los offsets sin perder la configuración |
| **Dónde vive** | Parte del proyecto | Firmware → módulo de sensores |
| **Requisitos previos** | Qué debe existir antes | El sensor debe estar inicializado |
| **Cómo se invoca** | Endpoint, comando, herramienta o ruta de interfaz | `POST /api/v1/sensors/{id}/calibrate` |
| **Si no se puede** | Qué responder cuando no está disponible | «El sensor no responde» |

Dos que se saltan siempre y son los que más valen: **requisitos previos**, que es
lo que permite guiar en orden a quien la use; y **si no se puede**, que es lo que
evita que improvise cuando algo falta.

Esto **depende de disciplina**, no de una comprobación: ninguna puerta detecta
una capacidad sin declarar. Es exactamente la diferencia que costó cara en el
proyecto donde nació este harness: su `AGENTS.md` repetía tres veces que la
documentación de endpoints debía seguir a la implementación, y hubo que crear un
subagente para descubrir lo que ya había derivado.

## Recording It

```bash
pacto exec current <slug> --root .pacto/plans --step 1.2 \
  --evidence "[1.2] src/sensors/imu.c; tests: tests/test_imu.py::test_calibration" \
  --dry-run                     # preview first; drop it to write
```

**La evidencia empieza por `[N.M]`.** `pacto` no guarda a que tarea pertenece
cada linea, asi que sin ese prefijo la seccion de evidencia es una lista de
horas huerfanas: no se puede leer, y `plan-time.py` no puede decir si el tiempo
se fue en decidir o en construir. Son cinco caracteres y es la unica forma de
saberlo.

`pacto exec` writes only plan artifacts, never source code. Marking a task by
hand-editing the checkbox in `tasks.md` skips the evidence trail — use the CLI.

Blocked instead of done:

```bash
pacto exec current <slug> --root .pacto/plans --step 1.2 \
  --blocker "needs the sandbox credentials"
```

A task whose tests fail is **not** closed with a note saying so. Either fix it
or record it as a blocker.

## Empujar

Un commit cierra una tarea. Qué dispara un push —CI, un despliegue— lo dice el
`AGENTS.md` del proyecto; léelo antes de empujar a mitad de plan.

Si al cerrar la fase la suite sale roja, el arreglo es una tarea mas de esa fase,
no un parche despues: la fase no esta cerrada.

## Closing The Plan

Antes de mover el plan, registrar lo que costo de verdad:

```bash
python3 scripts/plan-time.py <slug>
```

Y escribir el resultado junto a la estimacion, en los metadatos de `tasks.md`:

```markdown
- Estimación: 12.5 h  ·  Real: 14.1 h  ·  desvío +13%  ·  colateral 3.2 h
```

Sin esa linea, el plan se cierra y la informacion se pierde: al siguiente que
estime le queda la misma intuicion que habia antes. Con ella, cada plan cerrado
afina el siguiente. `scripts/plans-check.py` avisa de un plan en `done` sin ella.

When every phase is checked, `pacto status --root .pacto/plans --repo-root .`
should show no `unverified` claims for that slug, and `pacto normalize` no
`missing_core_evidence`. Then move it:

```bash
pacto move current <slug> done --root .pacto/plans
```

Commit the plan artifacts with the code they describe, so the evidence and the
change land in the same diff.
<!-- harness:managed:end -->
