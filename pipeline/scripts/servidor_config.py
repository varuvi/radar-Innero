#!/usr/bin/env python3
"""
servidor_config.py — Sitio de configuración local de radar-Innero.

Uso: python3 servidor_config.py [--puerto 8765]
Sirve el sitio del plugin en http://127.0.0.1:<puerto>/ (solo desde tu ordenador): inicio, configuración,
noticias y pipeline. Atiende estas acciones: guardar tus ajustes (sectores, voz, diseño) en tus
ficheros, cambiar el diseño con una dirección web, cargar tu informe de Innero Impacto y volver a los valores por defecto.

Seguridad: escucha solo en 127.0.0.1; rechaza cualquier petición cuyo Host no sea 127.0.0.1 o localhost
(contra DNS rebinding); las acciones exigen un token aleatorio de esta sesión (cabecera X-Radar-Token) y un
Origin propio (contra CSRF); el cuerpo está limitado a 450 KB; no sirve ningún otro fichero.
Se cierra con Ctrl+C.
"""
import http.server
import json
import os
import secrets
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent
TOKEN = secrets.token_urlsafe(24)
BLOQUEO = threading.Lock()
MAX_CUERPO = 450_000
MAX_ARCHIVO_B64 = 8_500_000  # solo para /api/informe-archivo: 6 MB de archivo en base64
ULTIMA_ACTIVIDAD = [time.monotonic()]
INACTIVO_MAX = 12 * 3600  # sin uso en 12 h, el servidor se cierra solo; la siguiente sesión lo vuelve a arrancar
ULTIMA_DESCARGA = [0.0]  # una descarga de diseño cada 5 s como mucho (evita que algo local use el servidor para sondear webs)


def _version():
    """Versión del manifiesto de esta copia, para que al reiniciar se vea qué copia está en marcha."""
    import radar_common as rc
    v = rc.read_version(ROOT)
    return "" if v == "?" else v


VERSION = _version()


