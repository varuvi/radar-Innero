#!/usr/bin/env python3
"""
comprobar_textos.py - Comprueba los textos que la persona pega o lee: sin huecos sin rellenar y con sello de revisión.

Falla (código 1) si:
  - algún texto de instalación, tarea programada, skill o documentación deja un hueco de nombre sin rellenar
    («[nombre de pila]», «[tu nombre]», «[mi nombre]», «[su nombre]»): la persona nunca debe rellenar nada a mano;
  - una ficha de tarea programada no tiene «Revisión del texto de la tarea: N» o no tiene prompt;
  - el prompt de la tarea 01 no pide reiniciar el sitio antes de empezar.
Uso: python3 comprobar_textos.py
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent

import cerrar_instalacion as ci  # noqa: E402

HUECO = re.compile(r"\[(?:nombre de pila|(?:tu|mi|su) nombre)\]", re.I)


def ficheros_de_texto():
    fijos = [ROOT / n for n in ("BOOTSTRAP_PROMPT.md", "README.md", "README_EN.md", "CONTRIBUTING.md")]
    return [f for f in fijos if f.is_file()] + sorted((ROOT / "skills").rglob("*.md")) + sorted((ROOT / "pipeline" / "scheduled-tasks").glob("*.md"))


def main():
    fallos = []
    for f in ficheros_de_texto():
        m = HUECO.search(f.read_text(encoding="utf-8"))
        if m:
            fallos.append(f"{f.relative_to(ROOT)}: hueco sin rellenar {m.group(0)}")
    for num in ci.TAREAS:
        texto = ci.ficha(ROOT, num)
        if not ci.revision_actual(texto):
            fallos.append(f"tarea {num}: falta la línea «Revisión del texto de la tarea: N»")
        if not ci.prompt_de(texto).strip():
            fallos.append(f"tarea {num}: no se encuentra el prompt")
    if "arrancar_sitio.py --reiniciar" not in ci.prompt_de(ci.ficha(ROOT, "01")):
        fallos.append("tarea 01: el prompt no reinicia el sitio antes de empezar")
    if fallos:
        print("Textos: hay problemas")
        for x in fallos:
            print("  - " + x)
        return 1
    print("Textos: sin huecos, con revisión y con reinicio en la tarea de noticias")
    return 0


if __name__ == "__main__":
    sys.exit(main())
