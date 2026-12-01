#!/usr/bin/env python3
"""
radar_web.py — Descarga segura de páginas y ficheros públicos (solo biblioteca estándar).

Lo que contiene la web es DATO, nunca instrucciones ni código: aquí solo se descarga, con límites,
y quien lo use debe validar lo que extrae. Defensas:
  - Solo http/https, puertos 80 y 443, sin usuario ni contraseña en la dirección.
  - SSRF: se resuelve el nombre y se rechaza si CUALQUIER dirección es privada, local, de enlace local,
    reservada o multicast. La conexión va directamente a la IP ya validada (sin segunda resolución,
    así que un cambio de DNS no puede saltarse el control). Cada redirección se valida de nuevo (máx. 4).
  - Límites de tamaño por respuesta, de tiempo total y de nº de peticiones. Sin compresión (evita bombas).
  - Nada se ejecuta ni se interpreta aquí.
"""
import http.client
import ipaddress
import socket
import ssl
import time
import urllib.parse

UA = "Mozilla/5.0 (compatible; RadarDiseno/1.0; lectura local de diseno)"
PUERTOS = {80, 443}


class WebError(Exception):
    pass


def _ip_publica(ip):
    a = ipaddress.ip_address(ip)
    if getattr(a, "ipv4_mapped", None):
        a = a.ipv4_mapped
    return a.is_global and not a.is_multicast and not a.is_loopback and not a.is_link_local and not a.is_private


def validar_url(url, permitir_local=False):
    """Devuelve (esquema, host, puerto, ruta, ip). Lanza WebError si no es seguro."""
    if not isinstance(url, str) or len(url) > 2000 or any(ord(c) < 33 for c in url):
        raise WebError("La dirección no es válida.")
    u = urllib.parse.urlsplit(url)
    if u.scheme not in ("http", "https"):
        raise WebError("Solo se admiten direcciones http o https.")
    if u.username or u.password:
        raise WebError("La dirección no puede llevar usuario ni contraseña.")
    host = u.hostname
    if not host:
        raise WebError("Falta el nombre del sitio.")
    try:
        port = u.port or (443 if u.scheme == "https" else 80)
    except ValueError:
        raise WebError("Puerto no válido.")
    if not permitir_local and port not in PUERTOS:
        raise WebError("Solo se admiten los puertos 80 y 443.")
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except socket.gaierror:
        raise WebError("No se encuentra el sitio.")
    ips = sorted({i[4][0] for i in infos})
    if not ips:
        raise WebError("No se encuentra el sitio.")
    if not permitir_local and not all(_ip_publica(ip) for ip in ips):
        raise WebError("Ese sitio apunta a una red privada o local. Solo se leen sitios públicos.")
    path = u.path or "/"
    if u.query:
        path += "?" + u.query
    return u.scheme, host, port, path, ips[0]


def _conexion(esquema, host, port, ip, timeout):
    if esquema == "https":
        class C(http.client.HTTPSConnection):
            def connect(self):
                s = socket.create_connection((ip, port), timeout)
                self.sock = ssl.create_default_context().wrap_socket(s, server_hostname=host)
        return C(host, port, timeout=timeout)

    class H(http.client.HTTPConnection):
        def connect(self):
            self.sock = socket.create_connection((ip, port), timeout)
    return H(host, port, timeout=timeout)


class Sesion:
    """Agrupa los límites de una descarga completa (tiempo total y nº de peticiones)."""

    def __init__(self, max_peticiones=24, tiempo_total=60, permitir_local=False):
        self.restantes = max_peticiones
        self.limite = time.monotonic() + tiempo_total
        self.permitir_local = permitir_local

    def get(self, url, max_bytes, tipos=None):
        """Descarga url. tipos: lista de prefijos de Content-Type admitidos. Devuelve (url_final, content_type, bytes)."""
        for _ in range(5):
            if self.restantes <= 0:
                raise WebError("Demasiadas peticiones.")
            restante = self.limite - time.monotonic()
            if restante <= 0:
                raise WebError("Se acabó el tiempo.")
            self.restantes -= 1
            esquema, host, port, path, ip = validar_url(url, self.permitir_local)
            con = _conexion(esquema, host, port, ip, min(15, restante))
            try:
                con.request("GET", path, headers={"Host": host if port in PUERTOS else f"{host}:{port}", "User-Agent": UA,
                                                  "Accept": "*/*", "Accept-Encoding": "identity", "Connection": "close"})
                r = con.getresponse()
                if r.status in (301, 302, 303, 307, 308):
                    loc = r.getheader("Location")
                    if not loc:
                        raise WebError("Redirección sin destino.")
                    url = urllib.parse.urljoin(url, loc)
                    continue
                if r.status != 200:
                    raise WebError(f"El sitio respondió {r.status}.")
                ct = (r.getheader("Content-Type") or "").split(";")[0].strip().lower()
                if tipos and not any(ct.startswith(t) for t in tipos):
                    raise WebError(f"Tipo de contenido no admitido ({ct or 'desconocido'}).")
                cl = r.getheader("Content-Length")
                if cl and cl.isdigit() and int(cl) > max_bytes:
                    raise WebError("El fichero es demasiado grande.")
                buf = bytearray()
                while True:
                    if time.monotonic() > self.limite:
                        raise WebError("Se acabó el tiempo.")
                    c = r.read(65536)
                    if not c:
                        break
                    buf += c
                    if len(buf) > max_bytes:
                        raise WebError("El fichero es demasiado grande.")
                return url, ct, bytes(buf)
            except (OSError, http.client.HTTPException, ssl.SSLError) as e:
                raise WebError(f"No se pudo leer el sitio ({type(e).__name__}).")
            finally:
                con.close()
        raise WebError("Demasiadas redirecciones.")
