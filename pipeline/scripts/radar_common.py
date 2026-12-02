#!/usr/bin/env python3
"""
radar_common.py — Utilidades compartidas del pipeline de LinkedIn del plugin radar-Innero.

Adaptado del repo linkedin-pipeline de Alfonso Sainz de Baranda (Growth4U), licencia MIT.
Cambio principal: ya no depende de Cowork (/sessions/*/mnt). Funciona en cualquier carpeta del
plugin, en el sandbox de ChatGPT o en tu ordenador. Solo usa la biblioteca estándar.

Estructura que espera (raíz = carpeta del plugin):
  datos/00-ajustes/ajustes.md        nombre de pila (para "Radar <nombre>")
  datos/06-linkedin/news/*.json      noticias del batch (un fichero por sector + _meta.json)
  datos/06-linkedin/drafts/d-*.json  borradores
  datos/06-linkedin/sectores.json    sectores a rastrear
"""
import glob
import json
import shutil
import os
import re
import sys
from pathlib import Path


def find_root():
    """Localiza la raíz del plugin (la carpeta que contiene `datos/` y `diseno/`).

    Orden: variable de entorno RADAR_FOLDER; relativa al script (pipeline/scripts/);
    directorio actual y sus ancestros; /mnt/data y subcarpetas (sandbox de ChatGPT).
    """
    env = os.environ.get("RADAR_FOLDER") or os.environ.get("LINKEDIN_PIPELINE_FOLDER")
    if env and os.path.isdir(os.path.join(env, "datos")):
        return Path(env)
    here = Path(__file__).resolve().parent
    cand = here.parent.parent
    if (cand / "datos").is_dir():
        return cand
    cwd = Path.cwd()
    for p in [cwd, *cwd.parents]:
        if (p / "datos" / "06-linkedin").is_dir():
            return p
    for base in ("/mnt/data", "/mnt/user-data"):  # sandbox de ChatGPT: solo hasta 3 niveles, sin recorrer todo el disco
        for pat in ("datos/06-linkedin", "*/datos/06-linkedin", "*/*/datos/06-linkedin"):
            for p in glob.glob(os.path.join(base, pat)):
                return Path(p).parent.parent
    raise RuntimeError(
        "No encuentro la carpeta del plugin. Define RADAR_FOLDER o ejecuta el script desde dentro de la carpeta."
    )


