# radar-Innero · Identidad profesional y pipeline de LinkedIn

Un plugin de skills que convierte tu **informe de Innero Impacto** (método RADAR de Arancha Ruiz Bachs) en una identidad profesional sintética que escribe como tú, te aconseja con honestidad, mantiene tus ficheros al día y mueve tu pipeline de LinkedIn de la noticia al post, siempre con tu aprobación.

Pensado para cualquier persona que tenga su informe de Innero Impacto, y para funcionar igual en **ChatGPT** y en **Claude** (claude.ai, Cowork y Claude Code): las skills siguen la especificación abierta Agent Skills y el zip trae el manifiesto `.claude-plugin/plugin.json`. Todo vive en ficheros Markdown bien estructurados: son la única fuente de verdad, y nada se inventa.

## Qué incluye

| Pieza | Para qué |
|---|---|
| `skills/radar-espejo` | Escribe como tú: posts, bios, pitches, mensajes |
| `skills/radar-consejero` | Habla contigo desde tu RADAR y te reta |
| `skills/radar-actualizar` | Propone cambios cuando hay material nuevo |
| `skills/radar-linkedin` | Coordina el pipeline de LinkedIn de la noticia al post y al aprendizaje |
| `skills/radar-linkedin-curador` | Lista las noticias del día (de todos tus sectores) y te deja elegir por número |
| `skills/radar-linkedin-redactor` | Post y carrusel de 9 slides con tu voz, tras cuatro preguntas por noticia |
| `pipeline/` | Scripts (carruseles, panel, Metricool), tareas programadas y ejemplos |
| `.codex-plugin/plugin.json` | Manifiesto para ChatGPT/Codex: versión, autor, enlaces e icono (`assets/`) |
| `hooks/hooks.json` | Claude Code: al abrir sesión deja en marcha tu sitio local y recuerda preguntar al menos cada 10 minutos |
| `.claude-plugin/plugin.json` | Manifiesto del plugin para Claude (nombre, versión y nombre de pila que se pide al activarlo) |
| `panel-radar.html` | Tu sitio local: tu RADAR, el pipeline, tu voz y Ajustes (nombre editable) |
| `sitio/` | El sitio del plugin, genérico: `index.html` (inicio), `configuracion.html`, `noticias.html` y `pipeline.html`. Tu versión con tus datos se genera en `sitio-local/` con `construir_sitio.py` y se sirve en local con `servidor_config.py` (guarda directamente en tus ficheros). `configuracion.html` sirve también como artifact (Claude) o sitio (ChatGPT) |
| `panel-linkedin.html` | Pool de noticias, Calendario de 7 días y borradores con aprobación |
| `datos/` | Tus ficheros md, la única fuente de verdad |
| `diseno/` | Sistema de diseño en carpeta aparte; cambiable con una URL |
| `defecto/` | Informe por defecto y diseño original de Innero |
| `plantilla/` | La misma estructura vacía, para empezar con tu propio informe |

## Nombre del asistente

El asistente se llama **Radar** seguido del nombre de pila de quien lo instala (por ejemplo, Radar Valen). El nombre es una variable de la instalación: el asistente lo obtiene al instalar el plugin, del nombre o usuario de quien lo instala cuando la plataforma lo permite (en Claude Code se pide al activar el plugin; en ChatGPT puede salir de la memoria o del perfil), y si no, lo pregunta en el primer arranque. El zip trae "Valen" por defecto. Se guarda en `datos/00-ajustes/ajustes.md`, que leen las skills y los paneles, y se cambia cuando quieras en el sitio local (`panel-radar.html`, Ajustes).

## El pipeline de LinkedIn

```
batch diario         tú eliges            redactor: artículo,      tú revisas       publicación        aprendizaje
tus sectores     →    por número      →    posiciones, 4 preguntas  y apruebas   →   Metricool o    →   registro y mejora
(los que añadas)      (1 a 3, máx. 5)      post + carrusel de 9                      manual             de criterios
```

