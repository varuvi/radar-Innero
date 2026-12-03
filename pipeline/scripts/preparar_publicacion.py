#!/usr/bin/env python3
"""
preparar_publicacion.py — Publicar sin Metricool: deja listo el paquete de un borrador aprobado
para programarlo en LinkedIn desde el navegador (lo programa el asistente con fecha y hora, o la persona lo sube).

Qué genera en datos/06-linkedin/publicados/<id-del-borrador>/ (carpeta local, nunca se sube a GitHub):
  <id>.pdf             el carrusel: LinkedIn lo admite como "documento" y cada página es una lámina
  texto-del-post.md    el texto del post, listo para copiar y pegar
  como-publicar.txt    los pasos en palabras sencillas (para la persona; el asistente sigue la tarea 02)

No llama a internet ni a ninguna API. No aprueba borradores ni los marca como publicados:
eso sigue siendo decisión de la persona. Solo prepara el paquete.

Uso:
  python3 preparar_publicacion.py                 # todos los aprobados con fecha de hoy o vencida
  python3 preparar_publicacion.py d-XXXX          # un borrador concreto (por id o ruta al .json)
  python3 preparar_publicacion.py --date 2026-12-03
Sale con 1 si ningún paquete queda listo por errores.
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import radar_common as rc  # noqa: E402

PASOS = """Tu post de LinkedIn está listo. Son 5 pasos y los haces tú: nada sale sin ti.

1. Abre linkedin.com y pulsa «Crear una publicación».
2. Copia el texto del fichero texto-del-post.md (esta misma carpeta) y pégalo.
3. Pulsa el botón de adjuntar documento y sube el PDF de esta carpeta:
   cada página del PDF es una lámina del carrusel.
4. Revisa que las láminas se ven bien (pásalas todas).
5. Pulsa el reloj «Programar», elige la fecha y la hora que quieras y confirma con «Programar».
   No pulses «Publicar»: programado sale solo el día y la hora elegidos.

Si prefieres que lo programe tu asistente, dile: «prográmame el post en LinkedIn» y dale la fecha y la hora.
"""


def preparar(draft, root, titulo=None):
    """Genera el paquete de un borrador. Devuelve un dict con las rutas; lanza ValueError si falta algo."""
    from publish_to_metricool import render_carousel_pngs, pngs_to_carousel_pdf
    did = str(draft.get("id") or "sin-id")
    if not rc.DATE_RE.match(str(draft.get("date") or "0000-00-00")) and not draft.get("date"):
        raise ValueError("el borrador no tiene fecha (es del backlog): ponle fecha antes de publicarlo")
    text = (draft.get("postText") or "").strip()
    if not text:
        raise ValueError("postText vacío")
    if len(text) > 3000:
        raise ValueError("postText supera 3000 caracteres (límite de LinkedIn)")
    if not (draft.get("slides") or []):
        raise ValueError("el borrador no tiene carrusel (slides)")
    out = rc.pipeline_dirs(root)["published_pdfs"] / did
    out.mkdir(parents=True, exist_ok=True)
    pngs = render_carousel_pngs(draft, out / "pngs", titulo=rc.titulo(root) if titulo is None else titulo,
                               marca=rc.marca_carrusel(root))
    if len(pngs) != len(draft["slides"]):
        raise ValueError(f"se dibujaron {len(pngs)} láminas y el borrador tiene {len(draft['slides'])}")
    pdf = pngs_to_carousel_pdf(pngs, out / f"{did}.pdf")
    (out / "texto-del-post.md").write_text(text + "\n", encoding="utf-8")
    (out / "como-publicar.txt").write_text(PASOS, encoding="utf-8")
    return {"id": did, "status": "listo", "carpeta": str(out), "pdf": str(pdf),
            "texto": str(out / "texto-del-post.md"), "laminas": len(pngs)}


def _elegir(drafts, objetivo, target):
    if objetivo:
        sel = [d for d in drafts if str(d.get("id")) == objetivo or str(d.get("_path", "")) == objetivo]
        if not sel:
            p = Path(objetivo)
            if p.is_file():
                d = json.loads(p.read_text(encoding="utf-8"))
                if not rc.valid_draft(d):
                    sys.exit(f"El borrador {objetivo} no tiene un id válido: no lo preparo.")
                sel = [d]
        if not sel:
            sys.exit(f"No encuentro el borrador {objetivo}")
        return sel, []
    listos, esperando = [], []
    for d in drafts:
        if d.get("published"):
            continue
        dd = d.get("date") or ""
        if not dd or dd > target:
            continue
        (listos if d.get("approved") is True else esperando).append(d)
    return listos, esperando


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("borrador", nargs="?", help="id del borrador o ruta a su .json (sin él: los aprobados de hoy o vencidos)")
    ap.add_argument("--date")
    a = ap.parse_args()
    if a.date and not rc.DATE_RE.match(a.date):
        sys.exit("--date debe tener la forma AAAA-MM-DD")
    target = a.date or date.today().isoformat()
    root = rc.find_root()
    drafts = rc.load_drafts(root)
    sel, esperando = _elegir(drafts, a.borrador, target)
    res = {"listos": [], "errores": [],
           "esperando_aprobacion": [{"id": w.get("id"), "title": w.get("title")} for w in esperando]}
    for d in sel:
        try:
            res["listos"].append(preparar(d, root))
        except Exception as e:  # noqa: BLE001
            res["errores"].append({"id": d.get("id"), "error": str(e)})
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 1 if res["errores"] and not res["listos"] else 0


if __name__ == "__main__":
    sys.exit(main())
