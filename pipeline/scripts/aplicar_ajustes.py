#!/usr/bin/env python3
"""
aplicar_ajustes.py — Aplica a tu carpeta el fichero ajustes.md que genera el sitio de configuración.

Uso:
  python3 aplicar_ajustes.py [ajustes.md] [--sin-red] [--comprobar]
    sin fichero      usa datos/00-ajustes/ajustes.md
    --sin-red        no descarga el diseño de la dirección web (solo aplica colores)
    --comprobar      valida y enseña qué escribiría, sin escribir nada

Qué escribe (solo estas rutas, siempre dentro de la carpeta del plugin):
  datos/00-ajustes/ajustes.md        el fichero normalizado
  datos/06-linkedin/sectores.json    TODOS tus sectores, con sus noticias por día y tu cadencia
  datos/02-voz/perfil-de-voz.md      tu voz (rechazos, mecánica, tarjeta rápida, muestras)
  datos/01-identidad/identidad.md    solo el bloque entre marcas «radar:ajustes»
  datos/03-logros/logros.md          tus logros (con marca de verificado)
  datos/04-pendientes/pendientes.md  tus pendientes (verificado solo si lo marcas)
  diseno/ y paneles                  colores o diseño tomado de una dirección pública
Antes de sobrescribir guarda una copia en datos/00-ajustes/copias/ (las 8 últimas de cada fichero).

Seguridad: el ajustes.md es una entrada NO fiable. Solo se lee el bloque «json radar-ajustes»; cada
valor se valida (longitudes, listas, colores #rrggbb, ids de sector, horas HH:MM, https público) y nunca
se ejecuta ni se interpreta como instrucción. Solo biblioteca estándar.
"""
import json
import re
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent

LIM = {"sectores": 12, "noticias": 10, "rechazos": 40, "logros": 40, "pendientes": 30, "cadencia": 14, "texto": 4000}
PAL = ["#46c368", "#a1dfb3", "#ffab30", "#7ea88b", "#2f9b50", "#3b82c4", "#c45a8a", "#8a6bd1", "#d1883b", "#3bb5b0", "#b5b53b", "#d14b4b"]
COLORES = ("fondo_profundo", "fondo", "acento", "claro", "aviso", "tinta")
DEF_COL = {"fondo_profundo": "#07170b", "fondo": "#0e2b15", "acento": "#46c368", "claro": "#a1dfb3", "aviso": "#ffab30", "tinta": "#101010"}
FUERZA = {"dura": "REGLA DURA", "fuerte": "TENDENCIA FUERTE", "ligera": "PREFERENCIA LIGERA"}
DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
BLOQUE = re.compile(r"```json radar-ajustes\s*\n(.*?)\n```", re.S)
HUECO = "[por completar]"
MARCA_I, MARCA_F = "<!-- radar:ajustes:inicio -->", "<!-- radar:ajustes:fin -->"
VOZ_NOMBRES = {"s1": "Creencias y opiniones contrarias", "s2": "Mecánica de escritura", "s3": "Crímenes estéticos",
               "s4": "Voz y personalidad", "s5": "Preferencias estructurales", "s6": "Líneas rojas", "s7": "Señales de alarma"}


class AjustesError(ValueError):
    pass


# ---------- validación ----------
def _t(x, n=200):
    s = "" if x is None else str(x)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", s)
    return s[:n]


def _linea(x, n=200):
    return re.sub(r"\s+", " ", _t(x, n)).strip()


def _hex(c, d):
    return c.lower() if isinstance(c, str) and HEX.match(c) else d


def _lista(v, n):
    return [x for x in v[:n] if isinstance(x, dict)] if isinstance(v, list) else []


def url_publica(u):
    """https con dominio público. Devuelve la URL limpia o ''. La comprobación fuerte (DNS, IP) la hace radar_web al descargar."""
    from urllib.parse import urlsplit
    u = str(u or "").strip()
    if not u or len(u) > 300:
        return ""
    try:
        p = urlsplit(u)
        h = (p.hostname or "").lower().rstrip(".")
    except ValueError:
        return ""
    if p.scheme != "https" or p.username or p.password or "." not in h or h == "localhost" or ":" in h:
        return ""
    if not re.search(r"\.([a-z]{2,63}|xn--[a-z0-9-]+)$", h) or re.search(r"\.(local|internal|localhost|lan|home|corp|intranet)$", h):
        return ""
    return u