def guardar_borrador(nuevo):
    """Guarda los cambios que la persona hace en un borrador que YA existe (fecha, hora, texto, aprobación).
    No crea borradores, no toca `published` (solo lo cambia el publicador) y valida id, fecha y hora."""
    import radar_common as rc
    if not rc.valid_draft(nuevo):
        raise ValueError("Borrador no válido.")
    ruta = rc.pipeline_dirs(ROOT)["drafts"] / (nuevo["id"] + ".json")
    if not ruta.is_file():
        raise ValueError("Ese borrador no existe.")
    if "approved" in nuevo and not isinstance(nuevo["approved"], bool):
        raise ValueError("Borrador no válido.")
    actual = json.loads(ruta.read_text(encoding="utf-8"))
    for k, v in nuevo.items():
        if k in ("id", "published") or k not in actual:  # solo cambia campos que ya existen
            continue
        actual[k] = v
    tmp = ruta.parent / (nuevo["id"] + ".json.tmp")
    tmp.write_text(json.dumps(actual, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, ruta)
    return "Guardado."


class H(http.server.BaseHTTPRequestHandler):
    server_version = "RadarConfig"
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):
        pass

    def _host_ok(self):
        host = (self.headers.get("Host") or "").split(":")[0].lower()
        return host in ("127.0.0.1", "localhost")

    def _enviar(self, code, cuerpo, tipo="application/json; charset=utf-8"):
        b = cuerpo if isinstance(cuerpo, bytes) else cuerpo.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(b)

    def _json(self, code, obj):
        self._enviar(code, json.dumps(obj, ensure_ascii=False))

    def do_GET(self):
        if not self._host_ok():
            return self._json(403, {"error": "Host no permitido."})
        ruta = self.path.split("?")[0]
        if ruta == "/api/estado":  # sin datos personales: solo dice que este servidor es el de radar-Innero, su versión y su proceso (para poder reiniciarlo)
            return self._json(200, {"radar": "radar-innero", "version": VERSION, "pid": os.getpid()})
        ULTIMA_ACTIVIDAD[0] = time.monotonic()
        import construir_sitio as cs
        html = "text/html; charset=utf-8"
        if ruta in ("/", "/index.html"):
            return self._enviar(200, cs.con_icono(cs.index(ROOT)), html)
        if ruta == "/configuracion.html":
            return self._enviar(200, cs.con_icono(cs.configuracion(ROOT, fuentes=True, token=TOKEN)), html)
        if ruta == "/noticias.html":
            return self._enviar(200, cs.con_icono(cs.noticias(ROOT, token=TOKEN)), html)
        if ruta == "/pipeline.html":
            return self._enviar(200, cs.con_icono(cs.pipeline(ROOT)), html)
        if ruta == "/favicon.ico":
            import base64
            f = Path(__file__).parent / "sitio" / "favicon.png"
            return self._enviar(200, f.read_bytes(), "image/png") if f.is_file() else self._json(404, {"error": "No existe."})
        if ruta == "/api/carrusel-muestra":
            from urllib.parse import parse_qs, urlparse
            q = parse_qs(urlparse(self.path).query)
            if not secrets.compare_digest((q.get("token") or [""])[0], TOKEN):
                return self._json(403, {"error": "Falta el token de esta sesión: recarga la página."})
            try:
                colores, logo, nombre = _opciones_muestra(q)
                png = muestra_carrusel((q.get("formato") or [""])[0], colores, logo, nombre)
            except Exception:  # noqa: BLE001
                return self._json(500, {"error": "No se pudo generar la muestra en este equipo."})
            return self._enviar(200, png, "image/png")
        if ruta == "/api/ajustes":
            if not secrets.compare_digest(self.headers.get("X-Radar-Token", ""), TOKEN):
                return self._json(403, {"error": "Falta el token de esta sesión: recarga la página."})
            import aplicar_ajustes as aj
            import radar_informe as inf0
            return self._json(200, {"ajustes": aj.leer_actual(ROOT), "informe": inf0.estado(ROOT)["quien"]})
        self._json(404, {"error": "No existe."})

    def do_POST(self):
        if not self._host_ok():
            return self._json(403, {"error": "Host no permitido."})
        ULTIMA_ACTIVIDAD[0] = time.monotonic()
        origen = self.headers.get("Origin")
        if origen and origen.split("://")[-1].split(":")[0] not in ("127.0.0.1", "localhost"):
            return self._json(403, {"error": "Origen no permitido."})
        if not secrets.compare_digest(self.headers.get("X-Radar-Token", ""), TOKEN):
            return self._json(403, {"error": "Falta el token de esta sesión: recarga la página."})
        try:
            n = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            n = -1
        limite = MAX_ARCHIVO_B64 if self.path.split("?")[0] in ("/api/informe-archivo", "/api/marca-logo") else MAX_CUERPO
        if n < 0 or n > limite:
            return self._json(413, {"error": "Cuerpo demasiado grande."})
        try:
            datos = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(datos, dict):
                raise ValueError
        except ValueError:
            return self._json(400, {"error": "Petición no válida."})
        ruta = self.path.split("?")[0]
        import disenar_desde_url as dd
        import radar_informe as inf
        import radar_web as web
        with BLOQUEO:
            try:
                if ruta in ("/api/ajustes", "/api/diseno"):
                    import time as _t
                    espera = 5 - (_t.monotonic() - ULTIMA_DESCARGA[0])
                    if ruta == "/api/diseno" and espera > 0:
                        return self._json(429, {"error": f"Espera {int(espera) + 1} s antes de otra descarga."})
                    if ruta == "/api/diseno":
                        ULTIMA_DESCARGA[0] = _t.monotonic()
                if ruta == "/api/ajustes":
                    import aplicar_ajustes as aj
                    try:
                        datos_aj = aj.validar(datos.get("ajustes"))
                    except aj.AjustesError as e:
                        raise ValueError(str(e))
                    res = aj.aplicar(ROOT, datos_aj, red=datos.get("sin_red") is not True, log=lambda *_: None)
                    return self._json(200, {"mensaje": "Guardado. " + ("; ".join(res).rstrip(".") if res else "Todo estaba ya aplicado") + "."})
                if ruta == "/api/borrador":
                    return self._json(200, {"mensaje": guardar_borrador(datos.get("borrador"))})
                if ruta == "/api/diseno":
                    return self._json(200, {"mensaje": dd.generar(str(datos.get("url", "")), log=lambda *_: None)})
                if ruta == "/api/marca-logo":
                    import radar_common as rc
                    return self._json(200, {"mensaje": rc.guardar_marca_logo(ROOT, str(datos.get("datos", "")))})
                if ruta == "/api/diseno-defecto":
                    return self._json(200, {"mensaje": dd.restaurar_defecto()})
                if ruta == "/api/informe-archivo":
                    import base64
                    import binascii
                    import convertir_informe as ci
                    try:
                        crudo = base64.b64decode(str(datos.get("datos", "")), validate=True)
                        texto = ci.convertir(str(datos.get("nombre", ""))[:120], crudo)
                    except (binascii.Error, ValueError) as e:  # ConversionError es un ValueError: su texto es para la persona
                        raise ValueError(str(e) if isinstance(e, ci.ConversionError) else "No he podido leer el archivo.")
                    q, c = inf.instalar(ROOT, texto)
                    return self._json(200, {"mensaje": "Informe cargado y convertido. Ya lo usa tu asistente.",
                                            "palabras": len(texto.split()), "vista": texto[:700]})
                if ruta == "/api/informe":
                    q, c = inf.instalar(ROOT, datos.get("texto"))
                    return self._json(200, {"mensaje": f"Guardado. Se usa tu informe y se copió a {c} skills."})
                if ruta == "/api/informe-defecto":
                    q, c = inf.restaurar_defecto(ROOT)
                    return self._json(200, {"mensaje": f"Vuelves al informe por defecto (copiado a {c} skills)."})
            except (web.WebError, ValueError) as e:
                return self._json(400, {"error": str(e)})
            except Exception as e:  # noqa: BLE001
                return self._json(500, {"error": f"Error interno ({type(e).__name__})."})
        self._json(404, {"error": "No existe."})


