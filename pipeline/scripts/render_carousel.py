#!/usr/bin/env python3
"""
render_carousel.py — Dibuja el carrusel de LinkedIn (PNG + PDF) de un borrador, con el sistema de diseño de Innero.

Sustituye al paso HTML + Playwright del repo original (linkedin-pipeline, Alfonso Sainz de Baranda · Growth4U, MIT)
por un renderizado directo con Pillow: funciona en el sandbox de ChatGPT y en tu ordenador sin navegador.
Misma lógica: draft JSON con slides {cover | body | cta}, hasta 9 slides, PDF de páginas iguales para LinkedIn.

Uso:
  python3 render_carousel.py <draft.json> <carpeta_salida> [--pdf salida.pdf] [--nombre Valen] [--handle "Radar Valen"] [--formato claro]
  python3 render_carousel.py --listar-formatos

Formato 1080x1350 (4:5), el que mejor se lee en el móvil. Colores, fuentes y logotipo: carpeta diseno/.
El formato visual (oscuro, claro, cinta, contraste, acento o minimal) se elige en el sitio de configuración;
--formato lo cambia solo para esta ejecución. En el sitio también se decide si el carrusel lleva logotipo
y nombre; --sin-logo y --sin-nombre los quitan solo para esta ejecución.
"""
import argparse
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import radar_diseno as dis  # noqa: E402

# Colores del diseño de la carpeta diseno/ (por defecto, Innero). Los nombres VERDE_* son históricos.
_C = dis.cargar()["colores"]
VERDE_FONDO = dis.rgb(_C["fondo_profundo"])
VERDE_OSCURO = dis.rgb(_C["fondo"])
VERDE = dis.rgb(_C["acento"])
VERDE_CLARO = dis.rgb(_C["claro"])
VERDE_SUAVE = dis.rgb(_C["pagina"])
VERDE_TEXTO = dis.rgb(_C["borde"])
BLANCO = (255, 255, 255)
GRIS = dis.rgb(_C["texto_suave"])

# Formatos visuales predefinidos. Cada uno recombina la paleta de la persona (no inventa colores).
FORMATOS = {
    "oscuro": "Fondo oscuro con degradado, el de siempre",
    "claro": "Fondo claro y texto oscuro",
    "cinta": "Oscuro con una cinta de color en el borde",
    "contraste": "Portada y cierre oscuros, láminas claras",
    "acento": "Todo en tu color de acento con texto oscuro",
    "minimal": "Fondo liso sin gráficos, solo tipografía",
}
GRADIENTE, CINTA, GRAFISMO = True, False, True
MOSTRAR_LOGO, MOSTRAR_NOMBRE = True, True  # conmutadores del sitio de configuración (diseno.json)
_BASE = {"fondo": VERDE_FONDO, "oscuro": VERDE_OSCURO, "acento": VERDE, "claro": VERDE_CLARO,
         "pagina": VERDE_SUAVE, "borde": VERDE_TEXTO, "gris": GRIS, "blanco": BLANCO}


def _mezcla(c1, c2, t):
    return tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))


def _oscurece(c, t):
    return _mezcla(c, (0, 0, 0), t)


