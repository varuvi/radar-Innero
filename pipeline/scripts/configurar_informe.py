#!/usr/bin/env python3
"""
configurar_informe.py — Elige el informe de Innero Impacto del plugin.

Uso:
  python3 configurar_informe.py                 # solo sincroniza: copia el informe activo a las skills
  python3 configurar_informe.py mi-informe.md   # usa TU informe (Markdown)
  python3 configurar_informe.py --defecto       # vuelve al informe por defecto
  python3 configurar_informe.py --estado        # dice cuál se usa
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import radar_informe as inf  # noqa: E402

ROOT = HERE.parent.parent


def main():
    a = sys.argv[1:]
    if a and a[0] == "--estado":
        print(inf.estado(ROOT)["quien"]); return
    if a and a[0] == "--defecto":
        q, n = inf.restaurar_defecto(ROOT)
    elif a:
        p = Path(a[0])
        if not p.is_file() or p.suffix.lower() not in (".md", ".txt"):
            sys.exit("Pasa un fichero .md o .txt con tu informe en Markdown.")
        q, n = inf.instalar(ROOT, p.read_text(encoding="utf-8", errors="replace"))
    else:
        q, n = inf.sincronizar(ROOT)
    print(f"Informe activo: {q}. Copiado a {n} skills.")


if __name__ == "__main__":
    main()
