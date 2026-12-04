#!/usr/bin/env python3
"""
arrancar_sitio.py - Deja listo y en marcha, en local, el sitio de configuración de radar-Innero.

Lo ejecuta Claude Code al abrir una sesión (hook SessionStart) y también se puede lanzar a mano:
  python3 arrancar_sitio.py            arranca el sitio y escribe la dirección
  python3 arrancar_sitio.py --abrir    además lo abre en el navegador
  python3 arrancar_sitio.py --hook     salida para el hook (JSON); abre el navegador solo la primera vez
  python3 arrancar_sitio.py --reiniciar  cierra el sitio que esté en marcha y arranca uno nuevo con el código que hay en disco

Qué hace, por este orden:
  1. Si faltan tus datos, los crea desde la plantilla vacía (nada se inventa). Si el plugin se actualizó y la carpeta
     nueva está vacía, recupera la copia de seguridad guardada en la carpeta de datos del plugin.
  2. Genera tu sitio (sitio-local/).
  3. Si el servidor local no está corriendo, lo arranca en segundo plano (solo en 127.0.0.1, puerto 8765 o el siguiente libre).
Siempre sale con código 0: un fallo aquí nunca debe romper la sesión.
"""
import json
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

PUERTOS = range(8765, 8775)


def raiz():
    return HERE.parent.parent


def estado_ruta(root):
    return Path(root) / "datos" / "00-ajustes" / ".sitio.json"


def copia_dir():
    d = os.environ.get("CLAUDE_PLUGIN_DATA")
    return Path(d) / "copia-de-tus-datos" if d else None


def preparar_datos(root):
    """Crea datos/ desde la plantilla, o restaura la copia si el plugin se actualizó. Devuelve un texto o ''."""
    datos = root / "datos"
    copia = copia_dir()
    if (datos / "00-ajustes").is_dir() or (datos / "01-identidad").is_dir():
        if copia is not None:
            try:
                if copia.exists():
                    shutil.rmtree(copia)
                shutil.copytree(datos, copia, symlinks=True, ignore=shutil.ignore_patterns(".sitio.json", "copias"))
                os.chmod(copia, 0o700)
            except OSError:
                pass
        return ""
    if copia is not None and copia.is_dir():
        shutil.copytree(copia, datos, symlinks=True, dirs_exist_ok=True)
        return "restaurada"
    plantilla = root / "plantilla" / "datos"
    if plantilla.is_dir():
        shutil.copytree(plantilla, datos, dirs_exist_ok=True)
        (datos / "00-ajustes").mkdir(parents=True, exist_ok=True)
        return "nueva"
    return ""


def leer_version(root):
    """Versión del manifiesto de esta copia (cadena vacía si no se puede leer)."""
    import radar_common as rc
    v = rc.read_version(root)
    return "" if v == "?" else v


def pregunta_estado(puerto):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{puerto}/api/estado", timeout=1.5) as r:
            d = json.loads(r.read(2000).decode("utf-8"))
            return d if d.get("radar") == "radar-innero" else None
    except (OSError, ValueError):
        return None


def puerto_libre(puerto):
    import socket
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", puerto)) != 0


