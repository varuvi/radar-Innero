#!/usr/bin/env python3
"""
arrancar_sitio.py - Deja listo y en marcha, en local, el sitio de configuración de radar-Innero.

Lo ejecuta Claude Code al abrir una sesión (hook SessionStart) y también se puede lanzar a mano:
  python3 arrancar_sitio.py            arranca el sitio y escribe la dirección
  python3 arrancar_sitio.py --abrir    además lo abre en el navegador
  python3 arrancar_sitio.py --hook     salida para el hook (JSON); abre el navegador solo la primera vez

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


def arrancar(root):
    """Devuelve (puerto, arrancado_ahora) o (None, False) si no se pudo."""
    for p in PUERTOS:
        if pregunta_estado(p):
            return p, False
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
                return p, True
    return None, False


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
    puerto, nuevo = arrancar(root)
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
    if hook:
        contexto = (f"Radar: su sitio de configuración está en marcha en {url}. Ofrécelo para cambiar su configuración."
                    + (" Primera sesión: preséntate y pregunta con AskUserQuestion qué quiere hacer primero." if primera else "")
                    + (" Se restauraron sus datos tras una actualización." if aviso == "restaurada" else ""))
        print(json.dumps({"systemMessage": f"Radar Innero: tu sitio de configuración está en {url}",
                          "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": contexto}}, ensure_ascii=False))
    else:
        print(f"Sitio de configuración en marcha: {url}" + (" (acaba de arrancar)" if nuevo else ""))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # noqa: BLE001
        sys.exit(0)