def aplicar_formato(nombre):
    """Recombina los colores globales según el formato. Los colores base no se pierden (salen de _BASE)."""
    global VERDE_FONDO, VERDE_OSCURO, VERDE, VERDE_CLARO, VERDE_TEXTO, BLANCO, GRADIENTE, CINTA, GRAFISMO
    b = _BASE
    GRADIENTE, CINTA, GRAFISMO = True, False, True
    if nombre == "claro":
        VERDE_FONDO, VERDE_OSCURO = b["pagina"], _mezcla(b["pagina"], (255, 255, 255), 0.6)
        VERDE, VERDE_CLARO, VERDE_TEXTO, BLANCO = b["acento"], b["oscuro"], b["gris"], b["fondo"]
    elif nombre == "cinta":
        VERDE_FONDO, VERDE_OSCURO, VERDE, VERDE_CLARO, VERDE_TEXTO, BLANCO = (b["fondo"], b["oscuro"], b["acento"], b["claro"], b["borde"], b["blanco"])
        CINTA = True
    elif nombre == "acento":
        VERDE_FONDO, VERDE_OSCURO = b["acento"], _oscurece(b["acento"], 0.25)
        VERDE, VERDE_CLARO, VERDE_TEXTO, BLANCO = b["fondo"], b["fondo"], _oscurece(b["acento"], 0.55), b["fondo"]
    elif nombre == "minimal":
        VERDE_FONDO, VERDE_OSCURO, VERDE, VERDE_CLARO, VERDE_TEXTO, BLANCO = (b["fondo"], b["fondo"], b["acento"], b["claro"], b["borde"], b["blanco"])
        GRADIENTE, GRAFISMO = False, False
    else:  # oscuro (por defecto)
        VERDE_FONDO, VERDE_OSCURO, VERDE, VERDE_CLARO, VERDE_TEXTO, BLANCO = (b["fondo"], b["oscuro"], b["acento"], b["claro"], b["borde"], b["blanco"])


def font(family, weight, size):
    """family 'Outfit' = titulares, 'Manrope' = texto (nombres históricos); el fichero sale del diseño."""
    rol = "titulos" if family == "Outfit" else "texto"
    return ImageFont.truetype(str(dis.ruta_fuente(rol, weight)), size)


def wrap(draw, text, fnt, max_w):
    lines = []
    for para in str(text).split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            t = cur + " " + w
            if draw.textlength(t, font=fnt) <= max_w:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def fit(draw, text, family, weight, max_w, max_h, start, minimum, spacing=1.18):
    size = start
    while size >= minimum:
        f = font(family, weight, size)
        lines = wrap(draw, text, f, max_w)
        if len(lines) * size * spacing <= max_h:
            return f, lines, size
        size -= 2
    f = font(family, weight, minimum)
    return f, wrap(draw, text, f, max_w), minimum


def pentagon(cx, cy, r, rot=-90):
    return [(cx + r * math.cos(math.radians(rot + i * 72)), cy + r * math.sin(math.radians(rot + i * 72))) for i in range(5)]


def draw_radar(img, cx, cy, r, alpha=255):
    """Grafismo de Innero: radar pentagonal (pentágono exterior de trazo, interior relleno, punto central)."""
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for k, a in ((1.0, 70), (0.66, 55), (0.33, 45)):
        d.polygon(pentagon(cx, cy, r * k), outline=VERDE + (a,), width=3)
    for p in pentagon(cx, cy, r):
        d.line([(cx, cy), p], fill=VERDE + (40,), width=2)
    inner = pentagon(cx, cy, r * 0.62, rot=-80)
    d.polygon(inner, fill=VERDE + (60,), outline=VERDE + (200,), width=4)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=VERDE + (255,))
    img.alpha_composite(ov)


def base_canvas():
    img = Image.new("RGBA", (W, H), VERDE_FONDO + (255,))
    d = ImageDraw.Draw(img)
    if GRADIENTE:  # degradado vertical suave
        for y in range(H):
            t = y / H
            c = tuple(int(VERDE_FONDO[i] * (1 - t) + VERDE_OSCURO[i] * t) for i in range(3))
            d.line([(0, y), (W, y)], fill=c)
    if CINTA:
        d.rectangle([0, 0, 18, H], fill=VERDE + (255,))
        d.rectangle([18, 0, 30, H], fill=VERDE_CLARO + (110,))
    return img


def _luz(c):
    return (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) / 255