def _terminar(pid):
    """Pide al proceso que se cierre. Devuelve True si no hubo error al pedirlo."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, timeout=10, check=False)
        else:
            os.kill(pid, signal.SIGTERM)
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def detener_sitios():
    """Cierra los sitios de Radar en marcha que dicen su proceso (desde el cierre verificado de instalación).
    Devuelve (cerrados, no_cerrables): los segundos son (puerto, versión) de sitios antiguos que no se pueden cerrar desde fuera."""
    cerrados, no_cerrables = 0, []
    for p in PUERTOS:
        est = pregunta_estado(p)
        if not est:
            continue
        pid = est.get("pid")
        if isinstance(pid, int) and pid > 1 and _terminar(pid):
            for _ in range(20):  # hasta 5 s a que deje de responder
                time.sleep(0.25)
                if not pregunta_estado(p):
                    cerrados += 1
                    break
            else:
                no_cerrables.append((p, est.get("version") or ""))
        else:
            no_cerrables.append((p, est.get("version") or ""))
    return cerrados, no_cerrables


def arrancar(root, mi_version):
    """Devuelve (puerto, arrancado_ahora, viejo). viejo es (puerto, versión) de una copia distinta ya en marcha, o None.
    Si lo que responde en un puerto es otra versión (una instalación antigua que sigue abierta), no se reutiliza:
    se arranca esta copia en otro puerto y se avisa, para que reiniciar no haga revivir la versión vieja."""
    viejo = None
    for p in PUERTOS:
        est = pregunta_estado(p)
        if est:
            otra = est.get("version") or ""
            if not mi_version or otra == mi_version:
                return p, False, viejo
            if viejo is None:
                viejo = (p, otra)
    for p in PUERTOS:
        if not puerto_libre(p):
            continue
        kw = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "cwd": str(root),
              "env": {**os.environ, "RADAR_FOLDER": str(root)}}
        if os.name == "nt":
            kw["creationflags"] = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
        else:
            kw["start_new_session"] = True
        subprocess.Popen([sys.executable, str(HERE / "servidor_config.py"), "--puerto", str(p), "--silencioso"], **kw)
        for _ in range(20):
            time.sleep(0.25)
            if pregunta_estado(p):
                return p, True, viejo
    return None, False, viejo


def aviso_copia_vieja(viejo, mi_version):
    """Texto de aviso cuando queda abierto el sitio de otra versión ('' si no hay)."""
    if not viejo:
        return ""
    v_vieja = f"la versión {viejo[1]}" if viejo[1] else "una versión antigua"
    return (f" ATENCIÓN: hay otra copia en marcha en http://127.0.0.1:{viejo[0]}/ con {v_vieja}: es una instalación "
            f"antigua que quedó abierta. Esta ({mi_version or 'nueva'}) es la buena; dile a la persona que use esta "
            f"y que la antigua se cierra sola al dejar de usarse.")


def salida(url, mi_version, viejo, hook, primera, aviso, reiniciado, nuevo):
    """Lo que se escribe al terminar: JSON para el hook de arranque, o una línea para quien lo lanza a mano."""
    version_txt = f" (versión {mi_version})" if mi_version else ""
    aviso_viejo = aviso_copia_vieja(viejo, mi_version)
    if not hook:
        return (f"Sitio de configuración en marcha: {url}{version_txt}"
                + (" (reiniciado)" if reiniciado and nuevo else " (acaba de arrancar)" if nuevo else "") + aviso_viejo)
    contexto = (f"Radar: su sitio de configuración está en marcha en {url}{version_txt}. Ofrécelo para cambiar su configuración."
                + (" Primera sesión: preséntate y pregunta con AskUserQuestion qué quiere hacer primero." if primera else "")
                + (" Se restauraron sus datos tras una actualización." if aviso == "restaurada" else "")
                + aviso_viejo)
    return json.dumps({"systemMessage": f"Radar Innero: tu sitio de configuración está en {url}{version_txt}" + aviso_viejo,
                       "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": contexto}}, ensure_ascii=False)


def main():
    hook = "--hook" in sys.argv
    root = raiz()
    aviso = ""
    try:
        aviso = preparar_datos(root)
        import construir_sitio as cs
        cs.construir(root)
    except Exception:  # noqa: BLE001
        pass
    mi_version = leer_version(root)
    reiniciado = False
    if "--reiniciar" in sys.argv:
        detener_sitios()
        reiniciado = True
    puerto, nuevo, viejo = arrancar(root, mi_version)
    if puerto is None:
        msg = "El sitio de configuración no se pudo arrancar. Pídele al asistente que lo intente de nuevo."
        print(json.dumps({"systemMessage": msg}, ensure_ascii=False) if hook else msg)
        return 0
    url = f"http://127.0.0.1:{puerto}/"
    marca = estado_ruta(root)
    primera = not marca.exists()
    try:
        marca.parent.mkdir(parents=True, exist_ok=True)
        marca.write_text(json.dumps({"url": url, "puerto": puerto}), encoding="utf-8")
    except OSError:
        pass
    if "--abrir" in sys.argv or (hook and primera):
        try:
            webbrowser.open(url)
        except Exception:  # noqa: BLE001
            pass
    print(salida(url, mi_version, viejo, hook, primera, aviso, reiniciado, nuevo))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # noqa: BLE001
        sys.exit(0)