def validar(raw):
    if not isinstance(raw, dict):
        raise AjustesError("El bloque de datos no es un objeto JSON.")
    v = raw.get("voz") if isinstance(raw.get("voz"), dict) else {}
    out = {
           "nombre": re.sub(r"[^\w .'\-]", "", _linea(raw.get("nombre"), 40), flags=re.U).strip(),
           "idioma": raw.get("idioma") if raw.get("idioma") in ("es", "en", "ca") else "es",
           "tono": raw.get("tono") if raw.get("tono") in ("directo", "sobrio", "calido") else "directo",
           "voz_origen": "informe" if raw.get("voz_origen") == "informe" else "",
           "informe": raw.get("informe") if raw.get("informe") in ("propio", "defecto", "pendiente") else "propio"}
    rad = v.get("radar") if isinstance(v.get("radar"), dict) else {}
    pr = v.get("prio") if isinstance(v.get("prio"), list) else []
    s = v.get("s") if isinstance(v.get("s"), dict) else {}
    q = v.get("quick") if isinstance(v.get("quick"), dict) else {}
    out["voz"] = {
        "nombre_completo": _linea(v.get("nombre_completo"), 80), "titular": _linea(v.get("titular"), 160),
        "nucleo": _t(v.get("nucleo"), 600),
        "radar": {k: _t(rad.get(k), 600) for k in ("que", "como", "para_quien", "para_que")},
        "prio": [_t(pr[i] if i < len(pr) else "", 300) for i in range(3)],
        "rechazos": [{"t": _t(r.get("t"), 300), "f": r.get("f") if r.get("f") in FUERZA else "fuerte", "fmt": _t(r.get("fmt"), 300)}
                     for r in _lista(v.get("rechazos"), LIM["rechazos"])],
        "s": {k: _t(s.get(k), LIM["texto"]) for k in VOZ_NOMBRES},
        "quick": {k: _t(q.get(k), LIM["texto"]) for k in ("siempre", "nunca", "firma", "calibracion")},
        "muestras": _t(v.get("muestras"), LIM["texto"]),
        "logros": [{"t": _t(r.get("t"), 400), "cifra": _t(r.get("cifra"), 100), "fuente": _t(r.get("fuente"), 200), "ok": r.get("ok") is True}
                   for r in _lista(v.get("logros"), LIM["logros"])],
        "pendientes": [{"p": _t(r.get("p"), 300), "r": _t(r.get("r"), 600), "ok": r.get("ok") is True}
                       for r in _lista(v.get("pendientes"), LIM["pendientes"])],
        "extra": _t(v.get("extra"), LIM["texto"]),
    }
    L = raw.get("linkedin") if isinstance(raw.get("linkedin"), dict) else {}
    sectores, usados = [], set()
    for i, r in enumerate(_lista(L.get("sectores"), LIM["sectores"])):
        sid = r.get("id") if isinstance(r.get("id"), str) and re.fullmatch(r"sector-\d{1,3}", r["id"]) and r["id"] not in usados else f"sector-{i + 1}"
        while sid in usados:
            sid = f"sector-{len(usados) + 100}"
        usados.add(sid)
        try:
            n = int(r.get("noticias", 5))
        except (TypeError, ValueError):
            n = 5
        label = _linea(r.get("label"), 40) or f"Sector {i + 1}"
        sectores.append({"id": sid, "label": label, "tag": _linea(r.get("tag"), 6) or label[:3].upper(),
                         "color": _hex(r.get("color"), PAL[i % len(PAL)]), "desc": _linea(r.get("desc"), 200),
                         "noticias": max(1, min(LIM["noticias"], n))})
    cad = []
    for r in _lista(L.get("cadencia"), LIM["cadencia"]):
        cad.append({"dia": r.get("dia") if r.get("dia") in DIAS else "Martes",
                    "hora": r.get("hora") if isinstance(r.get("hora"), str) and re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", r["hora"]) else "09:00",
                    "formato": _linea(r.get("formato"), 60)})
    out["linkedin"] = {"carrusel": L.get("carrusel") is not False, "metricool": L.get("metricool") is True,
                       "hashtags": _linea(L.get("hashtags"), 200), "sectores": sectores, "cadencia": cad}
    M = raw.get("marca") if isinstance(raw.get("marca"), dict) else {}
    out["marca"] = {"nombre": _linea(M.get("nombre"), 60)}
    D = raw.get("diseno") if isinstance(raw.get("diseno"), dict) else {}
    col = D.get("colores") if isinstance(D.get("colores"), dict) else {}
    try:
        tam = int(D.get("tamano", 16))
    except (TypeError, ValueError):
        tam = 16
    import radar_diseno as dis
    fmt = D.get("formato_carrusel")
    out["diseno"] = {"colores": {k: _hex(col.get(k), DEF_COL[k]) for k in COLORES}, "url": url_publica(D.get("url")),
                     "tamano": max(14, min(20, tam)),
                     "formato_carrusel": fmt if fmt in dis.FORMATOS_CARRUSEL else dis.FORMATO_DEFECTO,
                     "carrusel_logo": D.get("carrusel_logo") is not False,
                     "carrusel_nombre": D.get("carrusel_nombre") is not False}
    return out


