#!/usr/bin/env python3
"""
instalar.py - Instala o actualiza radar-Innero con UN solo comando, sin preguntas y sin tocar tus datos.

  python3 pipeline/scripts/instalar.py                       instala o actualiza
  python3 pipeline/scripts/instalar.py --nombre Ana          además pone tu nombre de pila (solo en la primera instalación)
  python3 pipeline/scripts/instalar.py --informe mi.md       además carga tu informe de Innero Impacto (Markdown)
  python3 pipeline/scripts/instalar.py --sin-reinicio        no reinicia el sitio (solo comprueba)

Qué hace, siempre igual y por este orden (nada depende de que el asistente improvise):
  1. Comprueba lo que hace falta en este equipo (Python y Pillow) y lo dice si falta algo.
  2. Prepara tus datos: si no existen, los crea desde la plantilla; si ya existen (actualización), NO los toca.
     Este programa nunca borra datos de nadie.
  3. Pone tu nombre (primera instalación) y carga tu informe si se lo das.
  4. Deja al día las referencias de las skills y genera tu sitio.
  5. Reinicia el sitio y lo comprueba (cierre verificado: versión, sitio, datos y tareas programadas).
Todo lo demás (tu voz, tus sectores, tu diseño) se rellena después en tu sitio de configuración.
Salida: 0 todo correcto, 2 casi listo (queda algo corto por hacer a mano, dicho en el resumen), 1 hay un problema.
"""
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent
RE_NOMBRE = re.compile(r"^- Nombre de pila:\s*(.+?)\s*$", re.M)
NOMBRE_EJEMPLO = "Valen"  # el que trae la plantilla: no es de quien instala


def limpiar_nombre(n):
    """Solo letras, números, espacios y . ' - _ (como el sitio); máximo 40."""
    n = re.sub(r"[^\w .'\-]", "", str(n or ""), flags=re.U).strip()
    return re.sub(r"\s+", " ", n)[:40].strip()


def entorno():
    """(líneas, problemas) sobre lo que hace falta en este equipo."""
    lineas, problemas = [], []
    if sys.version_info < (3, 8):
        problemas.append("hace falta Python 3.8 o más nuevo; instálalo y repite este paso")
    try:
        import PIL  # noqa: F401
        lineas.append("- Este equipo: todo lo necesario está")
    except ImportError:
        lineas.append("- Este equipo: falta «Pillow», que dibuja los carruseles (el resto funciona)")
        problemas.append("para dibujar carruseles ejecuta `python3 -m pip install pillow` y repite este paso")
    return lineas, problemas


def poner_nombre(root, nombre):
    """Escribe el nombre de pila en los ajustes. Devuelve True si lo escribió."""
    p = root / "datos" / "00-ajustes" / "ajustes.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    texto = p.read_text(encoding="utf-8") if p.is_file() else "# Ajustes\n"
    nuevo = RE_NOMBRE.sub(lambda m: f"- Nombre de pila: {nombre}", texto, count=1) if RE_NOMBRE.search(texto) else texto.rstrip("\n") + f"\n\n- Nombre de pila: {nombre}\n"
    nuevo = re.sub(r"^- Título del sitio:.*$", lambda m: f"- Título del sitio: Radar {nombre}", nuevo, count=1, flags=re.M) \
        if re.search(r"^- Título del sitio:", nuevo, re.M) else nuevo.rstrip("\n") + f"\n- Título del sitio: Radar {nombre}\n"
    p.write_text(nuevo, encoding="utf-8")
    return True


def nombre_actual(root):
    import cerrar_instalacion as ci
    return ci.nombre_de_pila(root)


def no_preguntar_un_rato(minutos=30):
    """El recordatorio de preguntar cada 10 minutos se calla durante la instalación (después vuelve solo)."""
    try:
        import ritmo_preguntas as rp
        p = rp.estado_ruta()
        d = rp.leer(p)
        d["instalando"] = time.time() + minutos * 60
        rp.escribir(p, d)
    except Exception:  # noqa: BLE001
        pass


