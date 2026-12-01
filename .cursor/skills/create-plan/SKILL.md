---
name: create-plan
description: Create a plan in `.pacto/plans`, or bring an existing plan up to the executable structure. Use when the user asks for a plan, roadmap or implementation strategy, and when a plan has to be made executable before working on it (no `tasks.md`, phases written as prose, or `pacto status` counting 0 tasks).
---
<!-- harness:managed:start -->
<!-- harness:managed:meta source=harness/skills/create-plan/SKILL.md sha256=939865bf5b31d371 -->
<!-- NO EDITAR A MANO. Generado desde harness/skills/create-plan/SKILL.md por scripts/harness-sync.py -->
# Create Plan

Create structured project plans following the Pacto workspace conventions (see `.pacto/plans/README.md` and `.pacto/plans/PACTO.md`). Executing a task of a plan that already has this structure is the `plan-task` skill.

## Output location

Plans live under `.pacto/plans/<state>/<slug>/` where `<state>` is one of: `current`, `to-implement`, `done`, `outdated`, `archive`.

## Canonical layout (do this)

After scaffolding with the CLI, the **only** primary documents are:

| File | Purpose |
|------|---------|
| `README.md` | Short title, estado, fecha, descripción, **índice** a los otros tres, relación con otros planes |
| `spec.md` | Alcance, problema, requisitos, criterios de aceptación, escenarios; metadatos (slug, estado) |
| `design.md` | Decisiones técnicas, módulos, diagramas, tablas de opciones, riesgos |
| `tasks.md` | Fases numeradas con checkboxes, evidencia, bloqueadores |

Scaffold with:

```bash
pacto new <state> <slug> --root .pacto/plans
```

This creates `README.md`, `spec.md`, `design.md`, `tasks.md`. **Fill those four files** — do not replace them with a single monolithic plan file.

### Un bloqueador se comprueba antes de declararlo

Un plan se escribe desde fuera, y desde fuera **ante la duda se declara la
dependencia**: parece lo prudente. Luego nadie vuelve a revisarla, y esa
suposicion se convierte en semanas de camino critico que no existe.

Paso el 2026-08-19, en el proyecto donde nacio este harness. Un plan declaro
que esperaba a que otro «unificara los dos menus». Nadie comprobo si habia dos.
**No los habia**: uno vivo y un archivo de 92 lineas sin un solo importador.
Esa arista falsa metia tres planes enteros -18,6 h- en el camino critico, y se
descubrio dos dias despues por casualidad.

La regla, por tanto:

| El bloqueador dice… | Como se declara |
|---------------------|-----------------|
| «el plan X no esta hecho» | Basta nombrarlo: `pacto status` dice si lo esta |
| **cualquier cosa sobre el codigo** | **Con su ancla `archivo:linea`**, comprobada antes de escribirla |

«Con dos menus sin unificar» es del segundo tipo, y por eso habia que
comprobarlo. Un bloqueador que afirma algo del codigo sin ancla es una
suposicion con aspecto de hecho.

### La seccion `## Bloqueadores` de `tasks.md`

(`## Blockers` si el plan se genero sin `--lang es`.)

`pacto status` deriva el estado de un plan leyendo esa seccion **linea a linea**,
y no distingue contenido de andamiaje. La regla, por tanto:

| Situacion | Como se escribe |
|-----------|-----------------|
| No hay bloqueadores | La seccion, **vacia**. Sin tabla y sin «Ninguno registrado» |
| Hay bloqueadores | Una linea `- ` por bloqueador, con lo que bloquea y desde cuando |

Una tabla hace que la cabecera y el separador cuenten como dos bloqueadores, y
un «Ninguno registrado» declara bloqueado un plan que dice justo lo contrario.
El 2026-08-20, 45 de los 73 planes de aquel workspace reportaban `blocked` por
esto: el estado no distinguia un plan detenido de uno que solo tenia la seccion
rellenada con andamiaje. La linea de ejemplo que deja `pacto new` en esa
seccion es andamiaje: se borra.

Y en el **texto de una tarea** no se escribe «bloqueado» ni «bloqueador»:
`pacto status` cuenta como bloqueada cualquier tarea que los contenga, aunque
hablen de otra cosa —«convertir el job en bloqueante», «tests de loop
bloqueado»—. Se dice «impedimento», «detenido», «obligatorio». Otras formas de
la palabra («bloqueo», «bloquear», «bloqueante») no disparan.