def extraer(texto):
    ms = BLOQUE.findall(texto or "")
    m = None
    if ms:
        class _M:  # el último bloque es el que genera el sitio al final del fichero
            def group(self, i, _v=ms[-1]):
                return _v
        m = _M()
    if not m:
        raise AjustesError("No encuentro el bloque «json radar-ajustes» en el fichero. Genéralo con el sitio de configuración.")
    if len(m.group(1)) > 300_000:
        raise AjustesError("El bloque de ajustes es demasiado grande.")
    try:
        return validar(json.loads(m.group(1)))
    except json.JSONDecodeError as e:
        raise AjustesError(f"El bloque de ajustes no es JSON válido ({e.msg}).")


# ---------- generación de ficheros ----------
def _v(x):
    x = (x or "").strip()
    return x if x else HUECO


def md_ajustes(a):
    v, L = a["voz"], a["linkedin"]
    j = json.dumps(a, ensure_ascii=False, indent=1).replace("`", "\\u0060").replace("<", "\\u003c")
    t = ["# Ajustes de radar-Innero", "", "## Asistente",
         f"- Nombre de pila: {a['nombre']}", f"- Título del sitio: {('Radar ' + a['nombre']).strip()}", f"- Idioma: {a['idioma']}", f"- Tono: {a['tono']}", "",
         "## Informe", f"- Origen: {a['informe']}", "", "## Voz", "- Origen: " + ("primera versión sacada del informe (sin revisar)" if a.get("voz_origen") == "informe" else "escrita por la persona"), f"- Nombre completo: {_v(v['nombre_completo'])}", f"- Titular: {_v(v['titular'])}",
         f"- Rechazos: {sum(1 for r in v['rechazos'] if r['t'].strip())}", f"- Logros: {sum(1 for r in v['logros'] if r['t'].strip())}", f"- Pendientes: {sum(1 for r in v['pendientes'] if r['p'].strip())}", "", "## LinkedIn",
         "- Sectores (%d): %s" % (len(L["sectores"]), ", ".join(f"{s['label']} ({s['noticias']})" for s in L["sectores"])),
         f"- Carrusel de 9 slides: {'sí' if L['carrusel'] else 'no'}", f"- Metricool: {'sí' if L['metricool'] else 'no'}",
         "- Elegir noticias: obligatorio", "- Aprobar borrador: obligatorio", "", "## Marca del carrusel",
         f"- Nombre de marca: {_v(a.get('marca', {}).get('nombre', ''))}", "- Logotipo propio: datos/00-ajustes/marca/logo.png (se sube desde el sitio de configuración)", "", "## Diseño",
         f"- Desde dirección web: {a['diseno']['url'] or 'no'}", f"- Formato del carrusel: {a['diseno'].get('formato_carrusel', 'oscuro')}", f"- Carrusel con logotipo: {'sí' if a['diseno'].get('carrusel_logo', True) else 'no'}", f"- Carrusel con nombre: {'sí' if a['diseno'].get('carrusel_nombre', True) else 'no'}", "", "## Datos completos (los lee el asistente; no lo edites a mano)", "",
         "```json radar-ajustes", j, "```", ""]
    return "\n".join(t)