_MUESTRAS = {}
_BLOQUEO_MUESTRA = threading.Lock()
_AJUSTE_MUESTRA = ("fondo_profundo", "fondo", "acento", "claro", "pagina", "borde", "texto_suave")


def _opciones_muestra(q):
    """Colores y conmutadores que manda la pantalla (aunque aún no estén guardados); lo no válido se ignora."""
    import radar_diseno as dis
    cfg = dis.cargar()
    colores = dict(cfg["colores"])
    for k in _AJUSTE_MUESTRA:
        v = "#" + (q.get(k) or [""])[0].lstrip("#")
        if dis.HEX_RE.match(v):
            colores[k] = v.lower()
    def sino(nombre, defecto):
        v = (q.get(nombre) or [""])[0]
        return defecto if v not in ("0", "1") else v == "1"
    return colores, sino("logo", cfg["carrusel_logo"]), sino("nombre", cfg["carrusel_nombre"])


def muestra_carrusel(formato, colores=None, logo=True, nombre=True):
    """Tira PNG con portada, una lámina y cierre del formato pedido, con los colores de la pantalla.
    Se guarda en memoria por formato, colores, marca y diseño guardado."""
    import io
    import tempfile
    import radar_diseno as dis
    if formato not in dis.FORMATOS_CARRUSEL:
        formato = dis.FORMATO_DEFECTO
    colores = colores or dis.cargar()["colores"]
    dj = ROOT / "diseno" / "diseno.json"
    mtime = dj.stat().st_mtime if dj.is_file() else 0
    clave = (formato, mtime, tuple(sorted(colores.items())), bool(logo), bool(nombre))
    if clave in _MUESTRAS:
        return _MUESTRAS[clave]
    import render_carousel as rc
    import radar_common as rc2
    from PIL import Image
    draft = {"slides": [{"type": "cover", "title": "Tu carrusel en este formato", "sub": "Así se ve la portada"},
                        {"type": "body", "title": "El dato clave", "text": "Y así una lámina del cuerpo, con tu texto y tus colores."},
                        {"type": "cta", "title": "¿Y tú qué opinas?", "text": "Así se ve el cierre."}]}
    try:
        marca = rc2.marca_carrusel(ROOT)
    except Exception:  # noqa: BLE001
        marca = None
    with _BLOQUEO_MUESTRA:  # el dibujo usa colores globales: una muestra cada vez
        with tempfile.TemporaryDirectory() as td:
            rutas = rc.render(draft, td, titulo=rc2.titulo(ROOT), marca=marca, formato=formato,
                              mostrar_logo=logo, mostrar_nombre=nombre, colores=colores)
            ims = [Image.open(r).convert("RGB") for r in rutas]
    w, h, sep = 280, 350, 10
    tira = Image.new("RGB", (w * len(ims) + sep * (len(ims) - 1), h), (236, 238, 240))
    for i, im in enumerate(ims):
        tira.paste(im.resize((w, h), Image.LANCZOS), (i * (w + sep), 0))
    buf = io.BytesIO()
    tira.save(buf, "PNG")
    if len(_MUESTRAS) > 60:
        _MUESTRAS.clear()
    _MUESTRAS[clave] = buf.getvalue()
    return _MUESTRAS[clave]


def main():
    puerto = 8765
    if "--puerto" in sys.argv:
        puerto = int(sys.argv[sys.argv.index("--puerto") + 1])
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", puerto), H)

    def vigilante():
        while True:
            time.sleep(60)
            if time.monotonic() - ULTIMA_ACTIVIDAD[0] > INACTIVO_MAX:
                srv.shutdown()
                return
    threading.Thread(target=vigilante, daemon=True).start()
    if "--silencioso" in sys.argv:
        sys.stdout = sys.stderr = open(os.devnull, "w")
    print(f"Sitio de configuración: http://127.0.0.1:{puerto}/  (Ctrl+C para cerrar)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
