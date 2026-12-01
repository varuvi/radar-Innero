#!/usr/bin/env python3
"""
servidor_config.py — Sitio de configuración local de radar-Innero.

Uso: python3 servidor_config.py [--puerto 8765]
Sirve el sitio del plugin en http://127.0.0.1:<puerto>/ (solo desde tu ordenador): inicio, configuración,
noticias, pipeline y el panel RADAR. Atiende estas acciones: guardar tus ajustes (sectores, voz, diseño) en tus
ficheros, cambiar el diseño con una dirección web, cargar tu informe de Innero Impacto y volver a los valores por defecto.

Seguridad: escucha solo en 127.0.0.1; rechaza cualquier petición cuyo Host no sea 127.0.0.1 o localhost
(contra DNS rebinding); las acciones exigen un token aleatorio de esta sesión (cabecera X-Radar-Token) y un
Origin propio (contra CSRF); el cuerpo está limitado a 450 KB; no sirve ningún otro fichero.
Se cierra con Ctrl+C.
"""
import http.server
import json
import secrets
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent
TOKEN = secrets.token_urlsafe(24)
BLOQUEO = threading.Lock()
MAX_CUERPO = 450_000
ULTIMA_DESCARGA = [0.0]  # una descarga de diseño cada 5 s como mucho (evita que algo local use el servidor para sondear webs)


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
        import construir_sitio as cs
        html = "text/html; charset=utf-8"
        if ruta in ("/panel-radar.html",):
            import build_panel_radar
            return self._enviar(200, build_panel_radar.build(TOKEN), html)
        if ruta in ("/", "/index.html"):
            return self._enviar(200, cs.index(ROOT), html)
        if ruta == "/configuracion.html":
            return self._enviar(200, cs.configuracion(ROOT, fuentes=True, token=TOKEN), html)
        if ruta == "/noticias.html":
            return self._enviar(200, cs.noticias(ROOT), html)
        if ruta == "/pipeline.html":
            return self._enviar(200, cs.pipeline(ROOT), html)
        if ruta == "/api/ajustes":
            if not secrets.compare_digest(self.headers.get("X-Radar-Token", ""), TOKEN):
                return self._json(403, {"error": "Falta el token de esta sesión: recarga la página."})
            import aplicar_ajustes as aj
            return self._json(200, {"ajustes": aj.leer_actual(ROOT)})
        self._json(404, {"error": "No existe."})

    def do_POST(self):
        if not self._host_ok():
            return self._json(403, {"error": "Host no permitido."})
        origen = self.headers.get("Origin")
        if origen and origen.split("://")[-1].split(":")[0] not in ("127.0.0.1", "localhost"):
            return self._json(403, {"error": "Origen no permitido."})
        if not secrets.compare_digest(self.headers.get("X-Radar-Token", ""), TOKEN):
            return self._json(403, {"error": "Falta el token de esta sesión: recarga la página."})
        try:
            n = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            n = -1
        if n < 0 or n > MAX_CUERPO:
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
                    res = aj.aplicar(ROOT, datos_aj, red=True, log=lambda *_: None)
                    return self._json(200, {"mensaje": "Guardado. " + ("; ".join(res).rstrip(".") if res else "Todo estaba ya aplicado") + "."})
                if ruta == "/api/diseno":
                    return self._json(200, {"mensaje": dd.generar(str(datos.get("url", "")), log=lambda *_: None)})
                if ruta == "/api/diseno-defecto":
                    return self._json(200, {"mensaje": dd.restaurar_defecto()})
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


def main():
    puerto = 8765
    if "--puerto" in sys.argv:
        puerto = int(sys.argv[sys.argv.index("--puerto") + 1])
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", puerto), H)
    print(f"Sitio de configuración: http://127.0.0.1:{puerto}/  (Ctrl+C para cerrar)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
