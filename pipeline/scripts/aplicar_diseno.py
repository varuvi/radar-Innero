#!/usr/bin/env python3
"""
aplicar_diseno.py — Regenera los paneles con el diseño de la carpeta diseno/.
Úsalo después de editar a mano diseno/diseno.json o los ficheros de diseno/fuentes e imagenes.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent


def aplicar(raiz=ROOT):
    import build_panel_radar
    import build_panel_linkedin
    raiz = Path(raiz)
    (raiz / "panel-radar.html").write_text(build_panel_radar.build(), encoding="utf-8")
    (raiz / "panel-linkedin.html").write_text(build_panel_linkedin.build(raiz, vacio=False), encoding="utf-8")
    (raiz / "plantilla" / "panel-linkedin.html").write_text(build_panel_linkedin.build(raiz, vacio=True), encoding="utf-8")
    import construir_sitio
    construir_sitio.construir(raiz)
    construir_sitio.construir(raiz, vacio=True)
    print("Paneles y sitio regenerados con el diseño de diseno/.")


if __name__ == "__main__":
    aplicar()
