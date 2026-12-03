#!/usr/bin/env python3
"""
construir_sitio.py — Genera el sitio del plugin en sitio-local/ (tuyo) y sitio/ (genérico) (cuatro páginas con el diseño de diseno/):

  index.html          inicio: estado de tu radar y accesos
  configuracion.html  configuración (nombre, informe, voz, sectores, diseño); genera ajustes.md
  noticias.html       panel de noticias y calendario (el panel de LinkedIn)
  pipeline.html       el pipeline: etapas, borradores por estado, próximas publicaciones, tareas programadas

Cada página es un único fichero HTML autónomo (sin servidor, sin red, sin dependencias). Con
`servidor_config.py` las mismas páginas se sirven en http://127.0.0.1:8765/ y además pueden guardar.

Uso: python3 construir_sitio.py [--vacio]
  sin opciones   tu sitio con tus datos, en sitio-local/ (no se sube a GitHub)
  --vacio        la versión genérica, sin datos personales, en sitio/ (la que se publica)
Se ejecuta solo al instalar, al cambiar el diseño o al ejecutar build_panel_linkedin.py. Solo biblioteca estándar.
"""
import html
import json
import re
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import radar_common as rc  # noqa: E402
import radar_diseno as dis  # noqa: E402

ROOT = HERE.parent.parent
TPL = HERE / "sitio"
PAGINAS = ("index", "configuracion", "noticias", "pipeline")


def _icono():
    """Icono de pestaña como imagen incrustada (los sitios no cargan nada externo)."""
    import base64
    f = TPL / "favicon.png"
    d = base64.b64encode(f.read_bytes()).decode() if f.is_file() else ""
    return f'<link rel="icon" type="image/png" href="data:image/png;base64,{d}">' if d else ""


def con_icono(h):
    if 'rel="icon"' in h:
        return h
    return h.replace("</head>", _icono() + "</head>", 1) if "</head>" in h else h


