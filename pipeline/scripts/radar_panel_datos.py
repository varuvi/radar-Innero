#!/usr/bin/env python3
"""
radar_panel_datos.py — Lee datos/panel-radar.json y devuelve los fragmentos HTML/JS
que build_panel_radar.py inserta en panel-radar.template.html.

Nada se inventa: si el fichero no existe, no es JSON válido o una sección está
vacía, el panel muestra estados «[por completar]», nunca datos de relleno.
Todo texto se escapa como HTML antes de insertarse; los números se validan.
"""
import html
import json
import math
from pathlib import Path

CX, CY = 200.0, 175.0   # centro del radar en el SVG
R_POR_UNIDAD = 29.5     # escala: 4.0 -> radio 118 (anillo exterior)
ESCALA_MAX = 5.0        # frenos: 0 a 5

EJES_DEFECTO = ["Relevancia", "Audiencias", "Diferencial", "Networking", "Comunicación"]


def e(s):
    return html.escape(str(s), quote=True)


def num(v, lo=0.0, hi=5.0):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(f) or f < lo or f > hi:
        return None
    return f


def fmt(v):
    s = ("%g" % v).replace(".", ",")
    return s


def _punto(i, r):
    # eje 0 arriba; sentido horario; 72 grados por eje
    a = math.radians(90 - i * 72)
    return CX + r * math.cos(a), CY - r * math.sin(a)


def _poligono(valores):
    pts = []
    for i, v in enumerate(valores):
        x, y = _punto(i, max(0.0, v) * R_POR_UNIDAD)
        pts.append(f"{x:.1f},{y:.1f}")
    return " ".join(pts)