`python3 scripts/plans-check.py --check` comprueba las dos cosas.

### Do **not** use as primary deliverable

- **`PLAN_<TOPIC>_<YYYY-MM-DD>.md`** — **legacy** single-file layout. Do not create this for new work unless explicitly migrating an old plan; never treat it as the source of truth when `spec.md` / `design.md` / `tasks.md` exist.
- Avoid duplicating the same long content in a fifth file; optional **`DETAIL_*.md`** (or similar) is only for extra-deep annexes, not a substitute for `spec`/`design`.

### Optional supplementary docs

- `DETAIL_*.md`, `PLAN_OPERATIVO_*.md`, etc. — allowed **alongside** the core four when a long annex is needed; still keep requirements and tasks in `spec.md` / `tasks.md`.

## Content split (how to distribute a “full plan”)

When the user asks for “the plan,” distribute content like this:

1. **README** — 1–2 párrafos + bullet list linking to `spec.md`, `design.md`, `tasks.md`.
2. **spec** — What must be true when done (requirements, AC, out-of-scope). Prefer numbered requirements and testable AC.
3. **design** — How (components, data model, interfaces, defaults). Mermaid here if useful.
4. **tasks** — Ordered execution (phases), checkboxes, pointers to modules/paths.

## Reconocer antes de decidir

Todo plan abre con:

```markdown
- [ ] 1.1 Reconocimiento: correr `python3 scripts/plan-recon.py <slug>` y la
      skill `plan-recon`, y registrar cada hallazgo donde toque —decisión
      corregida, alcance añadido o impedimento— antes de resolver nada.
```

Va **antes** que las decisiones, no después: un plan se escribe desde fuera, y
resolver sus decisiones sin haber mirado el código es decidir a ciegas.

Dos detalles del ejemplo que no son estilo, sino las dos reglas de más abajo
aplicadas —lo dice aquí porque este es el texto que se copia—: **`1.1`, no
`1.0`**, porque `pacto exec --step` no puede apuntar a un número acabado en
`.0`; e **«impedimento», no «bloqueador»**, porque `pacto status` cuenta como
detenida cualquier tarea que contenga esa palabra. Este mismo ejemplo decía
`1.0` y «bloqueador» hasta el 2026-08-28, y de ahí salieron 17 tareas de
reconocimiento inejecutables, que es la razón de que `scripts/plans-check.py`
las busque.

## Estimar al crear, medir al cerrar

Todo plan lleva su estimacion en los metadatos de `tasks.md`, escrita **cuando
se crea**, no despues:

```markdown
- Estimación: 12.5 h
```

Se calcula asi, y el ritmo **no se inventa**: sale de `plan-time.py --ritmo`,
que promedia los planes ya cerrados del proyecto.

```
horas = tareas x ritmo medido x factor / 60
```

El factor sube con cada componente adicional que toca el plan, con la interfaz
de usuario, con los datos o contratos compartidos y con las dependencias
externas. Mientras el proyecto no tenga planes cerrados, el punto de partida es
el ritmo medido donde nacio este harness: **5,0 min por tarea** sobre 71 tareas
de dos planes (2026-08-21). En cuanto haya uno cerrado, manda la cifra propia.

**El colateral NO entra en la estimacion del plan**: se suma aparte, como un
porcentaje sobre el total. Medido en los dos primeros planes cerrados de aquel
proyecto: **25% y 26%** — sorprendentemente estable, que es justo lo que se
espera de algo que es propiedad del repositorio y no del plan.

Pero **no aplica igual a todos**, porque el colateral sale de **tocar codigo que
ya existe**: son los tests que estaban rojos, la migracion que derivo, el fallo
que aparece al mover algo. Un plan que solo escribe archivos nuevos no rompe
nada, y no lo tiene.

| El plan... | Colateral |
|------------|-----------|
| Toca codigo existente en uno o varios componentes | **+26%** |
| Es greenfield: archivos nuevos que no rompen nada | **~0%** |
| Mezcla las dos cosas | El porcentaje, solo sobre la parte que toca lo existente |

Escribirlo en la linea de estimacion evita el error de aplicar el multiplicador
a ciegas y estimar de mas justo en los planes mas baratos.

