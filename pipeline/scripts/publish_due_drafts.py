#!/usr/bin/env python3
"""
publish_due_drafts.py — Orquestador de publicación diaria del pipeline de LinkedIn.

Adaptado del repo linkedin-pipeline de Alfonso Sainz de Baranda (Growth4U), licencia MIT.

Cada ejecución:
  1. Lee datos/06-linkedin/drafts/d-*.json con date <= hoy y published=false.
  2. Para cada borrador APROBADO: dibuja el carrusel (PNG), arma el PDF y, si hay credenciales de
     Metricool, lo programa y marca published=true con el id de Metricool. Si NO hay credenciales,
     deja el paquete listo para programar desde el navegador (preparar_publicacion.py) y lo lista
     como ready_manual: el asistente lo PROGRAMA en LinkedIn con fecha y hora o te entrega PDF y texto.
  3. Los borradores con fecha de hoy sin aprobar NO se publican: se listan como pendientes de tu OK.
  4. Imprime un resumen JSON (published, errors, ready_manual, waiting_approval, skipped).

Uso:
  python3 publish_due_drafts.py --confirm-publish   programa en Metricool lo aprobado y vencido
  python3 publish_due_drafts.py --dry-run           simula: genera los PDF pero no llama a Metricool
  (sin --dry-run ni --confirm-publish el script no envía nada)
  python3 publish_due_drafts.py --date 2026-12-03
"""
import argparse
import json
import sys
import tempfile
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import radar_common as rc  # noqa: E402


def filter_pending(drafts, target_date):
    ready, waiting, done = [], [], []
    for d in drafts:
        if d.get("published"):
            done.append(d)
            continue
        dd = d.get("date") or ""
        if not dd or dd > target_date:
            continue
        (ready if d.get("approved") is True else waiting).append(d)
    return {"ready": ready, "waiting": waiting, "already_published": done}


def publish_one(draft, root, config, dry_run=False):
    from publish_to_metricool import (render_carousel_pngs, pngs_to_carousel_pdf, encode_pdf_base64, schedule_post)

    did = draft.get("id", "sin-id")
    titulo = rc.titulo(root)
    work = Path(tempfile.mkdtemp(prefix=f"radar_{did}_"))
    pngs = render_carousel_pngs(draft, work / "pngs", titulo=titulo, marca=rc.marca_carrusel(root))
    pdf_dir = rc.pipeline_dirs(root)["published_pdfs"]
    pdf_dir.mkdir(parents=True, exist_ok=True)
    pdf = pdf_dir / f"{did}.pdf"
    pngs_to_carousel_pdf(pngs, pdf)
    if dry_run:
        return {"id": did, "status": "dry_run", "pdf": str(pdf)}
    if draft.get("approved") is not True or draft.get("published"):
        return {"id": did, "status": "error", "error": "borrador no aprobado o ya publicado"}
    if len(text_len := (draft.get("postText") or "")) > 3000:
        return {"id": did, "status": "error", "error": "postText supera 3000 caracteres (límite de LinkedIn)"}
    text = (draft.get("postText") or "").strip()
    if not text:
        return {"id": did, "status": "error", "error": "postText vacío"}
    when = f"{draft['date']}T{draft.get('time') or '09:00'}:00"
    res = schedule_post(text, encode_pdf_base64(pdf), when, config)
    data = res.get("data", res)
    draft["published"] = True
    draft["publishedAt"] = datetime.now().isoformat(timespec="seconds")
    draft["metricoolId"] = data.get("id")
    draft["carouselPdf"] = str(pdf)
    rc.save_draft(draft)
    return {"id": did, "status": "ok", "metricool_id": data.get("id"), "pdf": str(pdf)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--date")
    ap.add_argument("--confirm-publish", action="store_true", help="necesario para llamar de verdad a Metricool")
    a = ap.parse_args()
    if not a.dry_run and not a.confirm_publish:
        print("Sin --confirm-publish solo simulo (--dry-run). Para programar de verdad añade --confirm-publish.", file=sys.stderr)
        a.dry_run = True
    if a.date and not rc.DATE_RE.match(a.date):
        sys.exit("--date debe tener la forma AAAA-MM-DD")
    target = a.date or date.today().isoformat()
    root = rc.find_root()
    config = {"METRICOOL_TIMEZONE": "Europe/Madrid"}
    manual = False
    if not a.dry_run:
        try:
            from publish_to_metricool import load_env
            config = load_env()
        except RuntimeError:
            manual = True  # sin Metricool: se deja listo el paquete para publicar desde el navegador
            print("Sin credenciales de Metricool: preparo el paquete para publicar desde el navegador (vía manual).", file=sys.stderr)
    drafts = rc.load_drafts(root)
    b = filter_pending(drafts, target)
    print(f"{titulo_line(root)} · fecha {target} · {len(drafts)} borradores · {len(b['ready'])} listos · "
          f"{len(b['waiting'])} esperando tu OK · {len(b['already_published'])} ya publicados", file=sys.stderr)
    result = {
        "published": [], "errors": [], "ready_manual": [],
        "waiting_approval": [{"id": w.get("id"), "time": w.get("time"), "title": w.get("title")} for w in b["waiting"]],
        "skipped": len(b["already_published"]),
    }
    for d in b["ready"]:
        try:
            if manual:
                import preparar_publicacion as pp
                result["ready_manual"].append(pp.preparar(d, root))
            else:
                r = publish_one(d, root, config, dry_run=a.dry_run)
                (result["published"] if r["status"] in ("ok", "dry_run") else result["errors"]).append(r)
        except Exception as e:  # noqa: BLE001
            result["errors"].append({"id": d.get("id"), "status": "error", "error": str(e)})
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return result


def titulo_line(root):
    return rc.titulo(root)


if __name__ == "__main__":
    main()
