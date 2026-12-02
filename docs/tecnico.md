# Documentación técnica

Lo que no hace falta para usar el plugin pero sí para mantenerlo, regenerarlo o publicar una copia. Para instalarlo, empieza por el `README.md`; para el día a día, `docs/guia-chatgpt.md` y `docs/guia-claude.md`.

## El sitio y los paneles

- `python3 pipeline/scripts/construir_sitio.py` genera tu sitio con tus datos en `sitio-local/`; con `--vacio`, la versión genérica en `sitio/` (la que se publica). Se ejecuta solo al instalar, al cambiar el diseño o al generar el panel de LinkedIn.
- `python3 pipeline/scripts/servidor_config.py` sirve el sitio en `http://127.0.0.1:8765/` (solo tu ordenador) y permite guardar. Escucha solo en 127.0.0.1, rechaza peticiones cuyo Host no sea local (contra DNS rebinding), exige un token aleatorio de sesión (cabecera X-Radar-Token) y un Origin propio (contra CSRF), limita el cuerpo a 450 KB y se cierra tras 12 horas sin uso.
- `python3 pipeline/scripts/arrancar_sitio.py` lo deja todo en marcha (lo usa el hook de Claude Code; `--abrir` abre el navegador).
- `python3 pipeline/scripts/build_panel_linkedin.py` regenera `panel-linkedin.html` (Pool de noticias y Calendario de 7 días); la página Noticias del sitio es ese mismo panel.
- `python3 pipeline/scripts/aplicar_diseno.py` regenera el sitio y el panel tras editar a mano `diseno/`. `python3 pipeline/scripts/disenar_desde_url.py <url>` cambia el diseño desde una web (solo colores, tipografías, tamaño y color del texto; `--defecto` vuelve a Innero).

## Tu informe y tus datos

- `python3 pipeline/scripts/configurar_informe.py tu-informe.md` carga tu informe; `--defecto` vuelve al de ejemplo y `--estado` dice cuál se usa. `convertir_informe.py` pasa PDF/DOCX a Markdown.
- Los `references/` de cada skill son copias de `datos/` para subir al plugin: cuando un md cambia, se copia encima y se resube.
- `aplicar_ajustes.py` aplica los cambios del sitio (`--comprobar` los muestra antes) y guarda copias en `datos/00-ajustes/copias/` (las 8 últimas de cada fichero, solo para tu usuario).

## Variables y manifiestos

- `RADAR_FOLDER`: ruta del plugin cuando los scripts no la encuentran solos. `CLAUDE_PLUGIN_DATA`: carpeta de datos del plugin en Claude Code (copia de seguridad de `datos/` cada sesión).
- `.claude-plugin/plugin.json`: manifiesto de Claude (nombre, versión, y el nombre de pila que se pide al activarlo, con "Valen" por defecto). `.claude-plugin/marketplace.json`: el repo como marketplace de Claude. `.codex-plugin/plugin.json` y `.agents/plugins/marketplace.json`: lo equivalente para ChatGPT/Codex, con los iconos en `assets/`.
- `hooks/hooks.json`: en Claude Code, arranca el sitio al abrir sesión y recuerda preguntar al menos cada 10 minutos.

## Metricool (opcional)

- Requiere un plan de Metricool con API. Copia `pipeline/config/.env.example` a `pipeline/config/.env` y rellénalo en tu ordenador; nunca en el chat ni en el repo.
- Comprueba: `python3 pipeline/scripts/publish_to_metricool.py --test-credentials`. Simula: `python3 pipeline/scripts/publish_due_drafts.py --dry-run`. Sin Metricool, `python3 pipeline/scripts/preparar_publicacion.py` genera en `datos/06-linkedin/publicados/<id>/` el paquete de cada aprobado (carrusel en PDF vía Pillow, texto del post y pasos): la vía de publicación por navegador que describe `pipeline/scheduled-tasks/02-publicar-aprobados.md`.
- El sandbox de ChatGPT o Claude puede no tener internet saliente ni tu `.env`: en ese caso ejecuta el publicador en tu ordenador o publica a mano.

## Carruseles

`python3 pipeline/scripts/render_carousel.py datos/06-linkedin/drafts/<id>.json <carpeta-salida> [--pdf salida.pdf]` genera 9 PNG de 1080x1350 con el diseño de `diseno/`. Necesita Pillow (`pip install pillow`).

## Pruebas (las cuatro revisiones de cada versión)

- `python3 pipeline/scripts/comprobar_version.py`: una sola versión en todo el repo (manifiestos, CHANGELOG, las cuatro páginas del sitio) y ninguna página HTML suelta fuera del sitio. `--fijar` corrige el sitio.
- `python3 pipeline/scripts/comprobar_privacidad.py`: avisa de datos personales, teléfonos, correos y tokens antes de publicar. Con `--hook` se instala como pre-commit.
- `python3 pipeline/scripts/probar_seguridad.py`: la descarga de diseño rechaza direcciones internas, esquemas raros y trucos de URL (SSRF), y los ajustes no aceptan direcciones que no sean públicas.
- `python3 pipeline/scripts/probar_experiencia.py`: en una copia temporal, comprueba hooks, skills, lenguaje sin jerga, vías de instalación completas, el sitio arrancando y respondiendo, el guardado de borradores con sus límites (token, origen, ids seguros) y la copia y restauración de datos.

## Publicar tu copia en GitHub

- `.gitignore` excluye lo personal: `datos/`, `sitio-local/`, los paneles con tus datos, los certificados, `.env` y las salidas del pipeline. Lo público es la estructura, las skills, los scripts, la plantilla, el sitio genérico y la documentación.
- Pasos: `git init && git add . && git commit -m "radar-Innero <versión>"`, crea el repo en GitHub y `git remote add origin ... && git push -u origin main`. Ejecuta antes `comprobar_privacidad.py` y comprueba con `git status` que ningún fichero personal se cuela.
- `LICENSE` es MIT, con el copyright de Alfonso Sainz de Baranda (linkedin-pipeline). Créditos completos en `NOTICE.md`.
