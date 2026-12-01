#!/usr/bin/env python3
"""Hook de Claude Code: regenera los adaptadores al tocar un archivo canonico.

Antes esto era una instruccion en prosa ("corre harness-sync tras editar un
canonico") y el olvido se descubria tarde. Un hook lo convierte en una regla
determinista y a coste cero de tokens. (Original de Daniel, muveran.)

Cambio respecto al original: no asume que el proyecto es la carpeta del script.
Sube desde el archivo editado hasta el primer directorio que tenga
`scripts/harness-sync.py` y lo ejecuta alli. Asi el mismo script sirve como hook
de cada proyecto y como hook de la carpeta raiz PERSONAL_CODE_PROJECTS (cuando
la sesion se abre ahi y se edita un proyecto cualquiera).

Lee el JSON del evento por stdin. Si el archivo editado no es canonico o no
pertenece a ningun proyecto con harness, sale en silencio.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

# Solo estos disparan: son las fuentes de las que sale todo lo generado.
CANONICAL = re.compile(r"(^|/)AGENTS\.md$|(^|/)harness/skills/")


def project_root(path: Path) -> Path | None:
    # Un proyecto instalado tiene las dos cosas. La plantilla HARNESS/ tiene el
    # script pero no `harness/`, y asi no se genera nada dentro de ella.
    for parent in path.parents:
        if (parent / "scripts" / "harness-sync.py").is_file() and (parent / "harness").is_dir():
            return parent
    return None


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0  # payload raro: no es motivo para molestar a nadie

    tool_input = event.get("tool_input") or {}
    tool_response = event.get("tool_response") or {}
    raw = tool_response.get("filePath") or tool_input.get("file_path") or ""
    if not raw or not CANONICAL.search(raw.replace("\\", "/")):
        return 0

    root = project_root(Path(raw).resolve())
    if root is None:
        return 0  # p. ej. el AGENTS.md raiz o la plantilla HARNESS/: nada que generar

    run = subprocess.run(
        [sys.executable, str(root / "scripts" / "harness-sync.py")],
        capture_output=True,
        text=True,
        cwd=root,
    )
    summary = (run.stdout or run.stderr).strip().splitlines()
    summary = summary[-1] if summary else "harness-sync sin salida"

    # Solo se avisa cuando de verdad se escribio algo.
    if run.returncode != 0:
        print(json.dumps({"systemMessage": f"harness-sync ({root.name}) fallo: {summary}"}))
    elif not summary.startswith("harness-sync: 0 escritos"):
        print(json.dumps({"systemMessage": f"{root.name}: {summary}"}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
