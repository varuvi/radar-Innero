# Guía de instalación en ChatGPT

Cómo montar radar-Innero en ChatGPT: las seis skills dentro de un plugin, las dos tareas programadas y el sitio local. Escrita para quien tiene su informe de Innero Impacto. (¿Usas Claude? Ver `docs/guia-claude.md`.)

Pipeline de LinkedIn adaptado de **linkedin-pipeline**, de Alfonso Sainz de Baranda (Growth4U), licencia MIT. Ver `NOTICE.md`.

## Cómo encaja cada pieza

| Pieza | Dónde vive | Para qué |
|---|---|---|
| Skills (`skills/`) | Plugin de ChatGPT (creado con @plugin-creator) | El asistente "Radar <nombre>": identidad, voz, consejo, pipeline de LinkedIn |
| Tareas programadas (`pipeline/scheduled-tasks/`) | Tareas programadas de ChatGPT (Scheduled) | Batch diario (07:08) y publicador (08:00) |
| Scripts (`pipeline/scripts/`) | Tu ordenador (o el sandbox de ChatGPT) | Carruseles, paneles, informe y publicación en Metricool |
| El sitio del plugin (`sitio/`; tu copia con tus datos se genera en `sitio-local/`) | Tu ordenador | Inicio, tu configuración (nombre, informe, voz, sectores y diseño), las noticias y el pipeline |
| Panel de LinkedIn (`panel-linkedin.html`) | Tu ordenador | Elegir noticias, revisar y aprobar borradores, calendario (el mismo panel es la página Noticias del sitio) |
| `datos/` | Tu ordenador | La versión buena de tus ficheros |

Los GPT personalizados se retiran el 11 de diciembre de 2026 (FAQ oficial de OpenAI; algunos espacios Enterprise con aplazamiento aprobado tienen hasta el 28 de febrero de 2027). El camino de ChatGPT son los plugins con skills. Las skills de ChatGPT siguen el mismo formato SKILL.md que las de Claude, así que este plugin sirve en ambas plataformas.

## Instalación

1. **Prepara `datos/` en tu ordenador.** Descomprime el zip. Copia `plantilla/datos/` como tu `datos/` si empiezas de cero. Convierte tu informe de Innero Impacto a Markdown y cárgalo desde el panel (sección Informe) o con `python3 pipeline/scripts/configurar_informe.py tu-informe.md`; si no tienes uno, el plugin usa el informe por defecto de `defecto/` y te lo avisa. Rellena `datos/01-identidad/identidad.md` desde tu informe; lo que no se pueda deducir queda `[por completar]`.
2. **Pon tu nombre.** ChatGPT no entrega al plugin un campo con tu nombre al instalarlo: si la memoria está activada, el asistente puede conocerlo y te lo confirmará en el primer arranque; si no, te lo pregunta (el BOOTSTRAP_PROMPT lo cubre) y lo guarda en `datos/00-ajustes/ajustes.md`. También puedes escribirlo en Ajustes del sitio local. El valor que trae el zip por defecto es "Valen". El asistente se llama "Radar" seguido de tu nombre.
3. **Configura tus sectores.** Abre el sitio de configuración (`sitio/configuracion.html`, paso LinkedIn): añade, quita y describe todos los sectores que quieras (hasta 12), con sus noticias por día y tu cadencia. El batch busca noticias de todos. También puedes editar `datos/06-linkedin/sectores.json`. Las franjas de la cadencia son una propuesta [por confirmar].
4. **Crea el plugin.** En ChatGPT, abre un chat y menciona a `@plugin-creator`. Sube las seis skills de `skills/` (`radar-espejo`, `radar-consejero`, `radar-actualizar`, `radar-linkedin`, `radar-linkedin-curador` y `radar-linkedin-redactor`), cada una con su `SKILL.md` y su `references/`, y pide que las incluya en un plugin llamado radar-Innero. No reescribas los `SKILL.md`. Como icono del plugin, sube `assets/icon.png` como icono y `assets/logo.png` como logo (el icono de Innero). Si importas el zip, `.codex-plugin/plugin.json` ya los declara, con versión, autor, la web de Innero y el GitHub del plugin. Sube también `pipeline/` y `datos/` si el plugin admite ficheros auxiliares; si no, súbelos al proyecto o al espacio de trabajo desde el que lances el pipeline.
5. **Prueba.** Instala el plugin cuando te lo proponga, abre un chat nuevo y selecciónalo con `@`. `Preséntate según tu RADAR`. Después `qué tenemos hoy` (necesita un batch; para una prueba, usa los ejemplos de `pipeline/sample-data/`).
6. **Crea las tareas programadas.** En Scheduled (barra lateral) > New task, con el prompt de `pipeline/scheduled-tasks/01-batch-diario.md` y `02-publicar-aprobados.md`, con el nombre sugerido de cada ficha para reconocerlas. Al actualizar el plugin, las tareas ya creadas no cambian solas: edita la tarea y pega el prompt nuevo de su ficha. Ojo: una tarea creada dentro de un proyecto no puede acceder a los ficheros del proyecto (limitación documentada por OpenAI), así que crea las tareas fuera de proyectos. Si tu plan o tu espacio no ofrecen tareas programadas, lanza los mismos prompts a mano.

