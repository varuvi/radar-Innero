#!/usr/bin/env python3
"""
radar_diseno.py — Lee y aplica el sistema de diseño del plugin radar-Innero.

El diseño vive FUERA del núcleo del plugin, en la carpeta `diseno/`:
  diseno/diseno.json   paleta, tipografías, qué fichero es cada imagen y de dónde viene
  diseno/fuentes/      tipografías (.ttf .otf .woff .woff2)
  diseno/imagenes/     logotipo, imágenes e iconos (png, jpg, webp, gif; nunca svg)

Puedes editarla a mano y volver a generar los paneles con `python3 pipeline/scripts/aplicar_diseno.py`,
o cambiarla desde el sitio de configuración pegando la URL de un sitio público.
Todo lo que se lee de diseno.json se valida: colores, nombres de tipografía y rutas de fichero.
Solo biblioteca estándar (Pillow opcional, para el carrusel).
"""
import base64
import colorsys
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DISENO = ROOT / "diseno"

# Paleta por defecto (Innero). Las claves son las de diseno.json -> colores.
DEFECTO = {
    "fondo_profundo": "#07170b",
    "fondo": "#0e2b15",
    "acento": "#46c368",
    "claro": "#a1dfb3",
    "pagina": "#eaf6ee",
    "borde": "#cfe6d6",
    "texto_suave": "#587a63",
    "aviso": "#ffab30",
    "tinta": "#101010",
}
CLAVES_COLOR = tuple(DEFECTO)
IMAGENES = ("logo", "hero", "dial", "hoja", "icono_radar", "icono_id", "icono_cert", "icono_avatar", "icono_grupo")
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
FAMILIA_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _-]{0,39}$")
ARCHIVO_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,80}\.(ttf|otf|woff2?|png|jpe?g|webp|gif)$")
MIME = {"ttf": "font/ttf", "otf": "font/otf", "woff": "font/woff", "woff2": "font/woff2",
        "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp", "gif": "image/gif"}
PIXEL = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"
TAMANO_DEFECTO = 16  # px, tamaño base del texto (14 a 20)
# Formatos visuales predefinidos del carrusel de LinkedIn (los dibuja render_carousel.py).
FORMATO_DEFECTO = "oscuro"
FORMATOS_CARRUSEL = ("oscuro", "claro", "cinta", "contraste", "acento", "minimal")
FUENTE_RESPALDO = {"titulos": ("Outfit", [200, 300, 500]), "texto": ("Manrope", [400, 600, 800])}

# Colores por defecto que aparecen en las plantillas y a qué clave se asignan.
MAPA_HEX = {
    "#07170b": "fondo_profundo", "#0e2b15": "fondo", "#46c368": "acento", "#a1dfb3": "claro",
    "#eaf6ee": "pagina", "#cfe6d6": "borde", "#587a63": "texto_suave", "#ffab30": "aviso", "#101010": "tinta",
}
MAPA_RGB = {"7,23,11": "fondo_profundo", "14,43,21": "fondo", "70,195,104": "acento", "161,223,179": "claro",
            "255,171,48": "aviso"}


def _hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _rgb_hex(r, g, b):
    return "#%02x%02x%02x" % (max(0, min(255, round(r))), max(0, min(255, round(g))), max(0, min(255, round(b))))


def cargar():
    """Devuelve el diseño validado. Si falta algo o es inválido, usa el valor por defecto (nunca falla)."""
    d = {}
    try:
        d = json.loads((DISENO / "diseno.json").read_text(encoding="utf-8"))
        if not isinstance(d, dict):
            d = {}
    except Exception:
        d = {}
    col = {}
    c_in = d.get("colores") if isinstance(d.get("colores"), dict) else {}
    for k in CLAVES_COLOR:
        v = c_in.get(k)
        col[k] = v.lower() if isinstance(v, str) and HEX_RE.match(v) else DEFECTO[k]
    tip_in = d.get("tipografias") if isinstance(d.get("tipografias"), dict) else {}
    tip = {}
    for k, (dflt, _) in FUENTE_RESPALDO.items():
        v = tip_in.get(k)
        tip[k] = v if isinstance(v, str) and FAMILIA_RE.match(v) else dflt
    fuentes = []
    for f in d.get("fuentes", []) if isinstance(d.get("fuentes"), list) else []:
        if not isinstance(f, dict):
            continue
        fam, peso, arch = f.get("familia"), f.get("peso"), f.get("archivo")
        if (isinstance(fam, str) and FAMILIA_RE.match(fam) and isinstance(peso, int) and 100 <= peso <= 900
                and isinstance(arch, str) and ARCHIVO_RE.match(arch) and (DISENO / "fuentes" / arch).is_file()):
            fuentes.append({"familia": fam, "peso": peso, "archivo": arch})
    img = {}
    i_in = d.get("imagenes") if isinstance(d.get("imagenes"), dict) else {}
    for k in IMAGENES:
        v = i_in.get(k)
        img[k] = v if isinstance(v, str) and ARCHIVO_RE.match(v) and (DISENO / "imagenes" / v).is_file() else None
    meta = {k: (str(d.get(k))[:300] if d.get(k) is not None else "") for k in ("nombre", "origen_url", "fecha", "aviso_derechos")}
    t = d.get("tamano_texto")
    tamano = t if isinstance(t, int) and not isinstance(t, bool) and 14 <= t <= 20 else TAMANO_DEFECTO
    fmt = d.get("formato_carrusel")
    formato = fmt if fmt in FORMATOS_CARRUSEL else FORMATO_DEFECTO
    # Conmutadores del carrusel: mostrar o no el logotipo y el nombre (cualquier cosa que no sea false vale true).
    c_logo = d.get("carrusel_logo") is not False
    c_nombre = d.get("carrusel_nombre") is not False
    return {"colores": col, "tipografias": tip, "fuentes": fuentes, "imagenes": img, "meta": meta, "tamano_texto": tamano,
            "formato_carrusel": formato, "carrusel_logo": c_logo, "carrusel_nombre": c_nombre}


