#!/usr/bin/env python3
"""
radar_informe.py — Qué informe de Innero Impacto usa el plugin.

  datos/05-fuentes/informe-innero-impacto.md   el de la persona que instala (si lo ha cargado)
  defecto/informe-innero-impacto.md            el informe por defecto (de ejemplo)

Si el de la persona está vacío (plantilla) se usa el de por defecto. Las skills leen
`references/informe-innero-impacto.md`: esta utilidad copia ahí el informe activo. Si es el de por defecto,
la copia empieza con una línea de aviso que las skills enseñan a la persona.
Solo biblioteca estándar.
"""
import re
from pathlib import Path

AVISO = "> INFORME POR DEFECTO (la copia que incluye el plugin). Si no es tu informe, carga el tuyo desde el panel (Informe) o con configurar_informe.py.\n\n"
PLACEHOLDER = "[por completar con tu informe]"
MAX_BYTES = 400_000


def _rutas(root):
    root = Path(root)
    return root / "datos" / "05-fuentes" / "informe-innero-impacto.md", root / "defecto" / "informe-innero-impacto.md"


def _es_plantilla(p):
    if not p.is_file():
        return True
    t = p.read_text(encoding="utf-8", errors="replace")
    return PLACEHOLDER in t or len(t.strip()) < 400


def estado(root):
    propio, defecto = _rutas(root)
    if not _es_plantilla(propio):
        return {"quien": "propio", "ruta": propio}
    if defecto.is_file():
        return {"quien": "defecto", "ruta": defecto}
    return {"quien": "ninguno", "ruta": None}


def sincronizar(root):
    """Copia el informe activo a references/ de cada skill. Devuelve (quien, nº de copias)."""
    root = Path(root)
    est = estado(root)
    if est["ruta"] is None:
        return "ninguno", 0
    texto = est["ruta"].read_text(encoding="utf-8", errors="replace")
    if est["quien"] == "defecto":
        texto = AVISO + texto
    import radar_common as rc
    n = 0
    for sk in rc.skills_que_mencionan(root, "informe-innero-impacto.md"):
        ref = sk / "references" / "informe-innero-impacto.md"
        ref.parent.mkdir(parents=True, exist_ok=True)
        ref.write_text(texto, encoding="utf-8")
        n += 1
    return est["quien"], n


def instalar(root, texto):
    """Guarda el informe de la persona (texto Markdown) y sincroniza las skills."""
    if not isinstance(texto, str):
        raise ValueError("El informe debe ser texto.")
    texto = texto.replace("\r\n", "\n").replace("\x00", "")
    if len(texto.encode("utf-8")) > MAX_BYTES:
        raise ValueError("El informe es demasiado grande (máximo 400 KB).")
    if len(texto.strip()) < 200:
        raise ValueError("El informe parece vacío o demasiado corto.")
    propio, _ = _rutas(root)
    propio.parent.mkdir(parents=True, exist_ok=True)
    propio.write_text(texto.strip() + "\n", encoding="utf-8")
    return sincronizar(root)


def restaurar_defecto(root):
    propio, _ = _rutas(root)
    propio.parent.mkdir(parents=True, exist_ok=True)
    propio.write_text("# Informe de Innero Impacto (fuente)\n\nPega aquí tu informe final de Innero Impacto convertido a Markdown. "
                      "Es la fuente de verdad del plugin: se cita, no se edita.\n\n" + PLACEHOLDER + "\n", encoding="utf-8")
    return sincronizar(root)