## Actualizar a una versión nueva

Descarga el zip nuevo y vuelve a pegar el prompt de arranque (`BOOTSTRAP_PROMPT.md`) en tu chat. El prompt primero mira si ya tienes el plugin con tus datos y te pregunta qué quieres: actualizar sin tocar nada tuyo (lo recomendado: sube las skills nuevas a tu plugin con `@plugin-creator`, no duplica las tareas programadas y regenera tu sitio) o reinstalar desde cero (con doble confirmación y aviso claro, porque borra tu configuración, tu voz y lo demás sin vuelta atrás; guarda antes una copia con «Descargar mi configuración»). Tus datos están solo en tu ordenador o en tu espacio de ChatGPT: no se suben a ningún sitio.

## Dónde vive el estado (importante)

- Lo que ChatGPT escribe en su sandbox puede perderse al terminar la sesión. **Tu carpeta local es la versión buena.** Si el asistente no puede guardar un fichero, te lo entrega completo en el chat o como archivo: colócalo en `datos/`.
- El chat estándar de ChatGPT (Instant) no ejecuta los scripts incluidos en los plugins instalados (limitación documentada por OpenAI en la FAQ de migración de GPT): los scripts de `pipeline/scripts/` se ejecutan en tu ordenador, o en Codex/Work si tu espacio lo permite.
- Los `references/` de cada skill son copias de `datos/`. Cuando un fichero de `datos/` cambia, se copia encima y se resube al plugin (edítalo con @plugin-creator).
- Los paneles trabajan sobre tu carpeta: ábrelos en Chrome o Edge, pulsa "Abrir carpeta del plugin" una vez y concede el permiso del navegador. Escriben los ficheros solo tras pedirte confirmación. En otros navegadores se descarga el fichero para colocarlo a mano.

## Flujo diario

1. 07:08, batch: `datos/06-linkedin/news/` con 5 noticias por sector, cada una con su resumen amplio en español y las referencias de las personas y empresas citadas (quiénes son, qué hacen y dónde están). En la página Noticias se leen en el desplegable «Resumen y referencias» de cada tarjeta.
2. Eliges: en el chat con `radar-linkedin-curador` ("3, 11, 21") o en el Pool del panel (casillas «Elegir» y «Copiar selección», que copia el prompt completo para pegar en el chat).
3. El redactor te hace las cuatro preguntas y deja los borradores en `datos/06-linkedin/drafts/` con `approved: false`.
4. Abres `panel-linkedin.html` (regenerado con `python3 pipeline/scripts/build_panel_linkedin.py`), ajustas fecha y hora, retocas y pulsas Aprobar.
5. 08:00, publicador: con Metricool, programa solo lo aprobado y vencido. Sin Metricool, prepara el paquete (carrusel en PDF + texto) y, si tu ChatGPT tiene navegador con tu sesión de LinkedIn, lo **programa en LinkedIn** con su fecha y hora (la tuya, la del borrador, tu cadencia o, sin ninguna, tres semanas después a las 08:30); nunca pulsa «Publicar ahora». Si no hay navegador, te entrega el PDF y el texto con los pasos para programarlo tú.

Tu aprobación es siempre explícita: ni el asistente ni las tareas ponen `approved: true`.

## Carruseles

`python3 pipeline/scripts/render_carousel.py datos/06-linkedin/drafts/<id>.json <carpeta-salida> [--pdf salida.pdf]` genera 9 PNG de 1080x1350 con el diseño de la carpeta `diseno/` (por defecto, Innero). Necesita Pillow (`pip install pillow`). Hay 6 formatos visuales predefinidos (oscuro, claro, cinta, contraste, acento y minimal): se eligen en Configuración > Diseño > «Formato del carrusel», con muestra dibujada con tus colores, y `--formato` lo cambia para una sola ejecución.

