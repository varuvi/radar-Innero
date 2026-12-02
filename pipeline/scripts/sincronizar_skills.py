#!/usr/bin/env python3
"""sincronizar_skills.py — Copia tus datos a las references de las skills que los citan.

Lo usa el arranque tras rellenar tus datos desde la plantilla, y vale para dejarlo al día
en cualquier momento: informe activo, identidad, voz, logros, pendientes y criterios de noticias.
Uso: python3 pipeline/scripts/sincronizar_skills.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import radar_common as rc  # noqa: E402

if __name__ == "__main__":
    rc.sincronizar_skills(rc.find_root())