DRAFT_ID_RE = re.compile(r"^d-[A-Za-z0-9][A-Za-z0-9._-]{0,60}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
NAME_RE = re.compile(r"[^\w .'\-]", re.U)


def safe_name(n, maxlen=40):
    """Nombre de pila saneado: letras, números, espacio, punto, apóstrofo y guion. Evita inyección en HTML/JS."""
    return NAME_RE.sub("", str(n or "")).strip()[:maxlen]


def valid_draft(d):
    """Un borrador solo se procesa si su id, fecha y hora tienen forma segura (el id acaba en nombres de fichero)."""
    if not isinstance(d, dict) or not DRAFT_ID_RE.match(str(d.get("id", ""))):
        return False
    if d.get("date") and not DATE_RE.match(str(d["date"])):
        return False
    if d.get("time") and not TIME_RE.match(str(d["time"])):
        return False
    return True


def pipeline_dirs(root):
    base = Path(root) / "datos" / "06-linkedin"
    return {
        "base": base,
        "news": base / "news",
        "drafts": base / "drafts",
        "sectores": base / "sectores.json",
        "published_pdfs": base / "publicados",
    }


def read_nombre(root):
    """Nombre de pila para el título "Radar <nombre>". Sale de datos/00-ajustes/ajustes.md."""
    p = Path(root) / "datos" / "00-ajustes" / "ajustes.md"
    if p.is_file():
        m = re.search(r"^\s*-?\s*\**Nombre de pila\**\s*:\s*(.+?)\s*$", p.read_text(encoding="utf-8"), re.M | re.I)
        if m and m.group(1).strip() and "[por completar]" not in m.group(1):
            return safe_name(m.group(1))
    return ""


def read_version(root):
    """Version del plugin: la unica fuente es .claude-plugin/plugin.json (campo version)."""
    try:
        v = json.loads((Path(root) / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("version", "")
    except Exception:
        v = ""
    return v if re.fullmatch(r"\d+\.\d+\.\d+", str(v)) else "?"


def titulo(root):
    return ("Radar " + read_nombre(root)).strip()


MARCA_LOGO = Path("datos") / "00-ajustes" / "marca" / "logo.png"


def skills_que_mencionan(root, nombre_fichero):
    """Skills cuyo SKILL.md cita ese fichero de references/: son las destinatarias de su copia."""
    out = []
    for sk in sorted((Path(root) / "skills").glob("*/SKILL.md")):
        try:
            if nombre_fichero in sk.read_text(encoding="utf-8", errors="replace"):
                out.append(sk.parent)
        except OSError:
            pass
    return out


def copiar_a_references(root, nombre_fichero, origen):
    """Copia un fichero de datos/ a references/ de las skills que lo citan, creando la carpeta si falta.
    Devuelve cuántas copias se han escrito o actualizado."""
    origen = Path(origen)
    if not origen.is_file():
        return 0
    n = 0
    for sk in skills_que_mencionan(root, nombre_fichero):
        ref = sk / "references" / nombre_fichero
        ref.parent.mkdir(parents=True, exist_ok=True)
        if not ref.is_file() or ref.read_bytes() != origen.read_bytes():
            shutil.copyfile(origen, ref)
            n += 1
    return n


def sincronizar_skills(root, log=print):
    """Deja en las references de cada skill las copias de tus datos que esa skill cita:
    informe activo, identidad, voz, logros, pendientes y criterios de noticias."""
    import radar_informe as inf
    root = Path(root)
    total = 0
    quien, n = inf.sincronizar(root)
    total += n
    for nombre, rel in (("identidad.md", "datos/01-identidad/identidad.md"),
                        ("perfil-de-voz.md", "datos/02-voz/perfil-de-voz.md"),
                        ("logros.md", "datos/03-logros/logros.md"),
                        ("pendientes.md", "datos/04-pendientes/pendientes.md"),
                        ("criterios-noticias.md", "datos/06-linkedin/criterios-noticias.md")):
        total += copiar_a_references(root, nombre, root / rel)
    log(f"References de las skills al día ({total} copias; informe: {quien}).")
    return total


def marca_carrusel(root):
    """Marca del carrusel elegida en el sitio de configuración: nombre y logotipo propios.
    Devuelve {"nombre": str, "logo": Path|None}; vacío/None si la persona no la ha puesto."""
    nombre = ""
    p = Path(root) / "datos" / "00-ajustes" / "ajustes.md"
    try:
        m = re.search(r"```json radar-ajustes\s*(.*?)```", p.read_text(encoding="utf-8"), re.S)
        if m:
            mj = json.loads(m.group(1))
            if isinstance(mj.get("marca"), dict):
                nombre = str(mj["marca"].get("nombre") or "").strip()[:60]
    except Exception:  # noqa: BLE001
        nombre = ""
    logo = Path(root) / MARCA_LOGO
    return {"nombre": nombre, "logo": logo if logo.is_file() else None}


def guardar_marca_logo(root, datos_b64):
    """Guarda el logotipo del carrusel subido desde el sitio. datos_b64 vacío lo borra.
    Valida con Pillow (PNG, JPEG o WebP, máx. 8 MP), normaliza a PNG RGBA de 512 px de alto.
    Devuelve un mensaje para la persona; lanza ValueError con un motivo entendible."""
    logo = Path(root) / MARCA_LOGO
    if not datos_b64:
        if logo.is_file():
            logo.unlink()
        return "Logotipo quitado: el carrusel vuelve al de Innero."
    import base64
    import binascii
    import io
    try:
        crudo = base64.b64decode(str(datos_b64), validate=True)
    except (binascii.Error, ValueError):
        raise ValueError("El archivo no llegó bien. Prueba a subirlo otra vez.")
    try:
        from PIL import Image
    except ImportError:
        raise ValueError("Falta Pillow en este ordenador (pip install pillow).")
    try:
        im = Image.open(io.BytesIO(crudo))
        if im.format not in ("PNG", "JPEG", "WEBP"):
            raise ValueError("Vale un PNG, un JPEG o un WebP; ese formato no.")
        # dimensiones ANTES de decodificar: una imagen trucada y enorme no se llega a abrir
        if im.width * im.height > 8_000_000 or min(im.width, im.height) < 8:
            raise ValueError("La imagen es demasiado grande o demasiado pequeña para un logotipo.")
        im.load()
    except ValueError:
        raise
    except Exception:  # noqa: BLE001
        raise ValueError("Ese archivo no es una imagen que pueda leer. Vale un PNG, un JPEG o un WebP.")
    im = im.convert("RGBA")
    if im.height > 512:
        im = im.resize((max(1, int(im.width * 512 / im.height)), 512), Image.LANCZOS)
    logo.parent.mkdir(parents=True, exist_ok=True)
    im.save(str(logo), "PNG")
    return "Logotipo guardado: los próximos carruseles salen con tu marca."


def load_sectors(root):
    """Configuración del pipeline (sectores, cadencia, perfil). Devuelve un dict; {} si no existe."""
    p = pipeline_dirs(root)["sectores"]
    if p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return {}


def load_news(root):
    """Devuelve {sector_id: json, '_meta': json}. Lee todos los .json de news/ (sin lista fija)."""
    out = {}
    d = pipeline_dirs(root)["news"]
    if not d.is_dir():
        return out
    for f in sorted(d.glob("*.json")):
        try:
            out[f.stem] = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            print(f"AVISO: json roto {f}: {e}", file=sys.stderr)
    return out


def load_drafts(root):
    d = pipeline_dirs(root)["drafts"]
    out = []
    if not d.is_dir():
        return out
    for f in sorted(d.glob("d-*.json")):
        try:
            j = json.loads(f.read_text(encoding="utf-8"))
            if not valid_draft(j) or f.stem != j["id"]:
                print(f"AVISO: borrador ignorado (id/fecha/hora no válidos o id distinto del nombre del fichero): {f.name}", file=sys.stderr)
                continue
            j["_path"] = str(f)
            out.append(j)
        except Exception as e:  # noqa: BLE001
            print(f"AVISO: json roto {f}: {e}", file=sys.stderr)
    out.sort(key=lambda x: (x.get("date") or "9999", x.get("time") or ""))
    return out


def save_draft(draft):
    path = draft.get("_path")
    if not path:
        return
    clean = {k: v for k, v in draft.items() if k != "_path"}
    Path(path).write_text(json.dumps(clean, ensure_ascii=False, indent=2), encoding="utf-8")
