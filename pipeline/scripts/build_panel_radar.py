#!/usr/bin/env python3
"""
build_panel_radar.py — Genera panel-radar.html (el sitio local) desde panel-radar.template.html
con el diseño de la carpeta diseno/ y el nombre de datos/00-ajustes/ajustes.md.

Uso: python3 build_panel_radar.py [salida.html] [--token TOKEN]
El token solo lo usa servidor_config.py al servir la página en 127.0.0.1.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import radar_common as rc  # noqa: E402
import radar_diseno as dis  # noqa: E402
import radar_informe as inf  # noqa: E402
import radar_panel_datos as panel  # noqa: E402

ROOT = HERE.parent.parent


def js_json(obj):
    return (json.dumps(obj, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e")
            .replace("&", "\\u0026").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def build(token=""):
    tpl = (HERE / "panel-radar.template.html").read_text(encoding="utf-8")
    d = dis.cargar()
    try:
        nombre = rc.safe_name(rc.read_nombre(ROOT)) or "Valen"
    except Exception:
        nombre = "Valen"
    meta = d["meta"]
    info = {"nombre": meta["nombre"] or "Innero", "origen_url": meta["origen_url"],
            "colores": [d["colores"][k] for k in ("fondo_profundo", "fondo", "acento", "claro", "pagina", "aviso")]}
    token = re.sub(r"[^A-Za-z0-9_-]", "", token)[:80]
    # Los valores van como literal JS ya escapado; se insertan en una sola pasada junto con el diseño.
    html = dis.aplicar_plantilla(tpl, d)
    subs = {"__NOMBRE_JS__": js_json(nombre), "__DISENO_JSON__": js_json(info),
            "__INFORME_ESTADO__": inf.estado(ROOT)["quien"], "__TOKEN__": token,
            "__VERSION__": rc.read_version(ROOT)}
    subs.update(panel.tokens(ROOT))
    return re.sub("|".join(map(re.escape, subs)), lambda m: subs[m.group(0)], html)


def main():
    args = sys.argv[1:]
    token = ""
    if "--token" in args:
        i = args.index("--token"); token = args[i + 1]; del args[i:i + 2]
    out = Path(args[0]) if args else ROOT / "panel-radar.html"
    html = build(token)
    out.write_text(html, encoding="utf-8")
    print(f"OK: {len(html)//1024} KB -> {out}")


if __name__ == "__main__":
    main()