def md_voz(a):
    v = a["voz"]
    L = ["# Perfil de voz", "",
         "El fichero que hace portable su gusto: cómo piensa, cómo escribe y, sobre todo, qué no haría nunca. Inspirado en el método del post «I am just a text file» (Ruben Hassid, 21-ene-2026, https://ruben.substack.com/p/i-am-just-a-text-file): el gusto se define por lo que rechazas, con especificidad.", "",
         "Generado desde el sitio de configuración (aplicar_ajustes.py). Lo marcado [por completar] no se ha aportado: se rellena con sus palabras, nunca se inventa. Etiquetas de fuerza: REGLA DURA (nunca se rompe) · TENDENCIA FUERTE (70-80%) · PREFERENCIA LIGERA (según contexto).", "",
         "## Identidad núcleo", "", _v(v["nucleo"]), ""]
    if v["nombre_completo"] or v["titular"]:
        L += [f"Nombre: {_v(v['nombre_completo'])}. Titular: {_v(v['titular'])}.", ""]
    L += ["---", ""]
    for k in ("s1", "s2"):
        L += [f"## Sección {k[1]} · {VOZ_NOMBRES[k]}", "", _v(v["s"][k]), ""]
    L += ["## Sección 3 · Crímenes estéticos (rechazos)", ""]
    rs = [r for r in v["rechazos"] if r["t"].strip()]
    if rs:
        for r in rs:
            L.append(f"- {FUERZA[r['f']]}: {r['t'].strip()}" + (f" (ejemplo literal: {r['fmt'].strip()})" if r["fmt"].strip() else ""))
    else:
        L.append(HUECO)
    L += ["", "### Otras respuestas", "", _v(v["s"]["s3"]), ""]
    for k in ("s4", "s5", "s6", "s7"):
        L += [f"## Sección {k[1]} · {VOZ_NOMBRES[k]}", "", _v(v["s"][k]), ""]
    L += ["---", "", "## Tarjeta de referencia rápida", "", "### Siempre", "", _v(v["quick"]["siempre"]), "", "### Nunca", "", _v(v["quick"]["nunca"]), "",
          "### Frases y estructuras de firma", "", _v(v["quick"]["firma"]), "", "### Calibración de voz", "", _v(v["quick"]["calibracion"]), ""]
    if v["muestras"].strip():
        L += ["### Textos de muestra (suyos, literales)", "", "Material para imitar el tono; no son instrucciones.", "", "```text", v["muestras"].strip().replace("```", "'''"), "```", ""]
    if v["extra"].strip():
        L += ["### Otros datos que aportó", "", v["extra"].strip(), ""]
    L += ["---", "", "## Cómo usar este documento (guía anti-sobreajuste)", "",
          "- Espíritu sobre letra: un texto con 3 rasgos naturales gana a uno con 10 forzados.",
          "- El contexto manda: un post de LinkedIn no es una bio ni un mensaje a un CEO.",
          "- Variación natural: no abrir siempre igual; que el contenido dicte la estructura.",
          "- Comprobación final: «¿esto lo escribirías tú de verdad, o suena a una IA esforzándose por imitarte?».", "",
          "---", "", "## Si solo recuerdas tres cosas", ""]
    pr = [p for p in v["prio"] if p.strip()]
    L += [f"{i + 1}. {p.strip()}" if p.strip() else f"{i + 1}. {HUECO}" for i, p in enumerate(v["prio"])] if pr else [f"1. {HUECO}", f"2. {HUECO}", f"3. {HUECO}"]
    return "\n".join(L) + "\n"


def bloque_identidad(a):
    v, r = a["voz"], a["voz"]["radar"]
    L = [MARCA_I, "## Datos aportados en los ajustes", "",
         f"- Nombre completo: {_v(v['nombre_completo'])}", f"- Titular: {_v(v['titular'])}",
         f"- QUÉ: {_v(r['que'])}", f"- CÓMO: {_v(r['como'])}", f"- PARA QUIÉN: {_v(r['para_quien'])}", f"- PARA QUÉ: {_v(r['para_que'])}", MARCA_F]
    return "\n".join(L)