- Dos paradas obligatorias: **eliges las noticias** y **apruebas el borrador**. Nada se publica ni se programa sin tu OK explícito.
- La voz sale de `datos/02-voz/perfil-de-voz.md`: tus rechazos con su fuerza, tu mecánica, tus prioridades. Las cifras que no salgan de tus ficheros llevan `[verifica cifra]`.
- Metricool es opcional: las credenciales van en `pipeline/config/.env`, en tu ordenador, nunca en el chat ni en el repo.
- El batch y el publicador son tareas programadas (`pipeline/scheduled-tasks/`), en ChatGPT (Scheduled) o en Claude (tareas de Cowork / rutinas de Claude Code). El sandbox puede perder lo que escribe y puede no tener internet saliente: tu carpeta local es la versión buena. Ver `docs/guia-chatgpt.md` y `docs/guia-claude.md`.

## Estructura

```
radar-Innero/
├── .claude-plugin/plugin.json  ← manifiesto para Claude (claude.ai, Cowork, Claude Code)
├── README.md · LICENSE · NOTICE.md · CHANGELOG.md · BOOTSTRAP_PROMPT.md
├── panel-radar.html            ← tu panel RADAR local (personal, no se publica)
├── sitio/                      ← el sitio del plugin (genérico) · sitio-local/ = el tuyo (no se publica)
├── panel-linkedin.html         ← panel del pipeline con tus datos (no se publica)
├── diseno/                     ← sistema de diseño (colores, tipografías, imágenes), editable a mano
├── defecto/                    ← informe por defecto y copia del diseño de Innero
├── datos/                      ← tus md (personales, no se publican)
│   ├── 00-ajustes/             ← nombre de pila y título del sitio
│   ├── 01-identidad/ · 02-voz/ · 03-logros/ · 04-pendientes/
│   ├── 05-fuentes/             ← tu informe de Innero Impacto (no se edita)
│   └── 06-linkedin/            ← sectores.json, criterios, calendario, news/, drafts/, registro
├── pipeline/                   ← scripts/ · scheduled-tasks/ · config/ · sample-data/
├── docs/                       ← guías de ChatGPT y de Claude, diseño Innero
├── plantilla/                  ← estructura vacía, con panel-linkedin.html genérico
└── skills/                     ← seis skills, cada una con sus references/
```

## Empezar con tu informe de Innero Impacto

1. Clona el repo y copia `plantilla/datos/` como tu `datos/` personal.
2. Convierte tu informe de Innero Impacto a Markdown y guárdalo en `datos/05-fuentes/informe-innero-impacto.md`.
3. Escribe tu nombre de pila en `datos/00-ajustes/ajustes.md` (o en Ajustes del sitio local; el arranque guiado te lo propone). Rellena `datos/01-identidad/identidad.md` con tu RADAR (QUÉ, CÓMO, PARA QUIÉN, PARA QUÉ) y completa tu voz desde el panel: lo que no se pueda deducir queda `[por completar]`, nunca se inventa.
4. Instala el plugin en tu asistente: guía de ChatGPT en `docs/guia-chatgpt.md` y guía de Claude en `docs/guia-claude.md`.
5. Prueba: `Preséntate según tu RADAR` y `qué tenemos hoy`.

Arranque rápido con un asistente: pega el contenido de `BOOTSTRAP_PROMPT.md` en un chat nuevo de ChatGPT o de Claude con este repo a la vista.

## Publicar en GitHub

El repo nace listo para publicar:

- `.gitignore` excluye lo personal: `datos/`, los paneles con tus datos, los certificados, `.env` y las salidas del pipeline. Lo público es la estructura, las skills, los scripts, la plantilla, el panel genérico y la documentación.
- `LICENSE` es MIT, con el copyright de Alfonso Sainz de Baranda (linkedin-pipeline). Créditos completos en `NOTICE.md`. La metodología RADAR es de Arancha Ruiz Bachs / Innero: este repo no la distribuye, solo se apoya en el informe que cada persona ya tiene.
- `CHANGELOG.md` lleva la historia de versiones.

