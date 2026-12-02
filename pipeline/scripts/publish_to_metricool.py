#!/usr/bin/env python3
"""
publish_to_metricool.py — Módulo de bajo nivel para programar carruseles de LinkedIn en Metricool.

Adaptado del repo linkedin-pipeline de Alfonso Sainz de Baranda (Growth4U), licencia MIT.
Mismas cinco funciones públicas que el original, con un cambio: el carrusel se dibuja con
render_carousel.py (Pillow, diseño Innero) en lugar de HTML + Playwright, así no necesita navegador.

  load_env()             lee config/.env (o variables de entorno)
  render_carousel_pngs() dibuja los PNG de cada slide del borrador
  pngs_to_carousel_pdf() junta los PNG en un PDF
  encode_pdf_base64()    base64 del PDF para la API
  schedule_post()        POST a Metricool /api/v1/scheduler/posts

REGLA DEL PLUGIN: la clave de la API nunca se pide por chat ni se guarda en el plugin. Vive en un .env
local (que .gitignore excluye) o en las variables de entorno de tu ordenador.

CÓMO ENCONTRAR LAS CREDENCIALES (plan Advanced o Custom de Metricool)
  1. METRICOOL_TOKEN    app.metricool.com > Ajustes > API > generar token.
  2. METRICOOL_USER_ID  URL del panel: app.metricool.com/?id=XXXXXXX&blogId=YYYYYYY  -> XXXXXXX
  3. METRICOOL_BLOG_ID  el YYYYYYY de la misma URL (el blog del perfil de LinkedIn).
  Alternativa: `python3 publish_to_metricool.py --list-profiles` lista los blogs de tu token.

DEPENDENCIAS:  pip install pillow requests

USO suelto (depurar):
  python3 publish_to_metricool.py --test-credentials
  python3 publish_to_metricool.py --list-profiles
  python3 publish_to_metricool.py --render-only ruta/draft.json --out-dir /tmp/prueba
"""
import argparse
import base64
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

METRICOOL_API_BASE = "https://app.metricool.com/api/v1"
METRICOOL_SCHEDULER_PATH = "/scheduler/posts"
METRICOOL_PROFILES_PATH = "/admin/simpleProfiles"
DEFAULT_TIMEZONE = "Europe/Madrid"


def load_env(env_path=None):
    """Lee el .env (o las variables de entorno) y devuelve un dict con la configuración."""
    keys = ["METRICOOL_TOKEN", "METRICOOL_USER_ID", "METRICOOL_BLOG_ID", "METRICOOL_TIMEZONE"]
    config = {}
    candidates = []
    if env_path:
        candidates.append(Path(env_path))
    candidates += [HERE.parent / "config" / ".env", HERE / ".env"]  # no se lee .env del directorio actual: podría ser ajeno
    for c in candidates:
        if c.is_file():
            try:
                if os.name == "posix" and c.stat().st_mode & 0o077:
                    print(f"AVISO: {c} es legible por otros usuarios. Ejecuta: chmod 600 {c}", file=sys.stderr)
            except OSError:
                pass
            for line in c.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                config[k.strip()] = v.strip().strip('"').strip("'")
            break
    for k in keys:  # las variables de entorno completan o pisan
        if os.environ.get(k):
            config[k] = os.environ[k]
    missing = [k for k in keys[:3] if not config.get(k)]
    if missing:
        raise RuntimeError(f"Faltan en el .env o en el entorno: {missing}. Mira las instrucciones al inicio de este fichero.")
    config.setdefault("METRICOOL_TIMEZONE", DEFAULT_TIMEZONE)
    return config


def render_carousel_pngs(draft, out_dir, titulo="Radar", marca=None):
    from render_carousel import render
    return render(draft, out_dir, titulo=titulo, marca=marca)


