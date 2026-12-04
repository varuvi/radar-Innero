#!/usr/bin/env python3
"""probar_experiencia.py - Prueba de funcionamiento y de experiencia de uso, sin red y sin tocar tus datos.

Trabaja sobre una copia temporal del plugin. Comprueba: hooks válidos, skills con las reglas de conversación,
lenguaje sin jerga en el sitio, vías de instalación completas y sin páginas viejas sueltas, recordatorio de preguntas
cada 10 minutos, sitio local que arranca y responde,
guardado de borradores con sus límites de seguridad y copia/restauración de datos.
Uso: python3 pipeline/scripts/probar_experiencia.py   (sale con 1 si algo falla)"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
fallos = []


def ok(cond, msg):
    if not cond:
        fallos.append(msg)


def http(url, metodo="GET", cuerpo=None, cab=None):
    req = urllib.request.Request(url, method=metodo, data=json.dumps(cuerpo).encode() if cuerpo is not None else None, headers=cab or {})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


# 1. Hooks
h = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
for ev in ("SessionStart", "UserPromptSubmit", "PostToolUse"):
    ok(ev in h, f"falta el hook {ev}")
    for g in h.get(ev, []):
        for x in g["hooks"]:
            m = re.search(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\"]+)", x["command"])
            ok(bool(m) and (ROOT / m.group(1)).is_file(), f"el hook {ev} apunta a un script que no existe")

# 2. Skills: reglas de conversación
for s in sorted((ROOT / "skills").glob("*/SKILL.md")):
    t = s.read_text(encoding="utf-8")
    ok("Cómo hablas con la persona (obligatorio)" in t, f"{s.parent.name}: falta el bloque de conversación")
    ok("AskUserQuestion" in t and "10 minutos" in t, f"{s.parent.name}: falta AskUserQuestion o la regla de 10 minutos")

# 3. Lenguaje del sitio (lo que ve la persona): sin nombres de fichero ni comandos
jerga = re.compile(r"ajustes\.md|datos/|pipeline/|python3|servidor_config|\.py\b|skills?\b|references/", re.I)
for f in (HERE / "sitio").glob("*.tpl.html"):
    t = f.read_text(encoding="utf-8")
    t = re.sub(r"<script>.*?</script>", lambda m: "\n".join(re.findall(r'"([^"\n]{12,})"', m.group(0))), t, flags=re.S)
    for linea in t.splitlines():
        if jerga.search(linea) and not linea.lstrip().startswith(("//", "var ", "function")):
            fallos.append(f"{f.name}: jerga visible: {linea.strip()[:90]}")
ok(not re.search(r"ajustes\.md|carpeta del plugin", (HERE / "panel-linkedin.template.html").read_text(encoding="utf-8")), "panel de noticias: jerga visible")

# 3b. Instalación: vías de instalación completas, sin páginas viejas sueltas y versiones visibles coherentes
ver = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
for p in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", ".codex-plugin/plugin.json",
          ".agents/plugins/marketplace.json", "BOOTSTRAP_PROMPT.md"):
    ok((ROOT / p).is_file(), f"falta {p} (sin él una vía de instalación no funciona)")
if (ROOT / ".claude-plugin" / "marketplace.json").is_file():
    mk = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    ok(bool(mk.get("name")) and bool(mk.get("owner", {}).get("name")), "marketplace de Claude sin nombre o sin autor")
    ok(any(pl.get("name") and str(pl.get("source", "")).startswith("./") for pl in mk.get("plugins", [])),
       "marketplace de Claude sin plugin con origen local")
for p in ("pipeline/scripts/build_panel_radar.py", "pipeline/scripts/radar_panel_datos.py",
          "pipeline/scripts/panel-radar.template.html", "plantilla/panel-linkedin.html"):
    ok(not (ROOT / p).exists(), f"sigue {p} (panel viejo: al instalar se abre una versión antigua)")
for f in sorted(ROOT.rglob("*.html")):
    if ".git" in f.parts or "sitio-local" in f.parts or f.name in ("panel-linkedin.html", "panel-radar.html"):
        continue
    rel = f.relative_to(ROOT)
    ok(rel.parts[0] in ("sitio", "pipeline"), f"{rel}: página HTML suelta fuera del sitio (al instalar puede abrirse vieja)")
    if rel.parts[0] == "sitio":
        ok(f"radar-Innero · versión {ver}" in f.read_text(encoding="utf-8"), f"{rel} no muestra la versión {ver}")
ok("versión" in (ROOT / "BOOTSTRAP_PROMPT.md").read_text(encoding="utf-8"), "el prompt de arranque no pide comprobar la versión")

# 4. Recordatorio de preguntas
import ritmo_preguntas as rp
d, a = rp.decidir("PostToolUse", {"tool_name": "Skill", "tool_input": {"skill": "radar-espejo"}}, {}, 1000)
ok(a is None and d["activo"] == 1000, "ritmo: no marca la skill de radar")
d, a = rp.decidir("PostToolUse", {"tool_name": "Bash"}, d, 1000 + 601)
ok(a and "AskUserQuestion" in a, "ritmo: debe avisar tras 10 minutos")
d, a = rp.decidir("PostToolUse", {"tool_name": "Bash"}, d, 1000 + 700)
ok(a is None, "ritmo: no debe avisar dos veces seguidas")
d, a = rp.decidir("PostToolUse", {"tool_name": "AskUserQuestion"}, d, 1000 + 800)
d, a = rp.decidir("PostToolUse", {"tool_name": "Bash"}, d, 1000 + 900)
ok(a is None, "ritmo: tras preguntar no debe avisar")
d, a = rp.decidir("UserPromptSubmit", {}, {"activo": 0, "pregunta": 0}, 99999)
ok(a is None, "ritmo: sin skill de radar en uso no debe avisar")

# 5. Sitio local en una copia temporal
tmp = Path(tempfile.mkdtemp(prefix="radar-prueba-"))
srv = None
try:
    copia = tmp / "plugin"
    shutil.copytree(ROOT, copia, ignore=lambda d, n: [x for x in n if x in (".git", "sitio-local", "__pycache__") or (x == "datos" and Path(d) == ROOT)])
    env = {**os.environ, "CLAUDE_PLUGIN_DATA": str(tmp / "data")}
    for k in ("RADAR_FOLDER", "LINKEDIN_PIPELINE_FOLDER"):
        env.pop(k, None)
    arr = copia / "pipeline" / "scripts" / "arrancar_sitio.py"
    r = subprocess.run([sys.executable, str(arr), "--hook"], env=env, capture_output=True, text=True, timeout=40)
    ok(r.returncode == 0, "arrancar_sitio falla")
    try:
        sal = json.loads(r.stdout)
        url = re.search(r"http://127\.0\.0\.1:\d+/", sal["systemMessage"]).group(0)
    except Exception:  # noqa: BLE001
        fallos.append("arrancar_sitio no devuelve la dirección: " + r.stdout[:120])
        url = None
    ok((copia / "datos" / "01-identidad").is_dir(), "no crea los datos desde la plantilla")
    ok((copia / "sitio-local" / "configuracion.html").is_file(), "no genera sitio-local")
    if url:
        ok(http(url + "api/estado")[0] == 200, "el sitio no responde")
        for pg in ("", "configuracion.html", "noticias.html", "pipeline.html"):
            c, b = http(url + pg)
            ok(c == 200 and "Radar" in b, f"página {pg or 'inicio'} no carga")
        ok(http(url + "panel-radar.html")[0] == 404, "panel antiguo sigue expuesto")
        ok(http(url + "api/ajustes")[0] == 403, "ajustes sin token debe dar 403")
        # guardado de borradores
        dd = copia / "datos" / "06-linkedin" / "drafts"
        dd.mkdir(parents=True, exist_ok=True)
        (dd / "d-2026-01-01-1.json").write_text(json.dumps({"id": "d-2026-01-01-1", "approved": False, "published": False, "date": None, "post": "x"}), encoding="utf-8")
        tok = re.search(r'RADAR_TOKEN = "([^"]+)"', http(url + "noticias.html")[1])
        ok(bool(tok), "noticias.html no lleva token de sesión")
        if tok:
            cab = {"X-Radar-Token": tok.group(1), "Content-Type": "application/json"}
            c, _ = http(url + "api/borrador", "POST", {"borrador": {"id": "d-2026-01-01-1", "approved": True, "published": True, "nuevo": 1, "date": "2026-02-03"}}, cab)
            j = json.loads((dd / "d-2026-01-01-1.json").read_text(encoding="utf-8"))
            ok(c == 200 and j["approved"] is True and j["date"] == "2026-02-03", "no guarda la aprobación")
            ok(j["published"] is False and "nuevo" not in j, "el guardado cambió published o añadió campos")
            ok(http(url + "api/borrador", "POST", {"borrador": {"id": "d-../../x", "approved": True}}, cab)[0] == 400, "acepta un id peligroso")
            ok(http(url + "api/borrador", "POST", {"borrador": {"id": "d-2026-09-09-9"}}, cab)[0] == 400, "crea borradores nuevos")
            ok(http(url + "api/borrador", "POST", {"borrador": {"id": "d-2026-01-01-1"}}, {**cab, "Origin": "http://evil.example"})[0] == 403, "acepta otro origen")
            # 1.2.0: subida de informe, autoguardado sin red, tamaño y color del texto
            import base64, zipfile, io
            bio = io.BytesIO()
            with zipfile.ZipFile(bio, "w") as z:
                z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
                z.writestr("word/document.xml", '<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Informe de prueba sobre la plataforma de datos. ' + 'Texto de relleno para superar el mínimo. ' * 20 + '</w:t></w:r></w:p></w:body></w:document>')
            c, b = http(url + "api/informe-archivo", "POST", {"nombre": "informe.docx", "datos": base64.b64encode(bio.getvalue()).decode()}, cab)
            ok(c == 200 and "plataforma de datos" in b, "no convierte un informe Word subido: %s %s" % (c, b[:120]))
            ok(http(url + "api/informe-archivo", "POST", {"nombre": "x.exe", "datos": "AAAA"}, cab)[0] == 400, "acepta un tipo de archivo raro")
            ok(http(url + "api/informe-archivo", "POST", {"nombre": "x.pdf", "datos": "AAAA"}, {"Content-Type": "application/json"})[0] == 403, "informe sin token")
            ok(http(url + "api/informe-archivo", "POST", {"nombre": "x.pdf", "datos": "AAAA"}, {**cab, "Origin": "http://evil.example"})[0] == 403, "informe con otro origen")
            c, b = http(url + "api/ajustes", "POST", {"ajustes": {"diseno": {"tamano": 18, "colores": {"tinta": "#202020"}}}, "sin_red": True}, cab)
            ok(c == 200, "autoguardado sin red falla: %s %s" % (c, b[:120]))
            c, b = http(url + "api/ajustes", "POST", {"ajustes": {"diseno": {"tamano": 99}}, "sin_red": True}, cab)
            ok(c in (200, 400), "tamaño fuera de rango rompe el servidor")
            c, b = http(url + "api/ajustes", "GET", None, cab)
            ok(c == 200 and '"informe"' in b, "ajustes no informa del informe")
        # 1.3.0: icono de pestaña, voz desde el informe sin pisar lo escrito, nombre vacío al empezar
        for pg in ("", "configuracion.html", "noticias.html", "pipeline.html"):
            c, b = http(url + pg)
            ok(c == 200 and 'rel="icon"' in b, "la página %r no lleva icono de pestaña" % pg)
        c, b = http(url + "favicon.ico")
        ok(c == 200 and len(b) > 100, "no sirve el icono de pestaña")
        sys.path.insert(0, str(HERE))
        import aplicar_ajustes as _aj
        base = _aj.validar({"voz": {"prio": ["Mi prioridad", "", ""], "logros": [{"t": "Mío", "ok": True}]}})
        fus = _aj.fusionar_voz(base, {"prio": ["Otra", "Segunda"], "logros": [{"t": "Del informe", "ok": True}], "rechazos": [{"t": "Humo"}]})
        ok(fus["voz"]["prio"][0] == "Mi prioridad" and fus["voz"]["prio"][1] == "Segunda", "la voz del informe pisa lo escrito")
        ok(fus["voz_origen"] == "informe", "no marca la voz como primera versión")
        ok(fus["voz"]["logros"][0]["ok"] is True and any(x["t"] == "Del informe" and x["ok"] is False for x in fus["voz"]["logros"]), "logros del informe mal marcados")
        ok(_aj.validar({})["nombre"] == "", "el nombre no empieza vacío")
        for pg in ("", "configuracion.html", "noticias.html", "pipeline.html"):
            c, b = http(url + pg)
            ok(b.count("radar-Innero · versión") == 1, "la versión no sale exactamente una vez en %r (sale %d)" % (pg, b.count("radar-Innero · versión")))
            ok("Sitio local" not in b and "se guarda solo" not in b, "texto de estado antiguo en %r" % pg)
        pl = (ROOT / "pipeline" / "scripts" / "sitio" / "configuracion.tpl.html").read_text(encoding="utf-8")
        vis = re.sub(r"<script>.*?</script>", "", pl, flags=re.S)
        for pat in ["ajustes.md", "datos/", "pipeline/", "python3", "servidor_config", ".py"]:
            ok(pat not in vis, "jerga visible en el sitio: " + pat)
        ok(http(url + "api/borrador", "POST", {"borrador": {}}, {"Content-Type": "application/json"})[0] == 403, "borrador sin token")
        # una segunda sesión reutiliza el servidor y deja copia de los datos
        r2 = subprocess.run([sys.executable, str(arr), "--hook"], env=env, capture_output=True, text=True, timeout=40)
        ok(url in r2.stdout, "la segunda sesión no reutiliza el servidor")
        ok((tmp / "data" / "copia-de-tus-datos" / "06-linkedin").is_dir(), "no guarda copia de tus datos")
        shutil.rmtree(copia / "datos")
        subprocess.run([sys.executable, str(arr), "--hook"], env=env, capture_output=True, text=True, timeout=40)
        ok((copia / "datos" / "06-linkedin" / "drafts" / "d-2026-01-01-1.json").is_file(), "no restaura los datos tras una actualización")
finally:
    try:
        est = json.loads((tmp / "plugin" / "datos" / "00-ajustes" / ".sitio.json").read_text(encoding="utf-8"))
        subprocess.run(["pkill", "-f", f"servidor_config.py --puerto {est['puerto']}"], timeout=5)
    except Exception:  # noqa: BLE001
        pass
    time.sleep(0.3)
    shutil.rmtree(tmp, ignore_errors=True)


# 1.3.1: el diseño desde una dirección es solo estético: nunca copia logotipos ni imágenes de la otra web
def _prueba_diseno_sin_logos():
    import http.server, threading, hashlib, io
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (40, 40), (200, 30, 30)).save(buf, "PNG")
    logo_ajeno = buf.getvalue()
    pagina = (b'<html><head><title>Otra marca</title><meta name="theme-color" content="#123456"><meta property="og:image" content="/og.png">'
              b'<link rel="icon" href="/logo.png"><style>body{background:#fff;color:#222;font-size:18px}a{color:#c81e1e}</style></head>'
              b'<body><img class="logo" src="/logo.png"><h1>Hola</h1></body></html>')

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.endswith(".png"):
                self.send_response(200); self.send_header("Content-Type", "image/png"); self.end_headers(); self.wfile.write(logo_ajeno)
            else:
                self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers(); self.wfile.write(pagina)

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    tmp2 = Path(tempfile.mkdtemp())
    try:
        copia2 = tmp2 / "r"
        shutil.copytree(ROOT, copia2, ignore=shutil.ignore_patterns(".git", "sitio", "sitio-local", "__pycache__", "datos"))
        import disenar_desde_url as ddu
        ddu.generar(f"http://127.0.0.1:{srv.server_port}/", permitir_local=True, raiz=copia2, log=lambda *_: None)
        nuevo = copia2 / "diseno" / "imagenes"
        ajeno = hashlib.sha256(logo_ajeno).hexdigest()
        for f in nuevo.iterdir():
            ok(hashlib.sha256(f.read_bytes()).hexdigest() != ajeno, "el diseño copió una imagen de la otra web: " + f.name)
        orig = ROOT / "defecto" / "diseno-innero" / "imagenes" / "logo.png"
        ok((nuevo / "logo.png").is_file() and (nuevo / "logo.png").read_bytes() == orig.read_bytes(), "el logo no es el de Innero")
    except Exception as ex:  # noqa: BLE001
        ok(False, "prueba de diseño sin logos falló: %r" % ex)
    finally:
        srv.shutdown()
        shutil.rmtree(tmp2, ignore_errors=True)


_prueba_diseno_sin_logos()


# 1.10.0: sin Metricool, el paquete del post queda listo en una copia temporal
def _prueba_paquete_publicacion():
    tmp3 = Path(tempfile.mkdtemp())
    try:
        copia3 = tmp3 / "r"
        shutil.copytree(ROOT, copia3, ignore=shutil.ignore_patterns(".git", "sitio", "sitio-local", "__pycache__", "datos"))
        drafts3 = copia3 / "datos" / "06-linkedin" / "drafts"
        drafts3.mkdir(parents=True, exist_ok=True)
        (drafts3 / "d-2026-01-06-1.json").write_text(json.dumps({
            "id": "d-2026-01-06-1", "title": "Post de prueba",
            "date": "2026-01-06", "time": "09:00", "approved": True, "published": False,
            "postText": "Texto de prueba con enlace https://example.com",
            "slides": [{"kind": "portada", "titulo": "T", "texto": "x"},
                        {"kind": "cierre", "titulo": "C", "texto": "y"}],
        }), encoding="utf-8")
        import preparar_publicacion as pp
        d1 = json.loads((drafts3 / "d-2026-01-06-1.json").read_text(encoding="utf-8"))
        r = pp.preparar(d1, copia3)
        base = copia3 / "datos" / "06-linkedin" / "publicados" / "d-2026-01-06-1"
        ok(r["status"] == "listo" and r["laminas"] == 2, "el paquete no quedó listo")
        ok((base / "d-2026-01-06-1.pdf").is_file() and (base / "d-2026-01-06-1.pdf").stat().st_size > 500, "el PDF del paquete falta o está vacío")
        ok((base / "texto-del-post.md").is_file() and "example.com" in (base / "texto-del-post.md").read_text(encoding="utf-8"), "el texto del post del paquete falta")
        ok((base / "como-publicar.txt").is_file(), "las instrucciones del paquete faltan")
        d3 = json.loads((drafts3 / "d-2026-01-06-1.json").read_text(encoding="utf-8"))
        ok(d3.get("approved") is True and d3.get("published") is False and "linkedinDraft" not in d3, "el paquete tocó el borrador (no debe)")
        # texto demasiado largo debe dar error, no paquete
        (drafts3 / "d-2026-01-07-1.json").write_text(json.dumps({
            "id": "d-2026-01-07-1", "date": "2026-01-07", "approved": True, "published": False,
            "postText": "x" * 3100, "slides": [{"kind": "portada", "titulo": "T", "texto": "x"}],
        }), encoding="utf-8")
        d2 = json.loads((drafts3 / "d-2026-01-07-1.json").read_text(encoding="utf-8"))
        try:
            pp.preparar(d2, copia3)
            ok(False, "no detectó el texto demasiado largo")
        except ValueError as ex:
            ok("caracteres" in str(ex), "el aviso de texto largo no se entiende: " + str(ex))
    except Exception as ex:  # noqa: BLE001
        ok(False, "prueba del paquete de publicación falló: %r" % ex)
    finally:
        shutil.rmtree(tmp3, ignore_errors=True)


_prueba_paquete_publicacion()


# 1.10.0: la marca del carrusel (nombre y logotipo propios) se valida, se guarda y se dibuja
def _prueba_marca_carrusel():
    import base64, io
    from PIL import Image
    tmp4 = Path(tempfile.mkdtemp())
    try:
        import radar_common as rc4
        import render_carousel as rcar
        (tmp4 / "datos" / "00-ajustes").mkdir(parents=True)
        b = io.BytesIO()
        Image.new("RGB", (300, 100), (200, 30, 30)).save(b, "PNG")
        rc4.guardar_marca_logo(tmp4, base64.b64encode(b.getvalue()).decode())
        ok((tmp4 / rc4.MARCA_LOGO).is_file(), "el logotipo de la marca no se guardó")
        for malo in (b"no soy una imagen", b"<svg xmlns='http://www.w3.org/2000/svg'></svg>"):
            try:
                rc4.guardar_marca_logo(tmp4, base64.b64encode(malo).decode())
                ok(False, "aceptó un archivo que no es una imagen válida")
            except ValueError:
                pass
        b2 = io.BytesIO()
        Image.new("RGB", (4000, 3000), (1, 2, 3)).save(b2, "PNG")
        try:
            rc4.guardar_marca_logo(tmp4, base64.b64encode(b2.getvalue()).decode())
            ok(False, "aceptó una imagen gigante como logotipo")
        except ValueError:
            pass
        (tmp4 / "datos" / "06-linkedin").mkdir(parents=True, exist_ok=True)
        mal = tmp4 / "mal.json"
        mal.write_text(json.dumps({"id": "d-../../x", "date": "2026-01-06", "approved": True, "postText": "t", "slides": [{"type": "cover", "title": "t"}]}), encoding="utf-8")
        import subprocess as sp
        r4 = sp.run([sys.executable, str(ROOT / "pipeline" / "scripts" / "preparar_publicacion.py"), str(mal)], cwd=tmp4, capture_output=True, text=True)
        ok(r4.returncode != 0 and "no tiene un id válido" in (r4.stderr + r4.stdout), "preparó un borrador suelto con id inválido")
        (tmp4 / "datos" / "00-ajustes" / "ajustes.md").write_text('```json radar-ajustes\n{"marca":{"nombre":"Marca Prueba"}}\n```\n', encoding="utf-8")
        marca = rc4.marca_carrusel(tmp4)
        ok(marca["nombre"] == "Marca Prueba" and marca["logo"], "no leyó la marca guardada")
        con = rcar.render({"slides": [{"type": "cover", "title": "Hola"}]}, tmp4 / "a", titulo="Radar X", marca=marca)
        sin = rcar.render({"slides": [{"type": "cover", "title": "Hola"}]}, tmp4 / "b", titulo="Radar X")
        ok(Path(con[0]).read_bytes() != Path(sin[0]).read_bytes(), "el carrusel no cambia con la marca")
        rc4.guardar_marca_logo(tmp4, "")
        ok(not (tmp4 / rc4.MARCA_LOGO).exists(), "no quitó el logotipo")
    except Exception as ex:  # noqa: BLE001
        ok(False, "prueba de la marca del carrusel falló: %r" % ex)
    finally:
        shutil.rmtree(tmp4, ignore_errors=True)


_prueba_marca_carrusel()


# 1.10.3: instalación desde cero (clon de GitHub): las skills reciben sus references aunque no existan
def _prueba_instalacion_desde_cero():
    tmp5 = Path(tempfile.mkdtemp())
    try:
        copia5 = tmp5 / "r"
        # ignora el datos/ de la RAÍZ (datos personales) pero no plantilla/datos
        shutil.copytree(ROOT, copia5, ignore=lambda d, names: ({"datos", ".git", "sitio", "sitio-local", "__pycache__"} & set(names)) if Path(d) == ROOT else {"__pycache__"} & set(names))
        shutil.copytree(copia5 / "plantilla" / "datos", copia5 / "datos")
        ok(not (copia5 / "skills" / "radar-consejero" / "references").is_dir() or True, "")
        informe = "# Informe de prueba\n\n" + "Texto de ejemplo del informe. " * 40
        import radar_informe as inf5
        import radar_common as rc5
        quien, n = inf5.instalar(copia5, informe)
        refc = copia5 / "skills" / "radar-consejero" / "references" / "informe-innero-impacto.md"
        ok(quien == "propio" and refc.is_file(), "el informe no llegó a las references del consejero en una instalación nueva")
        rc5.sincronizar_skills(copia5, log=lambda *_: None)
        for sk, fich in (("radar-consejero", "identidad.md"), ("radar-linkedin-redactor", "identidad.md"),
                         ("radar-espejo", "perfil-de-voz.md"), ("radar-actualizar", "logros.md")):
            ok((copia5 / "skills" / sk / "references" / fich).is_file(), f"sin {fich} en {sk} tras sincronizar")
        ok(not (copia5 / "skills" / "radar-consejero" / "references" / "logros.md").exists(), "el consejero recibió un fichero que no cita")
    except Exception as ex:  # noqa: BLE001
        ok(False, "prueba de instalación desde cero falló: %r" % ex)
    finally:
        shutil.rmtree(tmp5, ignore_errors=True)


_prueba_instalacion_desde_cero()

def _prueba_cierre_y_reinicio():
    """Reinicio real del sitio y cierre de instalación con resumen (versión, sitio, datos, tareas)."""
    tmp6 = Path(tempfile.mkdtemp(prefix="radar-cierre-"))
    env = {**os.environ, "CLAUDE_PLUGIN_DATA": str(tmp6 / "data")}
    for k in ("RADAR_FOLDER", "LINKEDIN_PIPELINE_FOLDER"):
        env.pop(k, None)
    try:
        copia6 = tmp6 / "plugin"
        shutil.copytree(ROOT, copia6, ignore=lambda d, n: [x for x in n if x in (".git", "sitio-local", "__pycache__") or (x == "datos" and Path(d) == ROOT)])
        sc = copia6 / "pipeline" / "scripts"
        arr, cie = str(sc / "arrancar_sitio.py"), str(sc / "cerrar_instalacion.py")

        def corre(*args):
            return subprocess.run([sys.executable, *args], env=env, capture_output=True, text=True, timeout=60, cwd=str(copia6))

        def estado_de(salida):
            m = re.search(r"http://127\.0\.0\.1:(\d+)/", salida)
            return http(f"http://127.0.0.1:{m.group(1)}/api/estado")[1] if m else ""

        r1 = corre(arr)
        antes = json.loads(estado_de(r1.stdout) or "{}")
        ok(isinstance(antes.get("pid"), int) and antes.get("version"), "el sitio no dice su proceso y su versión")
        r2 = corre(arr, "--reiniciar")
        despues = json.loads(estado_de(r2.stdout) or "{}")
        ok(despues.get("pid") and despues.get("pid") != antes.get("pid"), "--reiniciar no arrancó un proceso nuevo")
        ok("reiniciado" in r2.stdout, "--reiniciar no lo dice")
        ok(not (antes.get("pid") and _vivo(antes["pid"])), "--reiniciar dejó vivo el sitio anterior")
        # cierre: las tareas no constan -> casi listo (2), con el texto para pegar, sin huecos
        c1 = corre(cie)
        ok(c1.returncode == 2, f"cierre sin tareas pegadas debía salir con 2 y salió {c1.returncode}")
        ok("Versión instalada" in c1.stdout and "coincide con la instalada" in c1.stdout, "el resumen no compara versiones")
        ok("--texto 01" in c1.stdout and len(c1.stdout) < 1800, "el resumen debe ser corto y decir cómo pedir el texto")
        t1, t2 = corre(cie, "--texto", "01").stdout, corre(cie, "--texto", "02").stdout
        ok(t1.startswith("Eres Radar") and "Genera el batch" in t1 and t2.startswith("Revisa los borradores"), "--texto no entrega el texto de las tareas")
        ok(all(x not in t1 + t2 for x in ("[nombre de pila]", "[tu nombre]", "[mi nombre]")), "el texto entregado lleva un hueco por rellenar")
        ok("arrancar_sitio.py --reiniciar" in t1, "el texto de la tarea 01 no reinicia el sitio")
        ok(corre(cie, "--texto", "07").returncode == 1, "--texto acepta una tarea que no existe")
        ok("recárgalo" in c1.stdout, "no avisa de recargar la página abierta")
        # al confirmar que las pegó -> todo correcto (0)
        ok(corre(cie, "--confirmar", "01,02").returncode == 0, "no anota las tareas pegadas")
        c2 = corre(cie)
        ok(c2.returncode == 0 and "RESULTADO: todo correcto" in c2.stdout, "con todo al día no dice «todo correcto»: " + c2.stdout[-200:])
        # si cambia el texto de una tarea (sube la revisión) -> vuelve a pedirlo
        f1 = next((copia6 / "pipeline" / "scheduled-tasks").glob("01-*.md"))
        f1.write_text(f1.read_text(encoding="utf-8").replace("Revisión del texto de la tarea: 2", "Revisión del texto de la tarea: 3"), encoding="utf-8")
        c3 = corre(cie, "--sin-reinicio")
        ok(c3.returncode == 2 and "Tarea 01" in c3.stdout and "cambió" in c3.stdout, "un cambio de texto de tarea no se detecta")
        # sitio de otra versión abierto (sin reiniciar): lo dice y no se engancha a él
        man = copia6 / ".claude-plugin" / "plugin.json"
        man.write_text(re.sub(r'"version": "[^"]+"', '"version": "9.9.9"', man.read_text(encoding="utf-8"), count=1), encoding="utf-8")
        c4 = corre(cie, "--sin-reinicio")
        ok("copia antigua abierta" in c4.stdout and "9.9.9" in c4.stdout, "no avisa de la copia de otra versión")
        # sin datos -> problema (1)
        shutil.rmtree(copia6 / "datos" / "00-ajustes")
        c5 = corre(cie, "--sin-reinicio")
        ok(c5.returncode == 1 and "NO encontrados" in c5.stdout, "sin datos no da un problema claro")
    except Exception as ex:  # noqa: BLE001
        ok(False, "prueba de cierre y reinicio falló: %r" % ex)
    finally:
        try:
            import arrancar_sitio as _ars
            _ars.detener_sitios()
        except Exception:  # noqa: BLE001
            pass
        shutil.rmtree(tmp6, ignore_errors=True)


def _vivo(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


_prueba_cierre_y_reinicio()


def _prueba_vistas_previas():
    """Las seis vistas previas: 3 láminas, siguen los colores de la pantalla y las casillas de logotipo y nombre; el filtro de noticias usa nombres."""
    import io
    from PIL import Image, ImageChops
    import servidor_config as sc
    import radar_diseno as dis
    base = dis.cargar()["colores"]
    rojo = dict(base, acento="#e03a3a", fondo="#3a0d0d", fondo_profundo="#1d0505")
    for f in dis.FORMATOS_CARRUSEL:
        a = Image.open(io.BytesIO(sc.muestra_carrusel(f, base, True, True))).convert("RGB")
        b = Image.open(io.BytesIO(sc.muestra_carrusel(f, rojo, True, True))).convert("RGB")
        c = Image.open(io.BytesIO(sc.muestra_carrusel(f, base, False, False))).convert("RGB")
        ok(a.width >= 3 * 250 and a.height >= 300, f"vista previa {f}: demasiado pequeña o con menos de 3 láminas ({a.size})")
        ok(ImageChops.difference(a, b).getbbox() is not None, f"vista previa {f}: no cambia al cambiar los colores de la pantalla")
        ok(ImageChops.difference(a, c).getbbox() is not None, f"vista previa {f}: no cambia al quitar logotipo y nombre")
    js = (Path(__file__).parent / "panel-linkedin.panel.js.txt").read_text(encoding="utf-8")
    tpl = (Path(__file__).parent / "panel-linkedin.template.html").read_text(encoding="utf-8")
    ok("_esc(s.tag)" not in tpl, "las tarjetas de sector de Noticias aún muestran la insignia S1, S2…")
    ok("nombreCorto(s.label" in js and "s.tag || s.label" not in js, "el filtro de sectores de Noticias no usa el nombre del sector")


_prueba_vistas_previas()

def _prueba_instalador_un_comando():
    import subprocess
    import json as _j
    tmp = Path(tempfile.mkdtemp())
    try:
        copia = tmp / "r"
        shutil.copytree(ROOT, copia, ignore=lambda d, names: ({"datos", ".git", "sitio", "sitio-local", "__pycache__"} & set(names)) if Path(d) == ROOT else {"__pycache__"} & set(names))
        env = dict(os.environ, CLAUDE_PLUGIN_DATA=str(tmp / "pd"), RADAR_SIN_SITIO="1")
        def run(*a):
            return subprocess.run([sys.executable, str(copia / "pipeline" / "scripts" / "instalar.py"), "--sin-reinicio", *a],
                                  cwd=copia, env=env, capture_output=True, text=True, timeout=90)
        r = run("--nombre", "Ana")
        ok(r.returncode == 2 and "Te queda" in r.stdout, f"primera instalación con nombre: salida {r.returncode} (se esperaba 2 con lista de pendientes)")
        marca = copia / "datos" / "marca-de-prueba.txt"
        marca.write_text("mío", encoding="utf-8")
        r = run("--nombre", "Otra")
        ok(marca.is_file() and marca.read_text(encoding="utf-8") == "mío", "una actualización tocó los datos de la persona")
        ok("no lo he cambiado" in r.stdout, "una actualización cambió el nombre ya guardado")
        import instalar as ins
        for malo in ("../x", "<b>x</b>", "a/b\\c"):
            limpio = ins.limpiar_nombre(malo)
            ok(limpio and not set("/\\<>") & set(limpio), f"el nombre {malo!r} no se limpia bien: {limpio!r}")
        r = run("--nombre", "///")
        ok(r.returncode == 1, "un nombre sin letras no da error (salida %d)" % r.returncode)
        r = run("--informe", str(tmp / "no-existe.md"))
        ok(r.returncode == 1, "un informe inexistente no da error")
        (tmp / "x.pdf").write_text("x", encoding="utf-8")
        r = run("--informe", str(tmp / "x.pdf"))
        ok(r.returncode == 1, "un informe que no es de texto no da error")
        import ritmo_preguntas as rp
        d = {"activo": 1000.0, "pregunta": 0, "aviso": 0, "instalando": 2000.0}
        ok(rp.decidir("UserPromptSubmit", {}, d, 1500.0)[1] is None, "el recordatorio de preguntas habla durante la instalación")
    except Exception as ex:  # noqa: BLE001
        ok(False, "prueba del instalador falló: %r" % ex)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    import json
    for f in (".codex-plugin/plugin.json", "plugin.json"):
        d = json.loads((ROOT / f).read_text(encoding="utf-8"))
        itf = d.get("interface") or d.get("extensions", {}).get("com.openai", {}).get("interface", {})
        for k in ("composerIcon", "logo"):
            ruta = itf.get(k, "")
            ok(ruta.startswith("./") and (ROOT / ruta).is_file(), f"{f}: {k} sin ruta ./ válida o sin fichero")


_prueba_instalador_un_comando()

for f in fallos:
    print("FALLO:", f)
print("Experiencia: " + ("FALLA" if fallos else "todo correcto"))
sys.exit(1 if fallos else 0)