def _logo_legible(logo, img, x, y):
    """Un logotipo casi blanco desaparece sobre un fondo claro (formatos claro y contraste): se tiñe del color del texto."""
    from PIL import ImageStat
    caja = img.convert("RGB").crop((x, y, min(img.width, x + logo.width), min(img.height, y + logo.height)))
    fondo = _luz(ImageStat.Stat(caja).mean)
    px = [p for p in logo.getdata() if p[3] > 128]
    if not px or fondo < 0.6:
        return logo
    if sum(_luz(p) for p in px) / len(px) < 0.85:
        return logo
    color = BLANCO + (0,)
    sombra = Image.new("RGBA", logo.size, color[:3] + (255,))
    sombra.putalpha(logo.getchannel("A"))
    return sombra


def paste_logo(img, x, y, height, ruta=None):
    p = Path(ruta) if ruta else dis.ruta_imagen("logo")
    if not p or not Path(p).is_file():
        return
    logo = Image.open(p).convert("RGBA")
    ratio = height / logo.height
    logo = logo.resize((int(logo.width * ratio), height), Image.LANCZOS)
    logo = _logo_legible(logo, img, x, y)
    img.alpha_composite(logo, (x, y))


def logo_central(img, cx, cy, max_h, ruta):
    """Logotipo de la marca de la persona, grande, en vez del grafismo de Innero."""
    try:
        logo = Image.open(ruta).convert("RGBA")
    except Exception:  # noqa: BLE001
        return draw_radar(img, cx, cy, max_h)
    ratio = min(max_h / logo.height, (max_h * 1.4) / logo.width)
    logo = logo.resize((max(1, int(logo.width * ratio)), max(1, int(logo.height * ratio))), Image.LANCZOS)
    img.alpha_composite(logo, (int(cx - logo.width / 2), int(cy - logo.height / 2)))


def footer(img, idx, total, titulo, logo=None):
    d = ImageDraw.Draw(img)
    d.line([(80, H - 120), (W - 80, H - 120)], fill=VERDE + (70,), width=2)
    if MOSTRAR_LOGO:
        paste_logo(img, 80, H - 92, 44, ruta=logo)
    if MOSTRAR_NOMBRE:
        f = font("Manrope", 600, 26)
        t = titulo
        d.text((W - 80 - d.textlength(t, font=f), H - 86), t, font=f, fill=VERDE_CLARO)
    fn = font("Manrope", 600, 22)
    yn = H - 52 if MOSTRAR_NOMBRE else H - 78  # sin nombre, la numeración queda centrada en el pie
    d.text((W - 80 - d.textlength(f"{idx}/{total}", font=fn), yn), f"{idx}/{total}", font=fn, fill=VERDE + (255,))


def kicker(img, text, y=96):
    d = ImageDraw.Draw(img)
    f = font("Manrope", 800, 24)
    t = text.upper()
    tw = d.textlength(t, font=f) + 8 * len(t) * 0.0
    x = 80
    pad = 22
    # espaciado de letras manual
    spaced = " ".join(t) if False else t
    w = sum(d.textlength(c, font=f) + 3 for c in spaced)
    d.rounded_rectangle([x, y, x + w + pad * 2, y + 52], radius=26, outline=VERDE_CLARO + (120,), width=2, fill=VERDE_OSCURO + (255,))
    cx = x + pad
    for c in spaced:
        d.text((cx, y + 11), c, font=f, fill=VERDE_CLARO)
        cx += d.textlength(c, font=f) + 3


def big_number(img, n):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f = font("Outfit", 200, 190)
    t = f"{n:02d}"
    d.text((W - 80 - d.textlength(t, font=f), 60), t, font=f, fill=VERDE + (70,))
    img.alpha_composite(ov)