Pasos: `git init && git add . && git commit -m "radar-Innero <versión>"`, crea el repo en GitHub y `git remote add origin ... && git push -u origin main`. Comprueba con `git status` que ningún fichero personal se cuela antes del primer push.

## Informe: el tuyo o el de por defecto

El plugin trabaja con el informe de Innero Impacto de quien lo instala. Si no has cargado el tuyo, usa `defecto/informe-innero-impacto.md` y las skills te avisan de que no es el tuyo.

- Carga el tuyo desde el panel (pestaña Tú) o con `python3 pipeline/scripts/configurar_informe.py tu-informe.md`. Se guarda en `datos/05-fuentes/` y se copia a las `references/` de las skills.
- `python3 pipeline/scripts/configurar_informe.py --defecto` vuelve al de por defecto; `--estado` dice cuál se usa.

## Sistema de diseño (carpeta aparte)

El diseño vive en `diseno/`, fuera del núcleo: `diseno.json` (paleta, tipografías, imágenes), `fuentes/` e `imagenes/`. Por defecto es el de Innero. Se puede editar a mano y regenerar los paneles con `python3 pipeline/scripts/aplicar_diseno.py`; ver `diseno/LEEME.md`.

Para cambiarlo con una dirección web, abre el sitio de configuración (`python3 pipeline/scripts/servidor_config.py`, solo en tu ordenador), sección Diseño, y pega la URL de un sitio público: lee sus colores, tipografía y tamaño de texto (nunca logotipos ni imágenes) y regenera los paneles. Por terminal: `python3 pipeline/scripts/disenar_desde_url.py <url>`; `--defecto` vuelve al de Innero. La descarga es segura (solo sitios públicos, límites de tamaño y tiempo, nada se ejecuta; ver `pipeline/scripts/radar_web.py`) y la copia anterior queda en `diseno-copias/`.

## Privacidad y protección de datos
- Tus datos (voz, identidad, logros, pendientes, borradores, ajustes y copias) viven solo en `datos/` y `sitio-local/`, ambos fuera de Git. El repo público lleva únicamente contenido genérico.
- La web de configuración no envía nada a ningún servidor: sin red, sin analítica, sin recursos externos. «Recordar en este navegador» está apagado por defecto.
- `aplicar_ajustes.py` guarda copias previas en `datos/00-ajustes/copias/` (carpeta solo para tu usuario, las 8 últimas de cada fichero). Bórralas cuando quieras.
- Antes de subir a GitHub ejecuta `python3 pipeline/scripts/comprobar_privacidad.py`: avisa de ficheros personales, teléfonos, correos y tokens. Con `--hook` se instala como pre-commit y lo hace solo.
- El sitio local solo escucha en tu ordenador (127.0.0.1), no manda nada fuera, no instala servicios y se cierra solo tras 12 horas sin uso.
- En Claude Code, cada sesión guarda una copia de `datos/` en el directorio de datos del plugin (`~/.claude/plugins/data/`, solo para tu usuario) para recuperarla tras una actualización. El recordatorio de preguntas guarda solo tres marcas de hora, sin texto.
- Para borrar todo lo tuyo: elimina `datos/`, `sitio-local/`, los paneles `panel-*.html` y esa copia.

## Aviso

RADAR e Innero Impacto son metodología de Arancha Ruiz Bachs (Innero, innero.pro). Este plugin se entrega montado con los datos de su autor (identidad, panel e informe por defecto) y se personaliza con los de cada persona al instalarlo. El pipeline de LinkedIn está adaptado de linkedin-pipeline, de Alfonso Sainz de Baranda (Growth4U, MIT). Autor del plugin: Valentin Ruiz. Los iconos e imágenes de Innero son de Innero y no hay constancia de permiso de redistribución: confírmalo con Innero antes de publicar. El informe por defecto lleva datos personales de su autor y no se publica. Todo texto que genera es un borrador para revisión de su autor.