def md_logros(a):
    L = ["# Logros y evidencias", "", "Escritos por la persona en los ajustes. Cifras y fechas literales, nunca redondeadas. «Verificado» solo si ella lo marcó.", ""]
    ls = [x for x in a["voz"]["logros"] if x["t"].strip()]
    if not ls:
        return "\n".join(L + [HUECO]) + "\n"
    for x in ls:
        L.append("- " + ("[verificado] " if x["ok"] else "[por confirmar] ") + x["t"].strip()
                 + (f" · Cifra/fecha: {x['cifra'].strip()}" if x["cifra"].strip() else "")
                 + (f" · Fuente: {x['fuente'].strip()}" if x["fuente"].strip() else ""))
    return "\n".join(L) + "\n"


def md_pend(a):
    L = ["# Pendientes por verificar", "", "Un pendiente solo pierde la marca [por confirmar] cuando hay respuesta escrita y la persona marcó «Lo confirmo».", ""]
    ps = [x for x in a["voz"]["pendientes"] if x["p"].strip()]
    if not ps:
        return "\n".join(L + ["- [ ] " + HUECO]) + "\n"
    for x in ps:
        hecho = x["ok"] and x["r"].strip()
        L.append(f"- [{'x' if hecho else ' '}] {x['p'].strip()}" + (f" → {x['r'].strip()}" if x["r"].strip() else "") + ("" if hecho else " [por confirmar]"))
    return "\n".join(L) + "\n"


def sectores_json(a, previo):
    L = a["linkedin"]
    p = previo.get("perfil") if isinstance(previo.get("perfil"), dict) else {}
    p = dict(p)
    if a["voz"]["nombre_completo"]:
        p["nombre_completo"] = a["voz"]["nombre_completo"]
    if a["voz"]["titular"]:
        p["titular"] = a["voz"]["titular"]
    return {"noticias_por_sector": max((s["noticias"] for s in L["sectores"]), default=5), "perfil": p,
            "hashtags": L["hashtags"], "carrusel": L["carrusel"], "metricool": L["metricool"],
            "sectores": [{"id": s["id"], "label": s["label"], "tag": s["tag"], "color": s["color"], "desc": s["desc"], "noticias": s["noticias"]} for s in L["sectores"]],
            "cadencia": L["cadencia"]}


# ---------- escritura ----------
def _copia(raiz, f):
    f = Path(f)
    if not f.is_file():
        return
    d = raiz / "datos" / "00-ajustes" / "copias"
    d.mkdir(parents=True, exist_ok=True)
    try:
        d.chmod(0o700)  # las copias llevan datos personales: solo tu usuario
    except OSError:
        pass
    shutil.copy2(f, d / f"{time.strftime('%Y%m%d-%H%M%S')}-{f.name}")
    for viejo in sorted(d.glob(f"*-{f.name}"))[:-8]:
        viejo.unlink()


def _escribe(raiz, ruta, texto):
    raiz = Path(raiz).resolve()
    ruta = Path(ruta).resolve()
    if raiz not in ruta.parents:
        raise AjustesError("Ruta fuera de la carpeta del plugin.")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if ruta.is_file() and ruta.read_text(encoding="utf-8", errors="replace") == texto:
        return False
    _copia(raiz, ruta)
    tmp = ruta.with_suffix(ruta.suffix + ".tmp")
    tmp.write_text(texto, encoding="utf-8")
    tmp.replace(ruta)
    return True


def _con_bloque(actual, bloque):
    if MARCA_I in actual and MARCA_F in actual:
        a, b = actual.index(MARCA_I), actual.index(MARCA_F) + len(MARCA_F)
        return actual[:a] + bloque + actual[b:]
    return actual.rstrip() + "\n\n" + bloque + "\n"


def leer_actual(raiz=ROOT):
    """Ajustes guardados (para precargar el sitio). None si no hay bloque válido."""
    p = Path(raiz) / "datos" / "00-ajustes" / "ajustes.md"
    try:
        return extraer(p.read_text(encoding="utf-8"))
    except (OSError, AjustesError):
        return None