## Marca y diseño del carrusel

En Configuración > Diseño, la tarjeta «Marca del carrusel» te deja poner el nombre de tu marca y subir tu logotipo; los colores y las tipografías salen del diseño que elijas. Sin logotipo propio, el carrusel usa el de Innero. Dos casillas deciden si los carruseles llevan logotipo y si llevan nombre: quitándolas esos espacios quedan vacíos en los 6 formatos.

## Publicar sin Metricool (vía navegador)

No hace falta Metricool: `python3 pipeline/scripts/preparar_publicacion.py` deja en `datos/06-linkedin/publicados/<id>/` el carrusel en PDF (LinkedIn lo admite como documento), el texto del post y los pasos. Con un ChatGPT con navegador (agente), la tarea 02 **programa** el post en LinkedIn con tu sesión, supervisando que el carrusel cargue y se vea bien; nunca pulsa «Publicar ahora»: sale solo el día y la hora programados. Sin navegador, lo programas tú pegando el texto, subiendo el PDF y eligiendo fecha y hora con el reloj «Programar».

## Metricool (opcional)

- Requiere un plan de Metricool con acceso a la API.
- Copia `pipeline/config/.env.example` a `pipeline/config/.env` y rellénalo en tu ordenador. **Nunca pegues el token ni los identificadores en el chat.**
- Comprueba: `python3 pipeline/scripts/publish_to_metricool.py --test-credentials`. Simula: `python3 pipeline/scripts/publish_due_drafts.py --dry-run`.
- El sandbox de ChatGPT puede no tener internet saliente ni tu `.env`; si es así, ejecuta el publicador en tu ordenador o publica a mano. No se garantiza la publicación desde el propio ChatGPT.

## Qué cambia respecto al original (Cowork)

| Original | Esta versión |
|---|---|
| Claude en Cowork, artifacts, montajes `/sessions/*/mnt` | ChatGPT o Claude con skills; carpeta del plugin en cualquier ruta (`RADAR_FOLDER` opcional) |
| AskUserQuestion con botones | Se mantiene AskUserQuestion en ChatGPT y en Claude. Siempre se pregunta al menos cada 10 minutos |
| Aviso por mensaje directo de Slack | Notificación de la tarea programada de ChatGPT (o de Cowork) |
| Carrusel con Playwright y Chromium | Pillow, sin navegador |
| Marca del autor, clientes y sectores fijos | Tu RADAR, tu voz y tus sectores, desde tus ficheros |
| Nombre fijo | "Radar <nombre de pila>", obtenido en la instalación y editable |

Se conservan: la clasificación en 7 tipos, el resumen del artículo con su enlace, la investigación de posiciones y el hueco, las cuatro preguntas (provocación, evidencia, lo que nadie dice, audiencia y cierre), la estructura del post y del carrusel, `[verifica cifra]`, las reglas anti escritura de IA y las dos paradas de aprobación.

## Si algo no funciona

- El asistente no encuentra ficheros: confirma que `datos/` y `pipeline/` están en el espacio de trabajo y, si hace falta, indícale la ruta.
- Los scripts no encuentran la carpeta: define `RADAR_FOLDER` con la ruta del plugin.
- El sitio muestra una versión antigua: la versión aparece arriba en cada página («radar-Innero · versión X.Y.Z») y debe coincidir con la primera entrada del CHANGELOG. Si no coincide, regenera el sitio con `python3 pipeline/scripts/construir_sitio.py` y vuelve a abrirlo.
- El sitio de configuración no está en marcha: ChatGPT no tiene hooks al instalar. Con Codex, el asistente lo crea y lo arranca al empezar (`python3 pipeline/scripts/arrancar_sitio.py --abrir`), solo mientras trabajas y sin servicios del sistema ni arranque con el equipo. Si no puede ejecutar nada, lo abre como artifact o sitio (`sitio/configuracion.html`).

Fuentes oficiales consultadas (1 dic 2026): help.openai.com (Plugins en ChatGPT, FAQ de retirada de GPT personalizados, Tareas programadas, Memoria), learn.chatgpt.com (Plugins, Build plugins, Skills & Plugins), developers.openai.com/plugins (empaquetado).
