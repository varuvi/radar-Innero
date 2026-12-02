#!/usr/bin/env python3
"""
disenar_desde_url.py — Genera la carpeta diseno/ a partir de un sitio público.

Uso:
  python3 disenar_desde_url.py https://ejemplo.com     # toma colores, tipografías e imágenes del sitio
  python3 disenar_desde_url.py --defecto               # vuelve al diseño de Innero (defecto/diseno-innero/)

Qué hace: descarga la página y hasta 4 hojas de estilo con radar_web (SSRF, límites de tamaño y de tiempo),
las LEE COMO TEXTO (no ejecuta nada) y extrae solo valores que luego valida: colores (#rrggbb), nombres
de tipografía, ficheros de tipografía (por su cabecera binaria) e imágenes png/jpg/webp/gif (se comprueban
y se recodifican con Pillow si está instalado, lo que quita metadatos y contenido incrustado). No copia
CSS, HTML ni SVG. La carpeta anterior se guarda en diseno-copias/ y los paneles se regeneran.
Las imágenes del sitio pueden tener derechos: el origen queda anotado en diseno/diseno.json.
"""
import colorsys
import html.parser
import io
import json
import re
import shutil
import sys
import time
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import radar_diseno as dis  # noqa: E402
import radar_web as web  # noqa: E402

ROOT = HERE.parent.parent
MAX_HTML = 1_500_000
MAX_CSS = 1_500_000
MAX_FONT = 1_500_000
MAX_IMG = 3_000_000
MAX_CSS_FILES = 4
MAX_FONTS = 6
MAX_IMGS = 6
GENERICAS = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "inherit", "initial", "unset",
             "ui-sans-serif", "ui-serif", "ui-monospace", "-apple-system", "blinkmacsystemfont", "segoe ui", "roboto",
             "helvetica", "helvetica neue", "arial", "times new roman", "georgia", "verdana", "tahoma", "emoji"}
PESOS_TITULOS = (200, 300, 500)
PESOS_TEXTO = (400, 600, 800)