def e(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def _css(d, fuentes):
    css = (TPL / "base.css").read_text(encoding="utf-8")
    css = dis.aplicar_colores(css, d)
    if fuentes:
        d = dict(d, fuentes=[f for f in d["fuentes"] if f["peso"] in (300, 400, 500, 600)])
        css = dis.fonts_css(d) + "\n" + css
    css = css.replace('"Manrope"', '"%s"' % d["tipografias"]["texto"]).replace('"Outfit"', '"%s"' % d["tipografias"]["titulos"])
    return css


def _nav(version, activa, nombre=""):
    n = (TPL / "nav.html").read_text(encoding="utf-8").replace("__VERSION_LABEL__", e(version)).replace("__NOMBRE_NAV__", e(nombre))
    return n.replace(f'data-p="{activa}"', f'data-p="{activa}" class="on" aria-current="page"')


def _sub(texto, subs):
    return re.sub("|".join(map(re.escape, subs)), lambda m: subs[m.group(0)], texto)


def _nombre(root, vacio):
    return "" if vacio else (rc.safe_name(rc.read_nombre(root)) or "")


def configuracion(root, fuentes=False, token=None, vacio=False):
    d = dis.cargar()
    version = rc.read_version(root)
    t = (TPL / "configuracion.tpl.html").read_text(encoding="utf-8")
    meta = f'<meta name="radar-token" content="{e(token)}">' if token else ""
    subs = {"__CSS__": _css(d, fuentes), "__NAV__": _nav(version, "configuracion", _nombre(root, vacio)), "__VERSION__": version}
    t = _sub(t, subs)
    if meta:
        t = t.replace("<title>", meta + "<title>", 1)
    return t


def _estado(root, vacio):
    if vacio:
        ej = ROOT / "pipeline" / "sample-data" / "sectores.json.example"
        cfg = json.loads(ej.read_text(encoding="utf-8")) if ej.is_file() else {}
    else:
        cfg = rc.load_sectors(root) or {}
    news = {} if vacio else rc.load_news(root)
    drafts = [] if vacio else rc.load_drafts(root)
    return cfg, news, drafts


def index(root, vacio=False, fuentes=True):
    d = dis.cargar()
    version = rc.read_version(root)
    cfg, news, drafts = _estado(root, vacio)
    nombre = "" if vacio else rc.safe_name(rc.read_nombre(root))
    sect = cfg.get("sectores", []) if isinstance(cfg.get("sectores"), list) else []
    n_news = sum(len(v.get("items", [])) for k, v in news.items() if k != "_meta" and isinstance(v, dict) and isinstance(v.get("items"), list))
    meta = news.get("_meta", {}) if isinstance(news.get("_meta"), dict) else {}
    gen = e(str(meta.get("generatedAt", ""))[:16].replace("T", " ")) or "sin batch todavía"
    tarjetas = [
        ("configuracion.html", "⚙️", "Configuración", "Tu nombre, tu informe, tu voz, tus sectores y tu diseño. Todo lo que el asistente necesita saber de ti."),
        ("noticias.html", "📰", "Noticias", f"{n_news} noticias en {len(sect)} sectores. Elige por número las que quieras convertir en post."),
        ("pipeline.html", "🔄", "Pipeline", f"{len(drafts)} borradores. De la noticia al post, con tus dos paradas: elegir y aprobar."),
    ]
    cards = "".join(f'<a class="hub" href="{u}"><span class="ic">{i}</span><h2>{e(h)}</h2><p>{e(p)}</p><span class="go">Abrir →</span></a>' for u, i, h, p in tarjetas)
    sec = "".join(f'<span class="chip on" style="background:{e(s.get("color", "#46c368"))};border-color:{e(s.get("color", "#46c368"))}">{e(s.get("label", ""))} · {e(s.get("noticias", cfg.get("noticias_por_sector", 5)))}</span>' for s in sect if isinstance(s, dict)) or '<span class="hint">Aún sin sectores: configúralos en Configuración.</span>'
    t = (TPL / "index.tpl.html").read_text(encoding="utf-8")
    subs = {"__CSS__": _css(d, fuentes) + "\n" + (TPL / "hub.css").read_text(encoding="utf-8"), "__NAV__": _nav(version, "index", _nombre(root, vacio)), "__VERSION__": version,
            "__NOMBRE__": e(nombre), "__CARDS__": cards, "__SECTORES__": sec, "__GEN__": gen}
    return _sub(t, subs)


DIAS = {"Lunes": 0, "Martes": 1, "Miércoles": 2, "Jueves": 3, "Viernes": 4, "Sábado": 5, "Domingo": 6}
ESTADOS = [("borrador", "Borrador"), ("aprobado", "Aprobado"), ("programado", "Programado"), ("publicado", "Publicado")]


def _estado_borrador(x):
    """Estado visible del borrador: sale de sus marcas reales (published / programado / approved), no de un campo status que no existe."""
    if x.get("published"):
        return "publicado"
    if str(x.get("status", "")).lower() == "programado" or x.get("linkedinScheduled"):
        return "programado"
    if x.get("approved"):
        return "aprobado"
    return "borrador"


def pipeline(root, vacio=False, fuentes=True):
    d = dis.cargar()
    version = rc.read_version(root)
    cfg, news, drafts = _estado(root, vacio)
    cont = {k: 0 for k, _ in ESTADOS}
    filas = []
    for x in drafts:
        st = _estado_borrador(x)
        cont[st] += 1
        filas.append((str(x.get("date", "")), str(x.get("time", "")), x, st))
    filas.sort(key=lambda r: (r[0] or "9999", r[1]))
    tabla = "".join(f'<tr><td>{e(f)}</td><td>{e(h)}</td><td>{e(x.get("title", ""))}</td><td><span class="est est-{st}">{e(dict(ESTADOS)[st])}</span></td></tr>' for f, h, x, st in filas[:60]) \
        or '<tr><td colspan="4" class="hint">Aún no hay borradores. Elige noticias en el panel y pide al asistente que las redacte.</td></tr>'
    caja = "".join(f'<div class="cnt"><b>{cont[k]}</b><small>{n}</small></div>' for k, n in ESTADOS)
    cad = cfg.get("cadencia", []) if isinstance(cfg.get("cadencia"), list) else []
    cadh = "".join(f'<li><b>{e(c.get("dia", ""))}</b> {e(c.get("hora", ""))} <small>{e(c.get("formato", ""))}</small></li>' for c in cad if isinstance(c, dict)) or '<li class="hint">Sin cadencia definida. Se fija en Configuración.</li>'
    sect = cfg.get("sectores", []) if isinstance(cfg.get("sectores"), list) else []
    tot = sum(int(s.get("noticias", cfg.get("noticias_por_sector", 5)) or 0) for s in sect if isinstance(s, dict))
    pasos = [("📰", "1 · Cada mañana", "Batch de noticias", f"Busca noticias frescas en tus {len(sect)} sectores ({tot} al día) y propone un ángulo con tu voz.", False),
             ("👆", "2 · Tú eliges", "Elige 1 a 3", "Marcas los números en el panel. Sin tu elección no se redacta nada.", True),
             ("✍️", "3 · Borrador", "Post y carrusel", "4 preguntas por noticia y un borrador con tu voz.", False),
             ("✅", "4 · Tu visto bueno", "Apruebas", "Ajustas fecha y hora y pulsas Aprobar. Sin aprobar, nada sale.", True),
             ("🚀", "5 · Publicación", "Programa y aprende", "Se programa en LinkedIn o Metricool con su fecha y hora. El resultado mejora tus criterios.", False)]
    ph = "".join(f'<div class="st{" stop" if s else ""}"><span class="ic">{i}</span><small>{e(a)}</small><b>{e(b)}</b><p>{e(c)}</p></div>' for i, a, b, c, s in pasos)
    tareas = [("Batch diario", "pipeline/scheduled-tasks/01-batch-diario.md", "Cada día a las 07:08 (Madrid). Busca noticias en todos tus sectores."),
              ("Publicar aprobados", "pipeline/scheduled-tasks/02-publicar-aprobados.md", "Solo programa lo que tú has aprobado.")]
    th = "".join(f'<li><b>{e(a)}</b><br><small>{e(c)}</small><br><code>{e(b)}</code></li>' for a, b, c in tareas)
    t = (TPL / "pipeline.tpl.html").read_text(encoding="utf-8")
    subs = {"__CSS__": _css(d, fuentes) + "\n" + (TPL / "hub.css").read_text(encoding="utf-8"), "__NAV__": _nav(version, "pipeline", _nombre(root, vacio)), "__VERSION__": version,
            "__PASOS__": ph, "__CONTADORES__": caja, "__TABLA__": tabla, "__CADENCIA__": cadh, "__TAREAS__": th}
    return _sub(t, subs)


def noticias(root, vacio=False, token=None):
    import build_panel_linkedin as bp
    h = bp.build(root, vacio, token)
    version = rc.read_version(root)
    d = dis.cargar()
    css = "<style>" + _css(d, False).split("/* panel */")[0] + "</style>"
    extra = "<style>body{padding-top:0}.site{position:sticky;top:0;z-index:50}</style>"
    nav = _nav(version, "noticias", _nombre(root, vacio))
    return re.sub(r"<body([^>]*)>", lambda m: "<body" + m.group(1) + ">" + extra + _solo_nav_css() + nav, h, count=1)


def _solo_nav_css():
    css = (TPL / "base.css").read_text(encoding="utf-8")
    m = re.findall(r"\.site[^{]*\{[^}]*\}", css)
    return "<style>" + "".join(m) + "</style>"


def construir(root=ROOT, vacio=False, destino=None):
    root = Path(root)
    out = Path(destino) if destino else root / ("sitio" if vacio else "sitio-local")
    out.mkdir(exist_ok=True)
    paginas = {"index.html": con_icono(index(root, vacio)), "configuracion.html": con_icono(configuracion(root, vacio=vacio)), "pipeline.html": con_icono(pipeline(root, vacio)), "noticias.html": con_icono(noticias(root, vacio))}
    for n, h in paginas.items():
        (out / n).write_text(h, encoding="utf-8")
    return {n: len(h) // 1024 for n, h in paginas.items()}


def main():
    vacio = "--vacio" in sys.argv
    r = construir(ROOT if vacio else rc.find_root(), vacio)
    print(("Sitio genérico en sitio/: " if vacio else "Tu sitio en sitio-local/: ") + ", ".join(f"{n} ({k} KB)" for n, k in r.items()))


if __name__ == "__main__":
    main()