**Y no confundir las dos dimensiones**, que es facil:

| | Que mide |
|---|---|
| **Factor** | Cuanto tarda cada tarea |
| **Colateral** | Cuanto trabajo imprevisto provoca |

Un plan de documentacion tiene colateral **casi nulo** -archivos nuevos que no
rompen nada- y factor **alto**, porque escribir contenido es lento. Bajarle las
dos por parecer "solo texto" produce una estimacion de un tercio de lo real.

El ritmo medido de 5 min/tarea sale de tareas de decidir y de programar. Una
tarea que es "escribir la guia de onboarding" no dura cinco minutos: dura una
hora. Cuando un plan tenga varias asi, subir el factor hasta que la cuenta
cuadre, y **escribir en la linea por que**.

Y un error que cuesta caro: **no dividir el reloj entre las tareas.** Eso cuenta
las pausas como trabajo e infla la estimacion casi al doble. Paso el 2026-08-20:
12,9 min/tarea de reloj frente a 6,2 reales.

Estimar al crear no es burocracia: es lo unico que convierte el cierre en
informacion. Sin la cifra escrita antes, al terminar solo se sabe cuanto costo,
que no sirve para estimar el siguiente.

`scripts/plan-time.py <slug>` calcula lo real y el desvio, sin que nadie apunte
nada: sale de las horas que `pacto exec` deja al cerrar cada tarea y de las de
`git`. Separa tres cosas, y separarlas es el punto:

| | Que responde |
|---|---|
| Trabajo del plan | ¿Acerte al estimar? |
| **Colateral** | ¿Cuanto cuesta el terreno? Es propiedad del **repositorio**, no del plan |
| Sin actividad | Descanso — o analisis que no dejo rastro |

El colateral va **aparte a proposito**. Disuelto dentro del plan, la siguiente
estimacion lo hereda sin que nadie lo vea; separado, se convierte en el
multiplicador que se aplica a conciencia.

## Simplicidad: KISS, DRY, YAGNI

Todo plan lleva estos tres criterios como **restricción durante**, no solo como
revisión al final. La skill `simplicity-audit` en la fase de cierre encuentra la
sobre-ingeniería ya construida; lo barato es no construirla.

En `tasks.md`, antes de la primera tarea que escribe código:

```markdown
- [ ] N.M Checklist previo a código: alcance limitado a lo que el plan pide
      (YAGNI), solución mínima sin abstracciones anticipadas (KISS), y cero
      duplicación con lo que ya existe (DRY) — comprobado buscándolo, no
      suponiéndolo.
```

El tercero es el que más se incumple: hay planes que reimplementan lo que otro
ya cubre. Buscar antes de escribir cuesta minutos.

## Documentar es parte de construir

**Cada plan documenta lo suyo.** No hay un plan central de documentación que
recoja después lo que los demás hicieron: quien construye una capacidad es
quien sabe explicarla, y quien lo deje para otro escribirá algo genérico.

Y aplica a **todo** plan que añada capacidades. `plans-check.py` lo comprueba.

Eso son dos tareas en todo plan que añada capacidades. Una al principio:

```markdown
- [ ] 1.N Enumerar las capacidades que este plan añade, con los seis campos del
      formato (ver skill `plan-task`). Es la lista contra la que se comprueba el
      cierre; escribirla ahora obliga a saber qué se va a construir.
```

Y otra al cerrar:

```markdown
- [ ] N.M Verificar que cada capacidad de la lista está
      declarada donde se consume: en la documentación del proyecto que lee
      quien la va a usar (`AGENTS.md`, README o `docs/`). La prueba es que un
      agente que no estuvo en el plan pueda explicarlas sin que nadie se lo
      cuente.
```

(`plans-check.py` busca el texto «declarada donde se consume» literal: no lo
partas en dos líneas.)

La lista del principio es lo que hace verificable el cierre. Sin ella, «está todo
documentado» es una opinión. La skill `plan-task` exige además declararlo **al
cerrar cada tarea**, no al final.

## Probar es parte de construir

Documentar tiene sus dos puntas —una lista al principio y su verificación al
cerrar— y **probar solo tenía el final**: `plan-task` pide un `test_ref` verde
para cerrar cada tarea, pero nada obligaba a decidir antes qué había que
demostrar. Así, quien cierra la tarea escribe el test que la pone verde, y
«funciona» acaba significando «pasa el test que me inventé», que es justo lo que
la regla de documentación existe para evitar.