def data_uri(path):
    ext = path.suffix.lower().lstrip(".")
    return f"data:{MIME[ext]};base64," + base64.b64encode(path.read_bytes()).decode()


def fonts_css(d):
    out = []
    for f in d["fuentes"]:
        p = DISENO / "fuentes" / f["archivo"]
        ext = p.suffix.lower().lstrip(".")
        fmt = {"ttf": "truetype", "otf": "opentype", "woff": "woff", "woff2": "woff2"}[ext]
        out.append(f"@font-face{{font-family:'{f['familia']}';font-weight:{f['peso']};font-display:swap;"
                   f"src:url({data_uri(p)}) format('{fmt}')}}")
    n = d.get("tamano_texto", TAMANO_DEFECTO)
    if n != TAMANO_DEFECTO:
        out.append(f"html{{font-size:{int(n)}px}}")
    return "\n".join(out)


def _retinta(color_hex, rot, sat_k):
    r, g, b = [x / 255 for x in _hex_rgb(color_hex)]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if not (0.22 < h < 0.5) or s < 0.08:
        return None
    h = (h + rot) % 1
    s = max(0, min(1, s * sat_k))
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return _rgb_hex(r * 255, g * 255, b * 255)


def _rotacion(d):
    base = _hex_rgb(DEFECTO["fondo"]); nuevo = _hex_rgb(d["colores"]["fondo"])
    h0, _, s0 = colorsys.rgb_to_hls(*[x / 255 for x in base])
    h1, _, s1 = colorsys.rgb_to_hls(*[x / 255 for x in nuevo])
    return (h1 - h0), (s1 / s0 if s0 else 1)


def aplicar_colores(texto, d):
    """Sustituye en una plantilla la paleta de Innero por la del diseño. Si es la de Innero, no cambia nada."""
    col = d["colores"]
    if col == DEFECTO:
        return texto
    rot, sat_k = _rotacion(d)
    sat_k = max(0.0, min(1.6, sat_k))

    def hx(m):
        low = m.group(0).lower()
        if low in MAPA_HEX:
            return col[MAPA_HEX[low]]
        if len(low) == 7:
            n = _retinta(low, rot, sat_k)
            if n:
                return n
        return m.group(0)

    def rgbf(m):
        key = re.sub(r"\s+", "", m.group(2))
        if key in MAPA_RGB:
            r, g, b = _hex_rgb(col[MAPA_RGB[key]])
            return f"{m.group(1)}{r},{g},{b}"
        p = [int(x) for x in key.split(",")]
        n = _retinta(_rgb_hex(*p), rot, sat_k)
        if n:
            r, g, b = _hex_rgb(n)
            return f"{m.group(1)}{r},{g},{b}"
        return m.group(0)

    texto = re.sub(r"#[0-9a-fA-F]{6}\b", hx, texto)
    texto = re.sub(r"(rgba?\()\s*(\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3})", rgbf, texto)
    return texto


def aplicar_plantilla(texto, d):
    """Fuentes, nombres de tipografía, imágenes y colores. Una sola pasada para los marcadores."""
    imgs = {}
    for k in IMAGENES:
        f = d["imagenes"].get(k)
        imgs[f"__IMG_{k}__"] = data_uri(DISENO / "imagenes" / f) if f else PIXEL
    subs = {"__DISENO_FONTS__": fonts_css(d), "__FONT_TITULOS__": d["tipografias"]["titulos"],
            "__FONT_TEXTO__": d["tipografias"]["texto"], **imgs}
    texto = aplicar_colores(texto, d)  # antes de insertar fuentes e imágenes (base64 no contiene '#')
    return re.sub("|".join(map(re.escape, subs)), lambda m: subs[m.group(0)], texto)


# ---- carrusel (Pillow) ----
def rgb(h):
    return _hex_rgb(h)


def ruta_fuente(rol, peso):
    """Fichero .ttf/.otf del diseño para ese rol, o el de respaldo (Outfit/Manrope)."""
    d = cargar()
    fam = d["tipografias"][rol]
    cand = [f for f in d["fuentes"] if f["familia"] == fam and f["archivo"].lower().endswith((".ttf", ".otf"))]
    if cand:
        best = min(cand, key=lambda f: abs(f["peso"] - peso))
        return DISENO / "fuentes" / best["archivo"]
    fam_r, pesos = FUENTE_RESPALDO[rol]
    w = min(pesos, key=lambda x: abs(x - peso))
    return HERE.parent / "fuentes-respaldo" / f"{fam_r}-{w}.ttf"


def ruta_imagen(clave):
    d = cargar()
    f = d["imagenes"].get(clave)
    return (DISENO / "imagenes" / f) if f else None
