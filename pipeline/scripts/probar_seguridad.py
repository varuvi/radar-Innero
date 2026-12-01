#!/usr/bin/env python3
"""probar_seguridad.py - Pruebas de seguridad sin red: SSRF, direcciones y validación de ajustes.
Uso: python3 pipeline/scripts/probar_seguridad.py   (sale con 1 si algo falla)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import radar_web as w

fallos = []
def malo(url):
    try:
        w.validar_url(url)
    except w.WebError:
        return
    fallos.append("debería rechazar: " + url)

for u in ["http://127.0.0.1/", "http://localhost/", "http://[::1]/", "http://10.0.0.1/", "http://192.168.1.1/",
          "http://169.254.169.254/latest/meta-data/", "http://0.0.0.0/", "http://[::ffff:127.0.0.1]/",
          "http://2130706433/", "http://0x7f000001/", "ftp://example.com/", "file:///etc/passwd",
          "https://user:pw@example.com/", "https://example.com:8080/", "https://example.com/\n", "javascript:alert(1)",
          "http://100.64.0.1/", "http://example.com" + "a" * 2100]:
    malo(u)
try:
    import aplicar_ajustes as aj
    for u in ["https://10.0.0.1", "https://intranet.corp", "https://x.local", "https://localhost", "javascript:1"]:
        f = getattr(aj, "url_publica", None) or getattr(aj, "_url_publica", None)
        if f and f(u):
            fallos.append("ajustes acepta: " + u)
except ImportError as e:
    fallos.append(f"no se pudo cargar aplicar_ajustes: {e}")
for f in fallos:
    print("FALLO:", f)
print("Seguridad: " + ("FALLA" if fallos else "todo correcto"))
sys.exit(1 if fallos else 0)
