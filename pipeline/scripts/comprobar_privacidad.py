#!/usr/bin/env python3
"""comprobar_privacidad.py - Antes de subir nada a GitHub: avisa si hay datos personales o secretos
en los ficheros que Git vigila. Solo lectura. Sale con 1 si encuentra algo.
Uso: python3 pipeline/scripts/comprobar_privacidad.py [--hook]  (--hook lo instala como pre-commit)"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SECRETOS = [(r"github_pat_[A-Za-z0-9_]{20,}", "token de GitHub"), (r"gh[pousr]_[A-Za-z0-9]{30,}", "token de GitHub"),
            (r"sk-[A-Za-z0-9_-]{30,}", "clave de API"), (r"AKIA[0-9A-Z]{16}", "clave de AWS"),
            (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "clave privada"), (r"xox[baprs]-[A-Za-z0-9-]{10,}", "token de Slack")]
PERSONALES = [(r"(?<![\w.])\+?\d{2}[ .]?\d{3}[ .]?\d{3}[ .]?\d{3}(?!\d)", "teléfono"),
              (r"[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com)[A-Za-z0-9.-]+\.[a-z]{2,}", "correo")]
PROHIBIDOS = [r"^datos/", r"^sitio-local/", r"(^|/)\.env$", r"^panel-(radar|linkedin)\.html$", r"copias/"]
ALLOW = {"plantilla/", "README.md", "CHANGELOG.md", "pipeline/scripts/comprobar_privacidad.py", "pipeline/scripts/probar_seguridad.py"}


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout


def main():
    if "--hook" in sys.argv:
        h = ROOT / ".git" / "hooks" / "pre-commit"
        h.write_text("#!/bin/sh\npython3 pipeline/scripts/comprobar_privacidad.py --staged\n")
        h.chmod(0o755)
        print("Instalado en .git/hooks/pre-commit")
        return 0
    ficheros = git("diff", "--cached", "--name-only").split("\n") if "--staged" in sys.argv else git("ls-files").split("\n")
    problemas = []
    for f in filter(None, ficheros):
        if any(re.search(p, f) for p in PROHIBIDOS):
            problemas.append(f"{f}: no debería estar en Git (es de uso personal)")
            continue
        p = ROOT / f
        if not p.is_file() or p.stat().st_size > 2_000_000 or p.suffix.lower() in (".png", ".jpg", ".jpeg", ".pdf", ".zip", ".woff2", ".webp"):
            continue
        t = p.read_text(encoding="utf-8", errors="ignore")
        for rx, nombre in SECRETOS:
            if re.search(rx, t):
                problemas.append(f"{f}: parece contener un {nombre}")
        if not any(f.startswith(a) or f == a for a in ALLOW):
            for rx, nombre in PERSONALES:
                m = re.search(rx, t)
                if m:
                    problemas.append(f"{f}: contiene un {nombre} ({m.group(0)[:3]}…). Revisa si es tuyo y debe ser público")
    for x in problemas:
        print("AVISO:", x)
    print("Privacidad: " + ("revisa los avisos" if problemas else "sin datos personales ni secretos"))
    return 1 if problemas else 0


sys.exit(main())
