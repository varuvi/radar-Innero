#!/usr/bin/env python3
"""
cerrar_instalacion.py - Cierre de una instalación o actualización: reinicia el sitio, comprueba y resume.

Lo ejecuta el asistente al terminar de instalar o actualizar (y la persona puede pedirlo cuando quiera):
  python3 cerrar_instalacion.py                  reinicia el sitio, comprueba todo y escribe un resumen en palabras sencillas
  python3 cerrar_instalacion.py --confirmar 01,02  anota que la persona ya pegó el texto actual de esas tareas programadas
  python3 cerrar_instalacion.py --sin-reinicio   comprueba sin reiniciar el sitio
  python3 cerrar_instalacion.py --texto 01       escribe solo el texto actual de esa tarea, listo para pegar

Qué comprueba (y solo eso se afirma en el resumen):
  1. La versión instalada (la del manifiesto) y la del sitio que responde: deben coincidir.
  2. Que el sitio está en marcha tras el reinicio.
  3. Que los datos de la persona siguen ahí.
  4. Las tareas programadas 01 y 02: cada ficha lleva una «Revisión del texto de la tarea». Aquí se guarda la revisión
     que la persona confirmó haber pegado. El código no puede leer la tarea real dentro de ChatGPT o Claude: si la
     revisión guardada no es la actual, el resumen lo dice y `--texto NN` entrega el texto nuevo, listo para pegar
     (el resumen no lo incluye: así lo habitual, que todo esté al día, ocupa pocas líneas).
Salida: 0 todo correcto, 2 solo falta pegar texto de tareas, 1 hay un problema (versión distinta o sitio sin arrancar).
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent

TAREAS = {"01": "noticias diarias", "02": "publicar aprobados"}
RE_REVISION = re.compile(r"^- Revisión del texto de la tarea: (\d+)\s*$", re.M)
RE_PROMPT = re.compile(r"## Prompt\s*```[^\n]*\n(.*?)\n```", re.S)


def ruta_tareas(root):
    return Path(root) / "datos" / "00-ajustes" / ".tareas.json"


def ficha(root, num):
    """Contenido de la ficha de la tarea (01 o 02), o '' si no existe."""
    for f in sorted((Path(root) / "pipeline" / "scheduled-tasks").glob(f"{num}-*.md")):
        return f.read_text(encoding="utf-8")
    return ""


def revision_actual(texto):
    m = RE_REVISION.search(texto)
    return int(m.group(1)) if m else 0


def prompt_de(texto):
    m = RE_PROMPT.search(texto)
    return m.group(1) if m else ""


def nombre_de_pila(root):
    try:
        t = (Path(root) / "datos" / "00-ajustes" / "ajustes.md").read_text(encoding="utf-8")
    except OSError:
        return ""
    m = re.search(r"^- Nombre de pila:\s*(.+?)\s*$", t, re.M)
    return m.group(1) if m else ""


def leer_confirmadas(root):
    try:
        d = json.loads(ruta_tareas(root).read_text(encoding="utf-8"))
        return {k: int(v) for k, v in d.items() if k in TAREAS}
    except (OSError, ValueError, TypeError):
        return {}


def confirmar(root, nums):
    """Guarda la revisión actual de las tareas indicadas como ya pegada. Devuelve las que se anotaron."""
    hechas = leer_confirmadas(root)
    anotadas = []
    for n in nums:
        if n in TAREAS and revision_actual(ficha(root, n)):
            hechas[n] = revision_actual(ficha(root, n))
            anotadas.append(n)
    ruta = ruta_tareas(root)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(hechas, indent=1), encoding="utf-8")
    return anotadas


def estado_tareas(root):
    """Devuelve (al_dia, pendientes): pendientes es una lista de (num, motivo)."""
    hechas = leer_confirmadas(root)
    al_dia, pendientes = [], []
    for n in TAREAS:
        actual = revision_actual(ficha(root, n))
        if hechas.get(n) == actual and actual:
            al_dia.append(n)
        elif n in hechas:
            pendientes.append((n, "el texto cambió desde la última vez que lo pegaste"))
        else:
            pendientes.append((n, "no consta que tengas pegado el texto actual"))
    return al_dia, pendientes


def reiniciar_y_comprobar(root, version, reiniciar=True):
    """Devuelve (puerto, version_del_sitio, viejo). puerto es None si el sitio no arrancó."""
    import arrancar_sitio as ars
    if reiniciar:
        ars.detener_sitios()
    puerto, _, viejo = ars.arrancar(root, version)
    if puerto is None:
        return None, "", viejo
    est = ars.pregunta_estado(puerto) or {}
    return puerto, est.get("version") or "", viejo


def lineas_sitio(lineas, problemas, puerto, v_sitio, version, viejo, reiniciar):
    """Añade las líneas del resumen sobre el sitio y, si algo falla, el problema con su arreglo."""
    if puerto is None:
        lineas.append("- Sitio: NO arrancó")
        problemas.append("el sitio no arrancó: pídele al asistente que ejecute `python3 pipeline/scripts/arrancar_sitio.py --reiniciar` y que te cuente qué error da")
        return
    if v_sitio != version:
        lineas.append(f"- Sitio en marcha: http://127.0.0.1:{puerto}/ (versión {v_sitio or 'antigua'}), NO coincide")
        problemas.append("el sitio en marcha no es de la versión instalada: cierra Codex o Claude y ábrelo de nuevo, y repite este cierre")
        return
    lineas.append(f"- Sitio {'reiniciado' if reiniciar else 'en marcha'}: http://127.0.0.1:{puerto}/ (versión {v_sitio}), coincide con la instalada")
    if reiniciar:
        lineas.append("  Si tenías el sitio abierto en el navegador, recárgalo (F5) para que use el nuevo.")
    if viejo:
        lineas.append(f"  Nota: hay una copia antigua abierta ({'versión ' + viejo[1] if viejo[1] else 'versión antigua'}). Usa la dirección de arriba; la antigua se cierra sola al dejar de usarse.")


def resumen(root, reiniciar=True):
    """Devuelve (texto, codigo_de_salida)."""
    import radar_common as rc
    version = rc.read_version(root)
    puerto, v_sitio, viejo = reiniciar_y_comprobar(root, version, reiniciar)
    datos_ok = (Path(root) / "datos" / "00-ajustes").is_dir()
    _, pendientes = estado_tareas(root)
    nombre = nombre_de_pila(root)

    lineas = ["Resumen de la instalación de Radar Innero", "", f"- Versión instalada: {version}"]
    problemas = []
    lineas_sitio(lineas, problemas, puerto, v_sitio, version, viejo, reiniciar)
    if datos_ok:
        lineas.append("- Tus datos: están ahí")
    else:
        lineas.append("- Tus datos: NO encontrados")
        problemas.append("no encuentro tu carpeta de datos: no sigas hasta que el asistente te diga dónde están")
    if not pendientes:
        lineas.append("- Tareas programadas 01 y 02: con el texto al día")
    else:
        for n, motivo in pendientes:
            titulo = f"«Radar {nombre}: {TAREAS[n]}»" if nombre else f"la tarea {n}"
            lineas.append(f"- Tarea {n} ({TAREAS[n]}): falta pegar el texto actual en {titulo} ({motivo})")
    lineas.append("")
    if problemas:
        lineas.append("RESULTADO: hay algo que arreglar antes de dar esto por bueno:")
        lineas += [f"  · {p}" for p in problemas]
        codigo = 1
    elif pendientes:
        pide = " y ".join(f"`--texto {n}`" for n, _ in pendientes)
        lineas.append(f"RESULTADO: casi listo. Solo falta pegar el texto de {'la tarea indicada' if len(pendientes) == 1 else 'las tareas indicadas'}. "
                      f"Pídelo con {pide} y dáselo a la persona. Cuando diga que ya lo pegó, anótalo con --confirmar.")
        codigo = 2
    else:
        lineas.append(f"RESULTADO: todo correcto. Versión {version}, sitio en marcha y tareas al día. No tienes que hacer nada más.")
        codigo = 0
    return "\n".join(lineas), codigo


def texto_para_pegar(root, num):
    """Texto actual de la tarea, listo para pegar; '' si la tarea no existe."""
    return prompt_de(ficha(root, num)) if num in TAREAS else ""


def main(argv):
    if "--texto" in argv:
        i = argv.index("--texto")
        texto = texto_para_pegar(ROOT, argv[i + 1] if i + 1 < len(argv) else "")
        print(texto or "Indica la tarea: 01 o 02.")
        return 0 if texto else 1
    if "--confirmar" in argv:
        i = argv.index("--confirmar")
        nums = [x.strip() for x in (argv[i + 1] if i + 1 < len(argv) else "").split(",") if x.strip()]
        hechas = confirmar(ROOT, nums)
        print("Anotado: el texto actual de las tareas " + ", ".join(hechas) + " ya está pegado." if hechas
              else "No anoté nada: indica 01, 02 o 01,02.")
        return 0 if hechas else 1
    texto, codigo = resumen(ROOT, reiniciar="--sin-reinicio" not in argv)
    print(texto)
    return codigo


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