class Extractor(html.parser.HTMLParser):
    """Lee el HTML como texto: no ejecuta scripts ni carga nada."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hojas, self.estilos, self.imgs, self.meta = [], [], [], {}
        self.titulo = ""
        self._en_style = False
        self._en_title = False
        self._n = 0

    def handle_starttag(self, tag, attrs):
        self._n += 1
        if self._n > 20000:
            return
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "link":
            rel = a.get("rel", "").lower()
            if "stylesheet" in rel and a.get("href"):
                self.hojas.append(a["href"])
            elif ("icon" in rel or "apple-touch-icon" in rel) and a.get("href"):
                self.imgs.append({"src": a["href"], "rol": "icono", "pistas": rel})
        elif tag == "meta":
            k = (a.get("name") or a.get("property") or "").lower()
            if k in ("theme-color", "og:image", "og:site_name", "twitter:image", "msapplication-tilecolor"):
                self.meta.setdefault(k, a.get("content", ""))
        elif tag == "img" and a.get("src"):
            pistas = " ".join([a.get("src", ""), a.get("alt", ""), a.get("class", ""), a.get("id", "")]).lower()
            self.imgs.append({"src": a["src"], "rol": "img", "pistas": pistas})
        elif tag == "style":
            self._en_style = True
        elif tag == "title":
            self._en_title = True

    def handle_endtag(self, tag):
        if tag == "style":
            self._en_style = False
        elif tag == "title":
            self._en_title = False

    def handle_data(self, data):
        if self._en_style and sum(map(len, self.estilos)) < MAX_CSS:
            self.estilos.append(data)
        elif self._en_title and len(self.titulo) < 200:
            self.titulo += data


# ---------- colores ----------
HEX_RE = re.compile(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b")
RGB_RE = re.compile(r"rgba?\(\s*(\d{1,3})\s*[, ]\s*(\d{1,3})\s*[, ]\s*(\d{1,3})")


def _norm_hex(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h.lower()


def _hls(h):
    r, g, b = dis._hex_rgb(h)
    return colorsys.rgb_to_hls(r / 255, g / 255, b / 255)


def _hex(h, l, s):
    r, g, b = colorsys.hls_to_rgb(h % 1, max(0, min(1, l)), max(0, min(1, s)))
    return dis._rgb_hex(r * 255, g * 255, b * 255)


def _lum(h):
    def f(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = dis._hex_rgb(h)
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contraste(a, b):
    la, lb = _lum(a), _lum(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


def extraer_colores(css, theme):
    """Cuenta colores; los de variables con nombre de marca y theme-color pesan más."""
    cuenta = {}

    def suma(c, w):
        cuenta[c] = cuenta.get(c, 0) + w
    for m in re.finditer(r"--([\w-]{1,40})\s*:\s*([^;}{]{1,80})", css):
        nombre, val = m.group(1).lower(), m.group(2)
        peso = 6 if re.search(r"primary|brand|accent|main|principal|marca", nombre) else 1
        for h in HEX_RE.finditer(val):
            suma(_norm_hex(h.group(0)), peso)
        for r in RGB_RE.finditer(val):
            p = [min(255, int(x)) for x in r.groups()]
            suma(dis._rgb_hex(*p), peso)
    for h in HEX_RE.finditer(css):
        suma(_norm_hex(h.group(0)), 1)
    if theme:
        for h in HEX_RE.finditer(theme):
            suma(_norm_hex(h.group(0)), 10)
    return cuenta


def derivar_paleta(cuenta):
    """Elige acento (el color de marca más saturado) y construye el resto con su tono. Devuelve dict de colores."""
    pal = dict(dis.DEFECTO)
    cand = []
    for c, w in cuenta.items():
        h, l, s = _hls(c)
        if s >= 0.35 and 0.2 <= l <= 0.78:
            cand.append((w * (0.5 + s), c))
    if not cand:
        return pal, False
    cand.sort(reverse=True)
    acento = cand[0][1]
    h, l, s = _hls(acento)
    s = max(s, 0.45)
    # fondo oscuro: el color oscuro frecuente con ese tono, o uno derivado
    oscuros = [(w, c) for c, w in cuenta.items() if _hls(c)[1] < 0.2 and abs(((_hls(c)[0] - h + .5) % 1) - .5) < 0.12 and _hls(c)[2] > 0.15]
    fondo = max(oscuros)[1] if oscuros else _hex(h, 0.13, min(s, 0.55))
    pal["fondo"] = fondo
    pal["fondo_profundo"] = _hex(_hls(fondo)[0], 0.07, min(s, 0.55))
    pal["acento"] = _hex(h, l, s)
    # el acento debe verse sobre el fondo oscuro
    for _ in range(12):
        if contraste(pal["acento"], pal["fondo"]) >= 4.5:
            break
        hh, ll, ss = _hls(pal["acento"])
        pal["acento"] = _hex(hh, ll + 0.04, ss)
    pal["claro"] = _hex(h, 0.78, min(s, 0.55))
    pal["pagina"] = _hex(h, 0.95, min(s, 0.5))
    pal["borde"] = _hex(h, 0.86, min(s, 0.35))
    ts = _hex(h, 0.38, 0.22)
    for _ in range(12):
        if contraste(ts, pal["pagina"]) >= 4.5:
            break
        ts = _hex(h, _hls(ts)[1] - 0.03, 0.22)
    pal["texto_suave"] = ts
    return pal, True


# ---------- tamaño y color del texto ----------
def tamano_base(css):
    """Tamaño base del texto del sitio en px (14 a 20), o None si no se puede leer."""
    for m in re.finditer(r"(?:^|[},\s])(?:html|body)\b[^{}]{0,40}\{([^{}]{0,2000})\}", css, re.I):
        v = re.match(r"\s*([\d.]{1,6})\s*(px|rem|em|%)\b", _decl(m.group(1), "font-size"), re.I)
        if not v:
            continue
        try:
            n = float(v.group(1))
        except ValueError:
            continue
        u = v.group(2).lower()
        px = n if u == "px" else n * 16 if u in ("rem", "em") else n * 0.16
        if 10 <= px <= 28:
            return int(max(14, min(20, round(px))))
    return None


def color_texto(css, fondo):
    """Color del texto del cuerpo (hex), si se lee y se distingue bien sobre el fondo de página."""
    for m in re.finditer(r"(?:^|[},\s])(?:html|body)\b[^{}]{0,40}\{([^{}]{0,2000})\}", css, re.I):
        v = _decl(m.group(1), "color")
        h = HEX_RE.search(v)
        if h:
            c = _norm_hex(h.group(0))
            if contraste(c, fondo) >= 7:
                return c
    return None


# ---------- tipografías ----------
FF_RE = re.compile(r"@font-face\s*\{([^{}]{1,3000})\}", re.I)


def _decl(bloque, prop):
    m = re.search(r"(?:^|[;\s])" + prop + r"\s*:\s*([^;]+)", bloque, re.I)
    return m.group(1).strip() if m else ""


def _familia_valida(n):
    n = n.strip().strip("'\"").strip()
    return n if dis.FAMILIA_RE.match(n) else ""


def extraer_fontfaces(css, base):
    out = []
    for m in FF_RE.finditer(css):
        b = m.group(1)
        fam = _familia_valida(_decl(b, "font-family"))
        if not fam or _decl(b, "font-style").lower() in ("italic", "oblique"):
            continue
        ur = _decl(b, "unicode-range")
        if ur and "U+0000-00FF" not in ur.upper().replace(" ", ""):
            continue  # solo el subconjunto latino
        src = _decl(b, "src")
        urls = [(u.strip("'\" "), f) for u, f in re.findall(r"url\(\s*([^)]+?)\s*\)\s*(?:format\(\s*['\"]?([\w-]+))?", src)]
        elegida = None
        for pref in ("woff2", "woff", "truetype", "opentype", ""):
            for u, f in urls:
                if u.startswith("data:"):
                    continue
                if (f or "").lower() == pref or (not f and pref == "" ):
                    elegida = urllib.parse.urljoin(base, u)
                    break
            if elegida:
                break
        if not elegida:
            continue
        pesos = [int(x) for x in re.findall(r"\d{3}", _decl(b, "font-weight"))] or [400]
        out.append({"familia": fam, "pesos": pesos[:2], "url": elegida})
    return out


def familias_usadas(css):
    """Familia del cuerpo y de los titulares, si se pueden leer."""
    def primera(sel_re):
        for m in re.finditer(sel_re + r"[^{}]{0,80}\{([^{}]{0,2000})\}", css, re.I):
            v = _decl(m.group(1), "font-family")
            for n in re.split(r",", v):
                f = n.strip().strip("'\"")
                if f and f.lower() not in GENERICAS and _familia_valida(f):
                    return f
        return ""
    cuerpo = primera(r"(?:^|[},\s])(?:body|html)\b")
    titulos = primera(r"(?:^|[},\s])h1\b") or primera(r"(?:^|[},\s])h2\b")
    return titulos, cuerpo


def tipo_fuente(b):
    if b[:4] == b"wOF2":
        return "woff2"
    if b[:4] == b"wOFF":
        return "woff"
    if b[:4] in (b"\x00\x01\x00\x00", b"true"):
        return "ttf"
    if b[:4] == b"OTTO":
        return "otf"
    return None


def tipo_imagen(b):
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if b[:3] == b"\xff\xd8\xff":
        return "jpg"
    if b[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return "webp"
    return None


def procesar_imagen(datos, rol):
    """Comprueba la imagen y la recodifica (sin metadatos). Devuelve (bytes, extensión) o None."""
    t = tipo_imagen(datos)
    if not t:
        return None
    try:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = 40_000_000
        im = Image.open(io.BytesIO(datos))
        im.verify()
        im = Image.open(io.BytesIO(datos))
        im.load()
        if getattr(im, "n_frames", 1) > 1:
            im.seek(0)
        lado = 800 if rol == "logo" else 1800
        im.thumbnail((lado, lado))
        out = io.BytesIO()
        if rol == "logo" or "A" in im.getbands() or im.mode in ("P", "LA"):
            im.convert("RGBA").save(out, "PNG", optimize=True)
            return out.getvalue(), "png"
        im.convert("RGB").save(out, "JPEG", quality=84, optimize=True)
        return out.getvalue(), "jpg"
    except ImportError:
        return datos, t
    except Exception:
        return None


def retintar_iconos(carpeta, color):
    try:
        from PIL import Image
    except ImportError:
        return
    r, g, b = dis._hex_rgb(color)
    for k in ("icono_radar", "icono_id", "icono_cert", "icono_avatar", "icono_grupo"):
        p = carpeta / "imagenes" / f"{k}.png"
        if p.is_file():
            im = Image.open(p).convert("RGBA")
            a = im.getchannel("A")
            Image.merge("RGBA", (Image.new("L", im.size, r), Image.new("L", im.size, g), Image.new("L", im.size, b), a)).save(p)


def limpiar_nombre(s):
    s = re.sub(r"[^A-Za-z0-9 .\-ÁÉÍÓÚÜÑáéíóúüñ]", "", s or "").strip()
    return s[:40] or "Sitio"


# ---------- principal ----------
def generar(url, permitir_local=False, raiz=ROOT, log=print):
    sesion = web.Sesion(permitir_local=permitir_local)
    web.validar_url(url, permitir_local)
    log("Leyendo la página...")
    url_final, _, cuerpo = sesion.get(url, MAX_HTML, ["text/html", "application/xhtml"])
    ex = Extractor()
    ex.feed(cuerpo.decode("utf-8", errors="replace"))
    css = "\n".join(ex.estilos)
    hojas = []
    for h in ex.hojas[:12]:
        if len(hojas) >= MAX_CSS_FILES:
            break
        u = urllib.parse.urljoin(url_final, h)
        try:
            uf, _, b = sesion.get(u, MAX_CSS, ["text/css", "text/plain", "application/octet-stream"])
            css += "\n" + b.decode("utf-8", errors="replace")
            hojas.append(uf)
        except web.WebError as e:
            log(f"  hoja de estilo omitida: {e}")
    log(f"  {len(hojas)} hojas de estilo leídas.")
    cuenta = extraer_colores(css, ex.meta.get("theme-color", ""))
    pal, hay_color = derivar_paleta(cuenta)
    tam = tamano_base(css)
    ct = color_texto(css, pal["pagina"]) if hay_color else None
    if ct:
        pal["tinta"] = ct
    log(f"Texto: tamaño {tam or 'sin cambio'}, color {ct or 'sin cambio'}.")
    log("Paleta: " + (", ".join(f"{k} {v}" for k, v in pal.items() if k in ("fondo", "acento", "claro")) if hay_color else "no se encontró un color de marca; se mantiene la paleta actual."))

    nuevo = Path(raiz) / "diseno-nuevo.tmp"
    if nuevo.exists():
        shutil.rmtree(nuevo)
    (nuevo / "fuentes").mkdir(parents=True)
    (nuevo / "imagenes").mkdir(parents=True)
    actual = Path(raiz) / "diseno"

    # fuentes
    tit_n, cue_n = familias_usadas(css)
    faces = extraer_fontfaces(css, url_final)
    fuentes, descargadas = [], {}
    tip = {"titulos": None, "texto": None}
    for rol, nombre in (("titulos", tit_n or cue_n), ("texto", cue_n or tit_n)):
        if not nombre:
            continue
        propias = [f for f in faces if f["familia"].lower() == nombre.lower()]
        if not propias:
            continue
        tip[rol] = nombre
        pesos_rol = PESOS_TITULOS if rol == "titulos" else PESOS_TEXTO
        for f in propias:
            if len(descargadas) >= MAX_FONTS and f["url"] not in descargadas:
                continue
            if f["url"] not in descargadas:
                try:
                    _, _, b = sesion.get(f["url"], MAX_FONT)
                except web.WebError as e:
                    log(f"  tipografía omitida: {e}")
                    descargadas[f["url"]] = None
                    continue
                t = tipo_fuente(b)
                if not t:
                    descargadas[f["url"]] = None
                    continue
                nom = f"{re.sub(r'[^A-Za-z0-9]', '', nombre)}-{len(descargadas)+1}.{t}"
                (nuevo / "fuentes" / nom).write_bytes(b)
                descargadas[f["url"]] = nom
            nom = descargadas[f["url"]]
            if not nom:
                continue
            if len(f["pesos"]) == 2:  # fuente variable: sirve para todos los pesos de su rango
                lo, hi = min(f["pesos"]), max(f["pesos"])
                usar = [p for p in pesos_rol if lo <= p <= hi]
            else:
                usar = [f["pesos"][0]]
            for p in usar:
                if not any(x["familia"] == nombre and x["peso"] == p for x in fuentes):
                    fuentes.append({"familia": nombre, "peso": p, "archivo": nom})
    if not fuentes:
        log("  no se pudo descargar ninguna tipografía: se mantienen las actuales.")
        tip = {"titulos": None, "texto": None}
    log(f"Tipografías: {tip['titulos'] or 'sin cambio'} / {tip['texto'] or 'sin cambio'} ({len(fuentes)} estilos).")

    # imágenes
    cand = []
    og = ex.meta.get("og:image") or ex.meta.get("twitter:image")
    logos = [i for i in ex.imgs if i["rol"] == "img" and "logo" in i["pistas"]]
    iconos = [i for i in ex.imgs if i["rol"] == "icono" and "apple" in i["pistas"]] or [i for i in ex.imgs if i["rol"] == "icono"]
    grandes = [i for i in ex.imgs if i["rol"] == "img" and "logo" not in i["pistas"]
               and not re.search(r"icon|sprite|avatar|pixel|tracking|badge|\.svg|\.ico", i["pistas"])]
    plan = [("logo", (logos or iconos)[:1]), ("hero", ([{"src": og}] if og else []) + grandes[:1]),
            ("dial", grandes[1:2]), ("hoja", grandes[2:3])]
    imagenes, vistos = {}, set()
    for rol, lista in plan:
        for c in lista:
            u = urllib.parse.urljoin(url_final, c["src"])
            if u in vistos or u.lower().split("?")[0].endswith((".svg", ".ico")):
                continue
            if len(vistos) >= MAX_IMGS:
                break
            vistos.add(u)
            try:
                _, ct, b = sesion.get(u, MAX_IMG, ["image/"])
            except web.WebError as e:
                log(f"  imagen omitida: {e}")
                continue
            r = procesar_imagen(b, rol)
            if not r:
                log("  imagen omitida: formato no admitido.")
                continue
            datos, ext = r
            nom = f"{rol}.{ext}"
            (nuevo / "imagenes" / nom).write_bytes(datos)
            imagenes[rol] = nom
            break
    log(f"Imágenes: {', '.join(imagenes) or 'ninguna'}.")

    # lo que no se haya podido tomar del sitio: se conservan los iconos y las tipografías actuales
    cur = dis.cargar() if actual.is_dir() else {"imagenes": {}, "fuentes": [], "tipografias": dis.cargar()["tipografias"]}
    for k in dis.IMAGENES:  # solo los iconos genéricos se conservan (se retiñen); logo e imágenes de otra marca no
        if k.startswith("icono_") and k not in imagenes and cur["imagenes"].get(k):
            shutil.copy(actual / "imagenes" / cur["imagenes"][k], nuevo / "imagenes" / cur["imagenes"][k])
            imagenes[k] = cur["imagenes"][k]
    if not fuentes:
        for f in cur["fuentes"]:
            if not (nuevo / "fuentes" / f["archivo"]).exists():
                shutil.copy(actual / "fuentes" / f["archivo"], nuevo / "fuentes" / f["archivo"])
            fuentes.append(f)
        tip = {"titulos": cur["tipografias"]["titulos"], "texto": cur["tipografias"]["texto"]}
    else:
        tip = {"titulos": tip["titulos"] or tip["texto"], "texto": tip["texto"] or tip["titulos"]}
    if hay_color:
        retintar_iconos(nuevo, pal["claro"])

    host = urllib.parse.urlsplit(url_final).hostname or ""
    d = {"nombre": limpiar_nombre(ex.meta.get("og:site_name") or ex.titulo.split("|")[0].split("-")[0] or host),
         "origen_url": url_final if len(url_final) < 300 else host,
         "fecha": time.strftime("%Y-%m-%d"),
         "aviso_derechos": "Colores, tipografías, tamaño y color del texto e imágenes tomados de un sitio público. Comprueba que tienes derecho a usarlos y a redistribuirlos antes de publicar este plugin.",
         "colores": pal, "tamano_texto": tam or 16, "tipografias": tip, "fuentes": fuentes, "imagenes": imagenes}
    (nuevo / "diseno.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (nuevo / "LEEME.md").write_text((actual / "LEEME.md").read_text(encoding="utf-8") if (actual / "LEEME.md").is_file() else "", encoding="utf-8")
    cambiar(raiz, nuevo)
    return f"Diseño de «{d['nombre']}» aplicado ({host}). La copia anterior está en diseno-copias/."


def cambiar(raiz, nuevo):
    raiz = Path(raiz)
    actual = raiz / "diseno"
    copias = raiz / "diseno-copias"
    if actual.is_dir():
        copias.mkdir(exist_ok=True)
        shutil.move(str(actual), str(copias / time.strftime("%Y%m%d-%H%M%S")))
        for viejo in sorted(copias.iterdir())[:-5]:
            shutil.rmtree(viejo, ignore_errors=True)
    shutil.move(str(nuevo), str(actual))
    import aplicar_diseno
    aplicar_diseno.aplicar(raiz)


def restaurar_defecto(raiz=ROOT):
    raiz = Path(raiz)
    orig = raiz / "defecto" / "diseno-innero"
    if not orig.is_dir():
        raise web.WebError("No encuentro el diseño original en defecto/diseno-innero/.")
    nuevo = raiz / "diseno-nuevo.tmp"
    if nuevo.exists():
        shutil.rmtree(nuevo)
    shutil.copytree(orig, nuevo)
    cambiar(raiz, nuevo)
    return "Diseño de Innero restaurado."


def main():
    a = sys.argv[1:]
    local = "--permitir-local" in a  # solo para pruebas con un servidor propio
    a = [x for x in a if x != "--permitir-local"]
    if not a:
        sys.exit(__doc__)
    try:
        print(restaurar_defecto() if a[0] == "--defecto" else generar(a[0], permitir_local=local))
    except web.WebError as e:
        sys.exit(f"No se pudo: {e}")


if __name__ == "__main__":
    main()
