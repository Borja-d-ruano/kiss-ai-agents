#!/usr/bin/env python3
"""Reconoce el terreno de un plan antes de empezarlo.

Existe por una tasa medida: el 2026-08-19, en el proyecto donde nacio este
harness, sondeando en una sesion donde apenas se toco codigo de produccion,
aparecieron nueve problemas reales -un smoke test que daba verde probando otro
entorno, un healthcheck que destruia un entorno compartido, un proceso huerfano
con seis meses de reinicios-. Descubrir eso al abrir un plan cuesta una hora;
descubrirlo a mitad de ejecucion cuesta dias.

Esto mide lo que es mecanico. Lo que necesita criterio -leer el codigo y decir
"esto va a sorprender"- lo hace la skill `plan-recon` con los subagentes.

    python3 scripts/plan-recon.py <slug>
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLANS = ROOT / ".pacto" / "plans"

OVERSIZED = 1500          # lineas a partir de las cuales un archivo es un riesgo
CODE = (".py", ".ts", ".tsx", ".js", ".jsx", ".c", ".h", ".cpp", ".hpp",
        ".ino", ".rs", ".go")

# Lo que nunca es codigo del proyecto: dependencias, salidas de build, entornos.
NOISE = {"node_modules", "migrations", ".venv", "venv", "dist", "build",
         "staticfiles", ".git", ".pio", "__pycache__"}

# Senales de que el plan toca algo que exige un subagente concreto.
SIGNALS = {
    "code-explorer": (
        r"\b(implementar|refactor|runtime|servicio|m[oó]dulo|firmware)\b",
        "toca codigo existente: conviene saber que hay antes de escribir",
    ),
}


def find_plan(slug: str) -> Path | None:
    for p in PLANS.glob(f"*/{slug}"):
        if p.is_dir():
            return p
    return None


def plan_text(d: Path) -> str:
    out = []
    for name in ("spec.md", "design.md", "tasks.md", "README.md"):
        f = d / name
        if f.is_file():
            out.append(f.read_text())
    return "\n".join(out)


def project_zones() -> list[str]:
    """Carpetas de primer nivel del proyecto: las zonas que un plan puede tocar."""
    return sorted(
        p.name for p in ROOT.iterdir()
        if p.is_dir() and not p.name.startswith(".") and p.name not in NOISE
    )


def touched_zones(text: str) -> list[str]:
    return [s for s in project_zones() if re.search(rf"\b{re.escape(s)}\b", text)]


def oversized_in(zone: str) -> list[tuple[str, int]]:
    found = []
    base = ROOT / zone
    if not base.is_dir():
        return found
    for f in base.rglob("*"):
        if f.suffix not in CODE or not f.is_file():
            continue
        if NOISE & set(f.parts):
            continue
        try:
            n = sum(1 for _ in f.open("rb"))
        except OSError:
            continue
        if n >= OVERSIZED:
            found.append((str(f.relative_to(ROOT)), n))
    return sorted(found, key=lambda x: -x[1])


def debt_count(zone: str) -> int:
    try:
        r = subprocess.run(
            # Excluir dependencias explicitamente: el grep del shell interactivo
            # puede estar shimeado y respetar los ignore, el de un subproceso es
            # el real y no. Sin esto, una zona reporto 1316 archivos con deuda,
            # de los que 1265 eran del .venv.
            ["grep", "-rIl", "-E", "TODO|FIXME|HACK|XXX|deprecated|legacy",
             *(f"--exclude-dir={d}" for d in sorted(NOISE)),
             str(ROOT / zone)],
            capture_output=True, text=True, timeout=60,
        )
        return len([x for x in r.stdout.split("\n") if x])
    except Exception:
        return -1


def live_blockers(d: Path) -> list[str]:
    """Bloqueadores declarados, y si el plan que nombran ya esta en `done`.

    La seccion lleva una linea `- ` por bloqueador (skill `create-plan`); con
    `pacto new --lang es` se titula "Bloqueadores", en ingles "Blockers".
    """
    t = (d / "tasks.md").read_text() if (d / "tasks.md").is_file() else ""
    sec = re.search(r"^## (?:Bloqueadores|Blockers)\s*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    if not sec:
        return []
    out = []
    for line in sec.group(1).split("\n"):
        line = line.strip()
        if not line.startswith("- "):
            continue
        cell = line[2:].strip()
        if not cell or re.match(r"(ninguno|ninguna|none)\b", cell, re.I):
            continue
        refs = re.findall(r"`([a-z0-9-]+)`", cell)
        estado = "sin resolver"
        for r in refs:
            p = find_plan(r)
            if p and p.parent.name == "done":
                estado = f"`{r}` ya esta en done — revisar si sigue bloqueando"
        out.append(f"{cell[:88]}  [{estado}]")
    return out


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print("uso: python3 scripts/plan-recon.py <slug>", file=sys.stderr)
        return 2
    slug = sys.argv[1]
    d = find_plan(slug)
    if not d:
        print(f"no encuentro el plan `{slug}` en .pacto/plans", file=sys.stderr)
        return 2

    text = plan_text(d)
    print(f"Reconocimiento — {slug}  (estado: {d.parent.name})\n")

    zones = touched_zones(text)
    print("Zonas del proyecto que menciona")
    if not zones:
        print("  ninguna: el plan no nombra carpetas del proyecto, puede ser solo de documentacion")
    for s in zones:
        big = oversized_in(s)
        debt = debt_count(s)
        print(f"  {s}")
        print(f"      archivos con deuda declarada: {debt if debt >= 0 else '?'}")
        if big:
            print(f"      archivos grandes ({len(big)}), leer por rangos, nunca enteros:")
            for path, n in big[:4]:
                print(f"        {n:>5} lineas  {path}")
        tests = [p for p in (ROOT / s).rglob("test*") if p.is_dir()][:1]
        print(f"      tests: {'si, ' + str(tests[0].relative_to(ROOT)) if tests else 'NO ENCONTRADOS — la fase de verificacion sera escribirlos'}")

    print("\nSubagentes que este plan pide")
    any_sig = False
    for agent, (pat, why) in SIGNALS.items():
        if re.search(pat, text, re.I):
            any_sig = True
            print(f"  {agent:<16} {why}")
    if not any_sig:
        print("  ninguno detectado")

    blk = live_blockers(d)
    print("\nBloqueadores declarados")
    if not blk:
        print("  ninguno")
    for b in blk:
        print(f"  {b}")

    print("\nAntes de decidir nada:")
    print("  comprobar el entorno con los comandos de la seccion «Comandos» del")
    print("  AGENTS.md del proyecto (tests incluidos): que arranca y que los tests corren")
    print("\nLo que este script no ve: acoplamientos que nadie documento. Para eso")
    print("hace falta leer, y para eso esta la skill `plan-recon`.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