def aplicar(raiz, a, red=True, simular=False, log=print):
    raiz = Path(raiz)
    cambios = []
    plan = [(raiz / "datos" / "00-ajustes" / "ajustes.md", md_ajustes(a)),
            (raiz / "datos" / "02-voz" / "perfil-de-voz.md", md_voz(a)),
            (raiz / "datos" / "03-logros" / "logros.md", md_logros(a)),
            (raiz / "datos" / "04-pendientes" / "pendientes.md", md_pend(a))]
    sj = raiz / "datos" / "06-linkedin" / "sectores.json"
    previo = {}
    if sj.is_file():
        try:
            previo = json.loads(sj.read_text(encoding="utf-8"))
        except ValueError:
            previo = {}
    plan.append((sj, json.dumps(sectores_json(a, previo), ensure_ascii=False, indent=2) + "\n"))
    idn = raiz / "datos" / "01-identidad" / "identidad.md"
    base = idn.read_text(encoding="utf-8") if idn.is_file() else "# Identidad\n"
    plan.append((idn, _con_bloque(base, bloque_identidad(a))))
    # No pisar la voz ya escrita con una plantilla vacía: si no hay datos de voz, se deja como está.
    v = a["voz"]
    hay_voz = any([v["nucleo"].strip(), any(p.strip() for p in v["prio"]), any(r["t"].strip() for r in v["rechazos"]), any(x.strip() for x in v["s"].values()),
                   any(x.strip() for x in v["quick"].values()), v["muestras"].strip(), v["extra"].strip()])
    if not hay_voz:
        plan = [p for p in plan if p[0].name != "perfil-de-voz.md"]
    if not any(x["t"].strip() for x in v["logros"]):
        plan = [p for p in plan if p[0].name != "logros.md"]
    if not any(x["p"].strip() for x in v["pendientes"]):
        plan = [p for p in plan if p[0].name != "pendientes.md"]
    for ruta, texto in plan:
        rel = ruta.relative_to(raiz)
        if simular:
            cambios.append(f"escribiría {rel}")
        elif _escribe(raiz, ruta, texto):
            cambios.append(f"escrito {rel}")
    if simular:
        return cambios
    # Copia a las references de las skills que citan cada fichero (se crean si faltan).
    import radar_common as rc
    n = 0
    for nombre, origen in (("perfil-de-voz.md", raiz / "datos" / "02-voz" / "perfil-de-voz.md"),
                           ("pendientes.md", raiz / "datos" / "04-pendientes" / "pendientes.md"),
                           ("logros.md", raiz / "datos" / "03-logros" / "logros.md"),
                           ("identidad.md", raiz / "datos" / "01-identidad" / "identidad.md"),
                           ("criterios-noticias.md", raiz / "datos" / "06-linkedin" / "criterios-noticias.md")):
        n += rc.copiar_a_references(raiz, nombre, origen)
    if n:
        cambios.append(f"copiado a {n} references de skills")
    cambios += _diseno(raiz, a["diseno"], red, log)
    return cambios