def instalar(root, nombre="", informe="", reiniciar=True):
    """Devuelve (texto, código)."""
    import arrancar_sitio as ars
    import cerrar_instalacion as ci
    import construir_sitio as cs
    import radar_common as rc
    no_preguntar_un_rato()
    version = rc.read_version(root)
    lineas = [f"Instalación de Radar Innero {version}", ""]
    problemas, pendientes = [], []

    l_ent, p_ent = entorno()
    problemas += p_ent

    estado = ars.preparar_datos(root)
    if estado == "nueva":
        lineas.append("- Primera instalación: he creado tus datos desde la plantilla vacía")
    elif estado == "restaurada":
        lineas.append("- Actualización: he recuperado tus datos de la copia de seguridad")
    else:
        lineas.append("- Actualización: tus datos no se han tocado")
    lineas += l_ent

    if nombre and (estado == "nueva" or not nombre_actual(root)):
        poner_nombre(root, nombre)
        lineas.append(f"- Tu nombre: {nombre}")
    elif nombre:
        lineas.append(f"- Tu nombre: ya estaba guardado ({nombre_actual(root) or 'sin nombre'}); no lo he cambiado. Se cambia en tu sitio, apartado Tú")
    actual = nombre_actual(root)
    if estado == "nueva" and not nombre:
        lineas.append(f"- Tu nombre: sin poner (aparece «{actual or NOMBRE_EJEMPLO}», el de ejemplo)")
        pendientes.append("poner tu nombre: dime cómo te llamas y vuelvo a ejecutar este paso con él")

    if informe:
        f = Path(informe)
        if not f.is_file() or f.suffix.lower() != ".md":
            problemas.append("el informe debe ser un archivo Markdown (.md) que exista; pásalo a Markdown y repite este paso")
        else:
            r = subprocess.run([sys.executable, str(HERE / "configurar_informe.py"), str(f)], capture_output=True, text=True, timeout=120)
            lineas.append("- Tu informe de Innero Impacto: cargado" if r.returncode == 0 else "- Tu informe de Innero Impacto: NO se pudo cargar")
            if r.returncode != 0:
                msg = (r.stderr or r.stdout).strip().splitlines()
                problemas.append("no se pudo cargar tu informe" + (": " + msg[-1][:160] if msg else ""))
    else:
        if estado == "nueva":
            lineas.append("- Tu informe de Innero Impacto: aún no cargado (se usa el de ejemplo hasta que lo cargues)")
            pendientes.append("cargar tu informe de Innero Impacto (en Markdown) cuando lo tengas; hasta entonces el RADAR y la voz son de ejemplo")
        # en una actualización el informe no se toca: no hace falta decir nada

    try:
        rc.sincronizar_skills(root, log=lambda *_a, **_k: None)
        cs.construir(root)
        lineas.append("- Skills y sitio: al día")
    except Exception as ex:  # noqa: BLE001
        lineas.append("- Skills y sitio: NO se pudieron actualizar")
        problemas.append(f"no se pudieron actualizar las skills y el sitio ({type(ex).__name__}): el asistente debe contarte el error")

    puerto, v_sitio, viejo = ci.reiniciar_y_comprobar(root, version, reiniciar)
    ci.lineas_sitio(lineas, problemas, puerto, v_sitio, version, viejo, reiniciar)
    if not (root / "datos" / "00-ajustes").is_dir():
        lineas.append("- Tus datos: NO encontrados")
        problemas.append("no encuentro tu carpeta de datos")
    _, tareas = ci.estado_tareas(root)
    nom = actual or "tu nombre"
    for n, _m in tareas:
        pendientes.append(f"crear (o actualizar) la tarea «Radar {nom}: {ci.TAREAS[n]}» pegando su texto: lo pides con `cerrar_instalacion.py --texto {n}`; al pegarlo, `--confirmar {n}`")

    lineas.append("")
    if problemas:
        lineas.append("RESULTADO: hay algo que arreglar antes de dar esto por bueno:")
        lineas += [f"  · {p}" for p in problemas]
        return "\n".join(lineas), 1
    nota = ("Una cosa que desde aquí no puedo comprobar: que las seis skills estén instaladas dentro de tu ChatGPT o tu Claude "
            "(ChatGPT: @plugin-creator; Claude: Customize > Plugins). Si ya las tienes, no hagas nada.")
    if pendientes:
        lineas.append(f"RESULTADO: lo automático está hecho y comprobado (versión {version}, sitio en marcha, datos a salvo). Te queda:")
        lineas += [f"  · {p}" for p in pendientes]
        lineas += ["Tu voz, tus sectores y tu diseño los completas en tu sitio de configuración, sin prisa.", nota]
        return "\n".join(lineas), 2
    lineas.append(f"RESULTADO: todo correcto. Versión {version}, sitio en marcha, datos a salvo y tareas al día.")
    lineas.append(nota)
    return "\n".join(lineas), 0


def main(argv):
    def val(flag):
        return argv[argv.index(flag) + 1] if flag in argv and argv.index(flag) + 1 < len(argv) else ""
    nombre = limpiar_nombre(val("--nombre"))
    if "--nombre" in argv and not nombre:
        print("El nombre no es válido: usa solo letras, números y espacios.")
        return 1
    texto, codigo = instalar(ROOT, nombre, val("--informe"), reiniciar="--sin-reinicio" not in argv)
    print(texto)
    return codigo


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