def pngs_to_carousel_pdf(png_paths, pdf_path):
    """Junta N PNG en un PDF de N páginas (carrusel de LinkedIn: hasta 10 páginas del mismo tamaño)."""
    from PIL import Image
    if not png_paths:
        raise ValueError("png_paths vacío: no hay slides")
    imgs = [Image.open(p).convert("RGB") for p in png_paths]
    Path(pdf_path).parent.mkdir(parents=True, exist_ok=True)
    imgs[0].save(str(pdf_path), save_all=True, append_images=imgs[1:], format="PDF", resolution=96.0)
    return str(pdf_path)


def encode_pdf_base64(pdf_path):
    return base64.b64encode(Path(pdf_path).read_bytes()).decode("ascii")


def schedule_post(text, pdf_b64, publication_dt, config, providers=None):
    """Programa un post en Metricool con el carrusel PDF como media. Devuelve la respuesta de la API."""
    import requests
    providers = providers or ["linkedin"]
    iso = publication_dt if isinstance(publication_dt, str) else publication_dt.strftime("%Y-%m-%dT%H:%M:%S")
    payload = {
        "providers": [{"network": p} for p in providers],
        "text": text,
        "publicationDate": {"dateTime": iso, "timezone": config.get("METRICOOL_TIMEZONE", DEFAULT_TIMEZONE)},
        "media": [{"name": "carousel.pdf", "data": pdf_b64}],
        "draft": False,
        "autoPublish": True,
    }
    resp = requests.post(
        METRICOOL_API_BASE + METRICOOL_SCHEDULER_PATH,
        headers={"X-Mc-Auth": config["METRICOOL_TOKEN"], "Content-Type": "application/json"},
        params={"userId": config["METRICOOL_USER_ID"], "blogId": config["METRICOOL_BLOG_ID"]},
        json=payload,
        timeout=60,
        allow_redirects=False,
    )
    _check(resp)
    return resp.json()


def _check(resp):
    """Como raise_for_status, pero sin volcar cabeceras ni cuerpo completo (nada de token en logs)."""
    if resp.status_code >= 400:
        raise RuntimeError(f"Metricool respondió HTTP {resp.status_code}" + (" (credenciales inválidas: no se reintenta)" if resp.status_code in (401, 403) else ""))


def list_profiles(config):
    import requests
    resp = requests.get(
        METRICOOL_API_BASE + METRICOOL_PROFILES_PATH,
        headers={"X-Mc-Auth": config["METRICOOL_TOKEN"]},
        params={"userId": config["METRICOOL_USER_ID"]},
        timeout=30,
        allow_redirects=False,
    )
    _check(resp)
    return resp.json()


def test_credentials(config):
    try:
        profiles = list_profiles(config)
        print(f"OK. Credenciales válidas, {len(profiles)} blogs accesibles:")
        for p in profiles[:10]:
            print(f"  - {p.get('label', '?')} (blogId={p.get('id', '?')})")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"Credenciales fallidas: {e}", file=sys.stderr)
        return False


def main():
    ap = argparse.ArgumentParser(description="Ayudas de bajo nivel para Metricool")
    ap.add_argument("--list-profiles", action="store_true")
    ap.add_argument("--test-credentials", action="store_true")
    ap.add_argument("--render-only", metavar="DRAFT_JSON")
    ap.add_argument("--out-dir", default="/tmp/radar-prueba")
    a = ap.parse_args()
    if a.test_credentials or a.list_profiles:
        cfg = load_env()
        if a.test_credentials:
            sys.exit(0 if test_credentials(cfg) else 1)
        print(json.dumps(list_profiles(cfg), indent=2, ensure_ascii=False))
        return
    if a.render_only:
        d = json.loads(Path(a.render_only).read_text(encoding="utf-8"))
        out = render_carousel_pngs(d, a.out_dir)
        print(f"OK: {len(out)} PNG en {a.out_dir}")
        return
    ap.print_help()
    sys.exit(1)


if __name__ == "__main__":
    main()