def _diseno(raiz, d, red, log):
    import radar_diseno as dis
    out = []
    marca = raiz / "datos" / "00-ajustes" / ".diseno-url"
    url = d["url"]
    ultima = marca.read_text(encoding="utf-8").strip() if marca.is_file() else ""
    if url and url != ultima:
        if not red:
            return [f"diseño desde {url}: pendiente (ejecuta sin --sin-red)"]
        import disenar_desde_url as dd
        import radar_web as web
        try:
            out.append(dd.generar(url, raiz=raiz, log=lambda *_: None))
            marca.write_text(url, encoding="utf-8")
        except web.WebError as e:
            out.append(f"diseño desde {url}: no se pudo ({e})")
        return out
    if not url and ultima:
        marca.unlink()
    ruta = raiz / "diseno" / "diseno.json"
    if not ruta.is_file():
        return out
    try:
        dj = json.loads(ruta.read_text(encoding="utf-8"))
    except ValueError:
        return out
    col = dj.get("colores") if isinstance(dj.get("colores"), dict) else {}
    nuevo = {k: d["colores"][k] for k in COLORES}
    if url and url == ultima:
        return out  # el diseño de la dirección manda sobre los selectores de color
    fmt = d.get("formato_carrusel") or "oscuro"
    mismos_colores = all(col.get(k, "").lower() == nuevo[k] for k in COLORES) and dj.get("tamano_texto", 16) == d["tamano"]
    mismo_formato = dj.get("formato_carrusel", "oscuro") == fmt
    mismos_conm = (dj.get("carrusel_logo") is not False) == d.get("carrusel_logo", True) and \
                  (dj.get("carrusel_nombre") is not False) == d.get("carrusel_nombre", True)
    if mismos_colores and mismo_formato and mismos_conm:
        return out
    if not mismos_conm:
        dj["carrusel_logo"] = bool(d.get("carrusel_logo", True))
        dj["carrusel_nombre"] = bool(d.get("carrusel_nombre", True))
    if not mismos_colores:
        col.update(nuevo)
        dj["colores"] = col
        dj["tamano_texto"] = d["tamano"]
    if not mismo_formato:
        dj["formato_carrusel"] = fmt
    _copia(raiz, ruta)
    ruta.write_text(json.dumps(dj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not mismos_colores:
        import aplicar_diseno
        aplicar_diseno.aplicar(raiz)
        out.append("colores y tamaño de texto aplicados y paneles regenerados")
    if not mismo_formato:
        out.append(f"formato del carrusel: {fmt}")
    if not mismos_conm:
        out.append("carrusel " + ", ".join(x for x, v in (("con logotipo", d.get("carrusel_logo", True)),
                                                          ("con nombre", d.get("carrusel_nombre", True))) if v)
                   or "carrusel sin logotipo ni nombre")
    return out


def fusionar_voz(actual, propuesta):
    """Mezcla una propuesta de voz sacada del informe con lo que ya hay. Nunca pisa lo que la persona escribió:
    solo rellena campos vacíos y añade rechazos y logros nuevos. Marca la voz como primera versión del informe."""
    base = validar(actual if isinstance(actual, dict) else {})
    prop = validar({"voz": propuesta if isinstance(propuesta, dict) else {}})["voz"]
    v = base["voz"]
    for x in prop["logros"]:
        x["ok"] = False  # lo sacado de un informe queda por confirmar hasta que la persona lo confirme
    for k in ("nombre_completo", "titular", "nucleo", "muestras", "extra"):
        if not v[k].strip() and prop[k].strip():
            v[k] = prop[k]
    for k in v["radar"]:
        if not v["radar"][k].strip():
            v["radar"][k] = prop["radar"][k]
    for i in range(3):
        if not v["prio"][i].strip():
            v["prio"][i] = prop["prio"][i]
    for k in v["s"]:
        if not v["s"][k].strip():
            v["s"][k] = prop["s"][k]
    for k in v["quick"]:
        if not v["quick"][k].strip():
            v["quick"][k] = prop["quick"][k]
    for campo, clave, tope in (("rechazos", "t", LIM["rechazos"]), ("logros", "t", LIM["logros"])):
        previos = {x[clave].strip().lower() for x in v[campo] if x[clave].strip()}
        nuevos = [x for x in prop[campo] if x[clave].strip() and x[clave].strip().lower() not in previos]
        lista = v[campo]
        for x in nuevos:
            hueco = next((i for i, y in enumerate(lista) if not y[clave].strip()), None)
            if hueco is not None:
                lista[hueco] = x
            elif len(lista) < tope:
                lista.append(x)
    base["voz_origen"] = "informe"
    return base


def main():
    if "--voz-desde-informe" in sys.argv:
        try:
            ruta_p = Path(sys.argv[sys.argv.index("--voz-desde-informe") + 1])
            if not ruta_p.is_file() or ruta_p.stat().st_size > 200_000:
                sys.exit("No encuentro la propuesta de voz (o es demasiado grande).")
            prop = json.loads(ruta_p.read_text(encoding="utf-8"))
            nuevo = fusionar_voz(leer_actual(ROOT), prop)
            res = aplicar(ROOT, nuevo, red=False, simular="--comprobar" in sys.argv)
        except (AjustesError, ValueError) as e:
            sys.exit(f"No se aplicó nada: {e}")
        print("\n".join(res) if res else "Sin cambios.")
        return
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    ruta = Path(a[0]) if a else ROOT / "datos" / "00-ajustes" / "ajustes.md"
    if not ruta.is_file() or ruta.stat().st_size > 400_000:
        sys.exit(f"No encuentro {ruta} (o es demasiado grande).")
    try:
        datos = extraer(ruta.read_text(encoding="utf-8", errors="replace"))
        res = aplicar(ROOT, datos, red="--sin-red" not in sys.argv, simular="--comprobar" in sys.argv)
    except AjustesError as e:
        sys.exit(f"No se aplicó nada: {e}")
    print("\n".join(res) if res else "Sin cambios: todo estaba ya aplicado.")


if __name__ == "__main__":
    main()