def cargar(root):
    p = Path(root) / "datos" / "panel-radar.json"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def tokens(root):
    d = cargar(root)
    t = {}
    stats = d.get("stats") if isinstance(d.get("stats"), dict) else {}
    claves_ok, claves_total = num(stats.get("claves_ok"), 0, 99), num(stats.get("claves_total"), 0, 99)
    acciones = num(stats.get("acciones"), 0, 99)
    t["__STATS_HTML__"] = (
        '<div class="ix-stat"><b>5</b><span>ejes del radar</span></div>'
        + (f'<div class="ix-stat"><b>{int(claves_ok)}<i>/{int(claves_total)}</i></b><span>claves en verde</span></div>'
           if claves_ok is not None and claves_total else
           '<div class="ix-stat"><b>—</b><span>claves por registrar</span></div>')
        + (f'<div class="ix-stat"><b>{int(acciones)}</b><span>acciones en tu plan</span></div>' if acciones is not None
           else '<div class="ix-stat"><b>—</b><span>acciones por definir</span></div>'))

    radar = d.get("radar") if isinstance(d.get("radar"), dict) else {}
    ejes = [x for x in (radar.get("ejes") or []) if isinstance(x, dict)
            and num(x.get("antes")) is not None and num(x.get("ahora")) is not None]
    t["__RADAR_H2__"] = e(radar.get("titulo") or "Tu radar de marca personal.")
    if ejes:
        t["__RADAR_SUB__"] = e(radar.get("nota") or "Valores de tu informe: situación de partida y actual.")
        antes = [num(x["antes"]) for x in ejes]
        ahora = [num(x["ahora"]) for x in ejes]
        t["__RADAR_ANTES__"] = _poligono(antes)
        circ = "".join(
            f'<circle cx="{_punto(i, ahora[i] * R_POR_UNIDAD)[0]:.1f}" cy="{_punto(i, ahora[i] * R_POR_UNIDAD)[1]:.1f}" r="5" fill="#a1dfb3" stroke="#0e2b15" stroke-width="2"/>'
            for i in range(len(ahora)))
        t["__RADAR_AHORA__"] = (f'<polygon points="{_poligono(ahora)}" fill="url(#ixg)" stroke="#46c368" '
                                f'stroke-width="3" stroke-linejoin="round"/>{circ}')
        t["__EJES_HTML__"] = "".join(
            f'<div class="ix-eje"><b>{e(x.get("label") or EJES_DEFECTO[i % 5])}</b>'
            f'<span><s>{fmt(num(x["antes"]))}</s>→ {fmt(num(x["ahora"]))}</span></div>'
            for i, x in enumerate(ejes))
        t["__RADAR_NOTA__"] = e("Lectura aproximada del gráfico RADAR de tu informe de Innero Impacto (el informe no da cifras exactas).")
    else:
        cero = _poligono([0, 0, 0, 0, 0])
        t["__RADAR_SUB__"] = e("Aún sin valores: aparecen cuando tu identidad esté montada desde tu informe. "
                               "Cambia la vista para comparar antes y ahora.")
        t["__RADAR_ANTES__"] = cero
        t["__RADAR_AHORA__"] = f'<polygon points="{cero}" fill="url(#ixg)" stroke="#46c368" stroke-width="3" stroke-linejoin="round"/>'
        t["__EJES_HTML__"] = "".join(
            f'<div class="ix-eje"><b>{e(n)}</b><span>[por completar]</span></div>' for n in EJES_DEFECTO)
        t["__RADAR_NOTA__"] = e("Sin datos todavía: tus valores se toman de tu informe, nunca se inventan.")

    grid = d.get("grid") if isinstance(d.get("grid"), dict) else {}
    for clave, tok in (("que", "__GRID_QUE__"), ("para_quien", "__GRID_PARA_QUIEN__"), ("como", "__GRID_COMO__"),
                       ("para_que", "__GRID_PARA_QUE__"), ("ods", "__GRID_ODS__")):
        t[tok] = e(grid.get(clave) or "[por completar desde tu informe]")

    ESTADO = {"verde": ("ok", "✓", "Verde"), "amarillo": ("pend", "!", "Amarillo"), "rojo": ("pend", "×", "Rojo")}
    claves = [x for x in (d.get("claves") or []) if isinstance(x, dict) and x.get("nombre")]
    t["__CLAVES_H2__"] = e("Las 5 claves de tu marca personal." if claves else "Las 5 claves, por registrar.")
    if claves:
        t["__CLAVES_HTML__"] = "".join(
            f'<div class="ix-clave {ESTADO.get(x.get("estado"), ("pend", "·", "Sin registrar"))[0]}">'
            f'<div class="dot">{ESTADO.get(x.get("estado"), ("pend", "·", ""))[1]}</div>'
            f'<h3>{e(x["nombre"])}</h3><p>{e(x.get("nota") or "")}</p>'
            f'<small>{ESTADO.get(x.get("estado"), ("", "", "Sin registrar"))[2]}</small></div>'
            for x in claves)
    else:
        t["__CLAVES_HTML__"] = "".join(
            f'<div class="ix-clave pend"><div class="dot">·</div><h3>Clave {i}</h3>'
            f'<p>[por completar desde tu informe]</p><small>Sin registrar</small></div>' for i in range(1, 6))

    frenos = d.get("frenos") if isinstance(d.get("frenos"), dict) else {}
    items = [x for x in (frenos.get("items") or []) if isinstance(x, dict) and x.get("nombre")
             and num(x.get("antes")) is not None and num(x.get("ahora")) is not None]
    t["__FRENOS_H2__"] = e("Tus frenos, antes y ahora." if items else "Tus frenos, por registrar.")
    t["__FRENOS_SUB__"] = e(frenos.get("nota") or
                            ("Intensidad de cada freno, de 0 a 5, antes y ahora." if items
                             else "Intensidad de cada freno, de 0 a 5. Aún sin datos: se toman de tu informe."))
    if items:
        t["__FRENOS_HTML__"] = "".join(
            f'<div class="ix-fr"><b>{e(x["nombre"])}</b><div class="ix-tr">'
            f'<i class="a" style="width:{max(1, num(x["antes"]) / ESCALA_MAX * 100):.0f}%"></i>'
            f'<i class="d" style="width:{max(1, num(x["ahora"]) / ESCALA_MAX * 100):.0f}%"></i></div>'
            f'<span><em>{fmt(num(x["antes"]))}</em> → {fmt(num(x["ahora"]))}</span></div>'
            for x in items)
    else:
        t["__FRENOS_HTML__"] = ('<div class="ix-fr"><b>[por completar]</b><div class="ix-tr">'
                                '<i class="a" style="width:1%"></i><i class="d" style="width:1%"></i></div>'
                                '<span><em>—</em> → —</span></div>')

    plan = [x for x in (d.get("plan") or []) if isinstance(x, dict) and x.get("titulo")]
    t["__PLAN_H2__"] = e("Tu plan de acción. Tú marcas el ritmo." if plan else "Tu plan de acción, por definir.")

    def _articulo(x, i):
        titulo = e(x.get("titulo") or "[por completar]")
        texto = e(x.get("texto") or "[por completar desde tu informe]")
        indicador = e(x.get("indicador") or "[por completar]")
        return (f'<article class="ix-ac s-por" data-id="a{i}"><div class="n">{i:02d}</div><div><h3>{titulo}</h3>'
                f'<p>{texto}</p><div class="ind"><b>Cómo sabrás que funciona:</b> {indicador}</div></div>'
                f'<div class="st" role="group" aria-label="Estado de {titulo}">'
                f'<button type="button" data-v="por" aria-pressed="true">Por empezar</button>'
                f'<button type="button" data-v="curso" aria-pressed="false">En curso</button>'
                f'<button type="button" data-v="hecha" aria-pressed="false">Hecha</button></div></article>')

    if plan:
        t["__PLAN_HTML__"] = "".join(_articulo(x, i) for i, x in enumerate(plan, 1))
    else:
        t["__PLAN_HTML__"] = _articulo({"titulo": "[por completar]"}, 1)

    cambios = [str(x).strip() for x in (d.get("cambios") or []) if str(x).strip()]
    if cambios:
        t["__CAMBIOS_HTML__"] = "".join(
            f'<div class="ix-logro"><b>Del informe</b><span>{e(x)}</span></div>' for x in cambios)
    else:
        t["__CAMBIOS_HTML__"] = ('<div class="ix-logro"><b>Sin cambios registrados</b>'
                                 '<span>Aquí aparecen los cambios que registras al actualizar.</span></div>')

    pend = [str(x).strip() for x in (d.get("pendientes") or []) if str(x).strip()] or ["[por completar]"]
    t["__PENDIENTES_HTML__"] = "".join(
        f'<label class="ix-chk"><input type="checkbox" data-id="p{i}"><span>{e(x)}</span></label>'
        for i, x in enumerate(pend, 1))
    t["__PENDIENTES_JS__"] = ",\n".join(
        f' {{id:"p{i}",t:{json.dumps(x, ensure_ascii=False)}}}' for i, x in enumerate(pend, 1))
    return t
