#!/usr/bin/env python3
"""
build_panel_linkedin.py — Genera panel-linkedin.html (Pool de noticias + Calendario) con el diseño de la carpeta diseno/ (por defecto, Innero).

Adaptado de build_artifact_html.py del repo linkedin-pipeline (Alfonso Sainz de Baranda · Growth4U, MIT).
En lugar de un artifact de Cowork, produce un HTML local autónomo (tipografías e imágenes incrustadas, sin internet).
El panel también lee y escribe tu carpeta directamente (Chrome/Edge: «Abrir carpeta del plugin»), así que
no hace falta regenerarlo cada día: ábrelo, elige la carpeta y carga el último batch y los borradores.

Uso:
  python3 build_panel_linkedin.py [salida.html] [--vacio]
Por defecto escribe <raiz>/panel-linkedin.html con los datos actuales de datos/06-linkedin/. Con --vacio
genera la versión genérica (sin datos personales), la que se publica en GitHub.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import radar_common as rc  # noqa: E402
import radar_diseno as dis  # noqa: E402

ROOT = HERE.parent.parent


def js_json(obj):
    """JSON seguro para incrustar dentro de <script>: escapa < > & y los separadores de línea Unicode,
    así un texto con </script> o <!-- (noticias de la web) no puede cerrar el script ni inyectar código."""
    return (json.dumps(obj, ensure_ascii=False)
            .replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def build(root, vacio=False, token=None):
    # Diseño (colores, tipografías, imágenes) de la carpeta diseno/, antes de insertar datos o noticias.
    tpl = dis.aplicar_plantilla((HERE / "panel-linkedin.template.html").read_text(encoding="utf-8"), dis.cargar())
    js = (HERE / "panel-linkedin.panel.js.txt").read_text(encoding="utf-8")
    if vacio:
        news, drafts, nombre = {}, [], "Valen"
        cfg = json.loads((ROOT / "pipeline" / "sample-data" / "sectores.json.example").read_text(encoding="utf-8")) if (ROOT / "pipeline" / "sample-data" / "sectores.json.example").is_file() else {"sectores": []}
    else:
        news = rc.load_news(root)
        drafts = [{k: v for k, v in d.items() if k != "_path"} for d in rc.load_drafts(root)]
        nombre = rc.safe_name(rc.read_nombre(root)) or "Valen"
        cfg = rc.load_sectors(root) or {"sectores": []}
    # Sustitución en una sola pasada: el contenido insertado nunca se vuelve a analizar como marcador.
    js = js.replace('"__NOMBRE__"', js_json(nombre)).replace('"__RADAR_TOKEN__"', js_json(token or ""))
    subs = {
        "__PANEL_JS__": js,
        "__NOMBRE__": nombre,
        "__TITULO__": "Radar " + nombre,
        "__SECTORS__": js_json(cfg.get("sectores", [])),
        "__CONFIG__": js_json(cfg),
        "__NEWS__": js_json(news),
        "__DRAFTS__": js_json(drafts),
    }
    html = re.sub("|".join(map(re.escape, subs)), lambda m: subs[m.group(0)], tpl)
    return html


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    vacio = "--vacio" in sys.argv
    root = rc.find_root() if not vacio else ROOT
    out = Path(args[0]) if args else Path(root) / "panel-linkedin.html"
    html = build(root, vacio)
    out.write_text(html, encoding="utf-8")
    print(f"OK: {len(html)//1024} KB -> {out}")


if __name__ == "__main__":
    main()