Mismas dos tareas, aplicadas a probar. Una al principio:

```markdown
- [ ] 1.N Enumerar qué hay que demostrar para decir que este plan funciona: por
      cada capacidad, la comprobación que la prueba y a qué nivel. Es la lista
      contra la que se comprueba el cierre.
```

Y otra al cerrar:

```markdown
- [ ] N.M Verificar que cada comprobación de la lista existe y salió verde, con
      su `test_ref`. Una que no se pueda señalar no está hecha.
```

**Una capacidad sin comprobación en esa lista no se construye**: o se le añade
una, o se saca del alcance. Es la decisión que se puede discutir mientras se
escribe el plan y ya no cuando hay que cerrarlo.

Qué nivel es el correcto lo dice lo que se está construyendo, no una regla
fija. Sirve la pregunta: **si esto se rompe, ¿por dónde se enteraría alguien?**
Si la respuesta es «un usuario», la comprobación está demasiado arriba.

## Revisar cada fase

Las puertas automáticas miran la forma; nadie miraba el diseño ni la calidad de
los tests hasta `simplicity-audit`, al final del plan, cuando arreglar cuesta
más. Por eso **toda fase que escribe código termina con su revisión**, como
última tarea de la fase:

```markdown
- [ ] N.M Revisión de la fase: `code-reviewer` y `test-reviewer` sobre el diff
      de la fase; cada hallazgo arreglado, convertido en tarea o descartado
      diciendo por qué.
```

Y la revisión de diseño va **antes**, al empezar cada fase: no lleva tarea
propia porque es parte de la primera — `plan-task` la pide al abrir la fase.

`plans-check.py` exige las dos piezas de probar (la lista de comprobaciones y
la revisión de fase) en los planes que pasan a `current`.

## Diagrams

Use Mermaid in `design.md` (or `spec.md` if purely requirement diagrams). For PDF export, use the `md-to-pdf` skill.

## Bringing an existing plan to contract

Plans written before these conventions, or by another tool, are **not stale in
content** — they just lack the structure `pacto exec` needs. Fix them **one at a
time, when a plan's turn to be executed comes up**, never as a bulk pass.

Ask the tool what a plan has:

```bash
pacto status --root .pacto/plans --repo-root . --format table
```

The task count is the answer. **0 tasks means no `N.M` numbering**, and that is
the blocking condition: `pacto exec` can only target `N.M`, so the plan cannot
be executed at all until `tasks.md` has numbered phase tasks.

What to write, by file:

| Missing | Where it goes |
|---------|---------------|
| problem statement / intent | `spec.md` |
| scenarios (`DADO` / `CUANDO` / `ENTONCES`) | `spec.md` |
| testable acceptance criteria | `spec.md` |
| numbered phase tasks `N.M` | `tasks.md` — the blocking one |
| evidence section | `tasks.md` |
| last-modified metadata (`YYYY-MM-DD`) | `README.md` / `spec.md` |

**`pacto normalize` is not the checker for this layout.** It analyses a *single*
document per plan, so on the four-file layout it reports `missing_core_*` for
sections that do exist — just in a sibling file. Verified 2026-08-19 on a
four-file plan: it reported 6 issues while `pacto status` read its 41 tasks
correctly. Those codes are meaningful for legacy single-file plans; for the
canonical layout, use `pacto status`.

And never run `pacto normalize --write`: it rewrites every plan in scope in one
go and only touches cosmetics (`## Metadatos` → `## Metadata`).

Keep the existing content when upgrading a legacy `PLAN_<TOPIC>_<DATE>.md`: move its requirements into `spec.md` and its phases into `tasks.md` rather than rewriting the plan from scratch.

## Discovery and CLI

- `pacto status --root .pacto/plans --repo-root .` — existing slugs, plus claim verification
- `pacto normalize --root . --format table` — structure compliance (dry-run)
- `python3 scripts/plans-check.py --check` — the harness obligations above

## Notes

- Prefer `pacto new` over manual folder creation.
- Keep plan content in English for code/config references; prose may be in Spanish where the project prefers it.
- Do not maintain a manual inventory of plans in markdown — use `pacto status`.
<!-- harness:managed:end -->
