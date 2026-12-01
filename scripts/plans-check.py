#!/usr/bin/env python3
"""Verifica que todo plan lleva las obligaciones del harness.

Existe porque estar escrito en la skill `create-plan` no garantiza nada: quien
cree un plan sin seguirla, o lo genere con otra herramienta, se las salta y
nadie se entera hasta que el plan se ejecuta sin checklist ni documentacion.

Aplica a todo plan con el layout de cuatro archivos, porque una capacidad es
una capacidad venga de donde venga: quien la use tendra que poder entenderla
igual.

    python3 scripts/plans-check.py           # informa de todo
    python3 scripts/plans-check.py --check   # falla si algun plan incumple
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLANS = ROOT / ".pacto" / "plans"

# Cada obligacion: como se detecta y por que existe.
REQUIRED = [
    ("Estimación:", "estimacion en los metadatos, escrita al crear el plan"),
    ("Reconocimiento:", "tarea de reconocimiento antes de decidir"),
    ("YAGNI", "checklist KISS/DRY/YAGNI antes de escribir codigo"),
    ("Enumerar las capacidades", "enumeracion de capacidades al principio"),
    ("declarada donde se consume", "verificacion de documentacion al cerrar"),
]

# Probar tiene dos piezas que la skill `create-plan` pide: decidir al principio
# que hay que demostrar, y revisar cada fase (diseno, codigo y tests) antes de
# darla por cerrada. Las puertas automaticas miran la forma; estas dos son las
# que miran si el codigo esta bien. Se exigen al plan que pasa a `current`, que
# es cuando se lleva a contrato -uno a uno, sin pasada masiva-.
REQUIRED_IN_CURRENT = [
    ("qué hay que demostrar", "la lista de lo que hay que demostrar (create-plan, «Probar es parte de construir»)"),
    ("Revisión de la fase", "una tarea «Revisión de la fase» por fase que escribe codigo (create-plan, «Revisar cada fase»)"),
]

# Planes que ya estaban en `current` cuando nacio esa exigencia. La lista solo
# puede encoger: un plan sale de ella al anadirle las dos piezas, y ninguno
# nuevo entra, porque el que llega a `current` despues nace con la puerta puesta.
# En un proyecto nuevo esta vacia; solo se rellena al adoptar el harness en un
# proyecto que ya tenia planes en `current`.
CURRENT_DEBT: set[str] = set()

# Acepta [ ] y [x]: una tarea cerrada sigue existiendo. Con solo [ ], un plan
# terminado se reportaba como "sin tareas" y las referencias a tareas ya hechas
# parecian rotas.
TASK = re.compile(r"^\s*-\s*\[[ x]\] (\d+)\.(\d+)", re.M)

# `pacto status` marca una tarea como bloqueada por PALABRA, no por estructura:
# le basta con que su texto contenga "bloqueado" o "bloqueador" (verificado el
# 2026-08-20; "bloqueante", "bloqueo" y "bloquear" no disparan). La tarea de
# reconocimiento decia "...o bloqueador- antes de resolver nada" y dejaba 17
# planes reportando `blocked` para siempre, con lo que el estado dejaba de
# distinguir un plan detenido de uno que solo menciona la palabra.
DISPARA_BLOQUEO = re.compile(r"\bbloquead(?:o|or)\w*\b|\bblock(?:ed|er)\b", re.I)
TAREA_ABIERTA = re.compile(r"^\s*-\s*\[ \] \d+\.\d+.*$", re.M)

# `pacto new --lang es` titula la seccion "Bloqueadores"; en ingles, "Blockers".
SECCION_BLOQUEADORES = re.compile(
    r"^## (?:Bloqueadores|Blockers)\s*\n(.*?)(?=^## |\Z)", re.M | re.S
)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="falla si falta algo")
    args = ap.parse_args()

    problems: list[str] = []
    checked = 0

    for spec in sorted(PLANS.glob("*/*/spec.md")):
        checked += 1
        slug = spec.parent.name
        tasks_file = spec.parent / "tasks.md"
        if not tasks_file.is_file():
            problems.append(f"{slug}: sin tasks.md")
            continue
        body = tasks_file.read_text()

        for needle, why in REQUIRED:
            if needle not in body:
                problems.append(f"{slug}: falta {why}")

        if spec.parent.parent.name == "current" and slug not in CURRENT_DEBT:
            for needle, why in REQUIRED_IN_CURRENT:
                if needle not in body:
                    problems.append(f"{slug}: en ejecucion sin {why}")

        # `pacto exec --step` rechaza los numeros terminados en .0: el 2026-08-20
        # las 17 tareas de reconocimiento se anadieron como 1.0 y ninguna era
        # ejecutable. Se descubrio al intentar cerrar la primera de verdad.
        # Letras a los DOS lados del punto. La version anterior solo miraba
        # despues -cazaba `1.1b` y dejaba pasar `1b.1`-, y el 2026-08-21 se
        # colaron dos fases enteras numeradas asi sin que nada avisara.
        raros = re.findall(
            r"^\s*-\s*\[[ x]\] (\d*[a-z]\w*\.\d+|\d+\.\d*[a-z]\w*) ", body, re.M
        )
        if raros:
            problems.append(
                f"{slug}: numeros de tarea no validos para `pacto exec` -> {', '.join(sorted(set(raros)))}"
            )

        ceros = re.findall(r"^\s*-\s*\[[ x]\] (\d+\.0) ", body, re.M)
        if ceros:
            problems.append(
                f"{slug}: tareas .0 que `pacto exec --step` no puede targetear -> {', '.join(sorted(set(ceros)))}"
            )

        # Referencias cruzadas: "conforme a 2.3" debe apuntar a una tarea que
        # exista. El 2026-08-20 un renumerado masivo dejo 55 referencias
        # apuntando una posicion por delante, en silencio: los numeros seguian
        # existiendo, solo que significaban otra cosa.
        existentes = {f"{a}.{b}" for a, b in TASK.findall(body)}
        for m in re.finditer(
            r"(?:conforme a|segun|según|ver|de|en|con)\s+(\d+\.\d+)\b", body
        ):
            if m.group(1) not in existentes:
                problems.append(f"{slug}: referencia a la tarea {m.group(1)}, que no existe")

        # Una tarea abierta no puede llevar la palabra que dispara el bloqueo.
        for linea in TAREA_ABIERTA.findall(body):
            if DISPARA_BLOQUEO.search(linea):
                num = linea.split("]", 1)[1].strip().split(" ", 1)[0]
                problems.append(
                    f"{slug}: la tarea {num} contiene 'bloqueado/bloqueador' y "
                    f"`pacto status` la cuenta como bloqueada -> reescribela "
                    f"(impedimento, detenido, obligatorio...)"
                )

        # La seccion de bloqueadores: o vacia, o una linea `- ` por bloqueador real.
        # Una tabla hace que pacto lea la cabecera y el separador como dos
        # bloqueadores, y un "Ninguno registrado" declara bloqueado un plan que
        # dice justo lo contrario.
        m_bloq = SECCION_BLOQUEADORES.search(body)
        if m_bloq:
            lineas = [l.strip() for l in m_bloq.group(1).strip().splitlines() if l.strip()]
            malas = [l for l in lineas if not l.startswith("- ")]
            if malas:
                problems.append(
                    f"{slug}: la seccion Bloqueadores debe estar vacia o llevar una "
                    f"linea `- ` por bloqueador; `pacto status` lee cada linea como "
                    f"uno -> sobra {malas[0][:50]!r}"
                )
            # Un bloqueador o nombra el plan del que depende -y entonces
            # `pacto status` puede decir si sigue vivo- o afirma algo del
            # codigo, y entonces necesita su ancla. Sin una de las dos cosas es
            # una suposicion con aspecto de hecho, y nadie vuelve a revisarla.
            for l in lineas:
                if not l.startswith("- "):
                    continue
                nombra_plan = re.search(r"`([a-z0-9]+-[a-z0-9-]+)`", l)
                tiene_ancla = re.search(
                    r"[\w/.-]+\.(py|ts|tsx|js|c|h|cpp|hpp|ino|rs|go|md|yml|yaml|toml|ini|sh|json)(:\d+)?", l
                )
                if not nombra_plan and not tiene_ancla:
                    problems.append(
                        f"{slug}: bloqueador sin plan ni ancla que lo respalde -> {l[:60]!r}. "
                        f"Nombra el plan del que depende, o pon el `archivo:linea` que lo prueba"
                    )

            vacios = [l for l in lineas if re.match(r"- (ninguno|ninguna|sin bloqueador|n/?a|none)\b", l, re.I)]
            if vacios:
                problems.append(
                    f"{slug}: 'Ninguno registrado' bajo Bloqueadores declara el plan "
                    f"bloqueado; para decir que no hay, deja la seccion vacia"
                )

        # Un plan cerrado sin su medicion real pierde la unica informacion que
        # hace mejor la estimacion siguiente. Y depender de acordarse ya fallo
        # dos veces en el proyecto donde nacio este harness.
        if spec.parent.parent.name == "done" and "Real:" not in body:
            problems.append(
                f"{slug}: plan cerrado sin medicion real -> corre "
                f"`python3 scripts/plan-time.py {slug}` y anade el resultado "
                f"junto a la estimacion"
            )

        nums = TASK.findall(body)
        if not nums:
            problems.append(f"{slug}: sin tareas N.M, `pacto exec` no puede apuntar")
        # numeros repetidos rompen `pacto exec --step`
        seen = [f"{a}.{b}" for a, b in nums]
        dupes = sorted({x for x in seen if seen.count(x) > 1})
        if dupes:
            problems.append(f"{slug}: tareas duplicadas -> {', '.join(dupes)}")

    for slug in sorted(CURRENT_DEBT):
        body = (PLANS / "current" / slug / "tasks.md")
        if body.is_file() and all(n in body.read_text() for n, _ in REQUIRED_IN_CURRENT):
            problems.append(f"{slug}: ya tiene las dos piezas de probar -> sacalo de CURRENT_DEBT")

    if not problems:
        print(f"planes: sin problemas ({checked} planes revisados)")
        return 0

    print(f"Planes con problemas ({checked} revisados):\n")
    for p in problems:
        print(f"  {p}")
    print("\nLas obligaciones estan en la skill `create-plan`. Este check existe")
    print("porque una instruccion se puede saltar y nadie se entera.")
    return 1 if args.check else 0


if __name__ == "__main__":
    sys.exit(main())