def slide_cover(s, idx, total, titulo, marca=None):
    img = base_canvas()
    if MOSTRAR_LOGO:
        if marca and marca.get("logo"):
            logo_central(img, W - 270, 380, 300, marca["logo"])
        elif GRAFISMO:
            draw_radar(img, W - 270, 380, 300)
    if MOSTRAR_NOMBRE:
        kicker(img, titulo)
    d = ImageDraw.Draw(img)
    f, lines, size = fit(d, s.get("title", ""), "Outfit", 300, W - 160, 560, 104, 56, 1.08)
    y = 640 if len(lines) <= 4 else 560
    for ln in lines:
        d.text((80, y), ln, font=f, fill=BLANCO)
        y += int(size * 1.08)
    if s.get("sub"):
        fs, ls, sz = fit(d, s["sub"], "Manrope", 400, W - 200, 170, 38, 26, 1.35)
        y += 28
        d.line([(80, y), (200, y)], fill=VERDE, width=6)
        y += 30
        for ln in ls:
            d.text((80, y), ln, font=fs, fill=VERDE_TEXTO)
            y += int(sz * 1.35)
    footer(img, idx, total, titulo, logo=(marca or {}).get("logo"))
    return img.convert("RGB")


def slide_body(s, idx, total, titulo, marca=None):
    img = base_canvas()
    big_number(img, idx)
    kicker(img, s.get("title", "") or titulo)
    d = ImageDraw.Draw(img)
    f, lines, size = fit(d, s.get("text", ""), "Outfit", 300, W - 160, 700, 70, 38, 1.28)
    block = len(lines) * int(size * 1.28)
    y = 230 + max(0, (760 - block) // 2)
    d.line([(80, y - 34), (80 + 90, y - 34)], fill=VERDE, width=6)
    for ln in lines:
        d.text((80, y), ln, font=f, fill=BLANCO)
        y += int(size * 1.28)
    footer(img, idx, total, titulo, logo=(marca or {}).get("logo"))
    return img.convert("RGB")


def slide_cta(s, idx, total, titulo, marca=None):
    img = base_canvas()
    if MOSTRAR_LOGO:
        if marca and marca.get("logo"):
            logo_central(img, W // 2, 330, 210, marca["logo"])
        elif GRAFISMO:
            draw_radar(img, W // 2, 330, 210)
    kicker(img, "Tu turno")
    d = ImageDraw.Draw(img)
    f, lines, size = fit(d, s.get("title", ""), "Outfit", 500, W - 160, 400, 62, 40, 1.15)
    y = 600
    for ln in lines:
        d.text((80, y), ln, font=f, fill=VERDE)
        y += int(size * 1.15)
    if s.get("text"):
        fs, ls, sz = fit(d, s["text"], "Manrope", 400, W - 240, 260, 34, 26, 1.4)
        y += 30
        h = len(ls) * int(sz * 1.4) + 56
        d.rounded_rectangle([80, y, W - 80, y + h], radius=24, fill=VERDE_OSCURO + (255,), outline=VERDE + (160,), width=2)
        d.rectangle([80, y + 20, 88, y + h - 20], fill=VERDE)
        ty = y + 28
        for ln in ls:
            d.text((124, ty), ln, font=fs, fill=VERDE_TEXTO)
            ty += int(sz * 1.4)
    footer(img, idx, total, titulo, logo=(marca or {}).get("logo"))
    return img.convert("RGB")


def _con_colores(colores):
    """Cambia la paleta base con colores sueltos (hex) sin tocar diseno.json; devuelve la paleta anterior."""
    antes = dict(_BASE)
    mapa = {"fondo": "fondo_profundo", "oscuro": "fondo", "acento": "acento", "claro": "claro",
            "pagina": "pagina", "borde": "borde", "gris": "texto_suave"}
    for k, nombre in mapa.items():
        v = (colores or {}).get(nombre)
        if isinstance(v, str) and dis.HEX_RE.match(v):
            _BASE[k] = dis.rgb(v)
    return antes


def render(draft, out_dir, titulo="Radar", pdf=None, marca=None, formato=None, mostrar_logo=None, mostrar_nombre=None, colores=None):
    """marca: {"nombre": str, "logo": ruta|None} del sitio de configuración. El nombre sustituye al título
    en la insignia y el pie; el logotipo sustituye al de Innero (pie y láminas de portada y cierre).
    formato: uno de FORMATOS; sin él se usa el elegido en el sitio de configuración (diseno.json).
    mostrar_logo / mostrar_nombre: None usa lo elegido en el sitio; True/False lo cambia solo aquí.
    colores: colores del diseño (hex) para esta ejecución, p. ej. los de la pantalla aún sin guardar."""
    antes = _con_colores(colores) if colores else None
    try:
        return _render(draft, out_dir, titulo, pdf, marca, formato, mostrar_logo, mostrar_nombre)
    finally:
        if antes:
            _BASE.update(antes)


def _render(draft, out_dir, titulo, pdf, marca, formato, mostrar_logo, mostrar_nombre):
    global MOSTRAR_LOGO, MOSTRAR_NOMBRE
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg = dis.cargar()
    MOSTRAR_LOGO = cfg.get("carrusel_logo", True) if mostrar_logo is None else bool(mostrar_logo)
    MOSTRAR_NOMBRE = cfg.get("carrusel_nombre", True) if mostrar_nombre is None else bool(mostrar_nombre)
    if marca and marca.get("nombre") and MOSTRAR_NOMBRE:
        titulo = marca["nombre"]
    if formato not in FORMATOS:
        formato = cfg.get("formato_carrusel") or "oscuro"
    slides = draft.get("slides") or []
    if not slides:
        raise ValueError("El borrador no tiene slides")
    pages = []
    for i, s in enumerate(slides, 1):
        t = s.get("type", "body")
        fn = {"cover": slide_cover, "cta": slide_cta}.get(t, slide_body)
        if formato == "contraste":  # portada y cierre oscuros, láminas del cuerpo claras
            aplicar_formato("claro" if t == "body" else "oscuro")
        else:
            aplicar_formato(formato)
        im = fn(s, i, len(slides), titulo, marca=marca)
        p = out_dir / f"slide-{i:02d}.png"
        im.save(p)
        pages.append((p, im))
    if pdf:
        Path(pdf).parent.mkdir(parents=True, exist_ok=True)
        pages[0][1].save(str(pdf), save_all=True, append_images=[im for _, im in pages[1:]], format="PDF", resolution=96.0)
    return [str(p) for p, _ in pages]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft", nargs="?")
    ap.add_argument("out_dir", nargs="?")
    ap.add_argument("--pdf")
    ap.add_argument("--nombre", default=None)
    ap.add_argument("--handle", default=None, help="Texto del pie, por defecto 'Radar <nombre>'")
    ap.add_argument("--formato", default=None, choices=sorted(FORMATOS),
                    help="Formato visual solo para esta ejecución (sin él, el del sitio de configuración)")
    ap.add_argument("--listar-formatos", action="store_true", help="Muestra los formatos visuales y sale")
    ap.add_argument("--sin-logo", action="store_true", help="No dibuja el logotipo ni el grafismo (el espacio queda vacío)")
    ap.add_argument("--sin-nombre", action="store_true", help="No dibuja el nombre de la marca ni del radar")
    a = ap.parse_args()
    if a.listar_formatos:
        for k in sorted(FORMATOS):
            print(f"{k}: {FORMATOS[k]}")
        return
    if not a.draft or not a.out_dir:
        ap.error("faltan el borrador y la carpeta de salida")
    draft = json.loads(Path(a.draft).read_text(encoding="utf-8"))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    nombre = a.nombre
    if not nombre:
        try:
            import radar_common as rc
            nombre = rc.read_nombre(rc.find_root())
        except Exception:  # noqa: BLE001
            nombre = ""
    titulo = a.handle or (f"Radar {nombre}".strip())
    try:
        import radar_common as rc2
        marca = rc2.marca_carrusel(rc2.find_root())
    except Exception:  # noqa: BLE001
        marca = None
    out = render(draft, a.out_dir, titulo=titulo, pdf=a.pdf, marca=marca, formato=a.formato,
                 mostrar_logo=False if a.sin_logo else None, mostrar_nombre=False if a.sin_nombre else None)
    print(f"OK: {len(out)} slides en {a.out_dir}" + (f" · PDF {a.pdf}" if a.pdf else ""))


if __name__ == "__main__":
    main()
