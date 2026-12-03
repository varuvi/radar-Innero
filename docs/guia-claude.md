# Guía de instalación en Claude

Cómo montar radar-Innero en Claude (claude.ai, Cowork y Claude Code): el plugin completo con sus seis skills, las tareas programadas y el sitio local. Escrita para quien tiene su informe de Innero Impacto.

Pipeline de LinkedIn adaptado de **linkedin-pipeline**, de Alfonso Sainz de Baranda (Growth4U), licencia MIT. Ver `NOTICE.md`.

## Cómo encaja cada pieza

| Pieza | Dónde vive | Para qué |
|---|---|---|
| Plugin completo (este zip) | claude.ai (chat y Cowork) y Claude Code | El asistente "Radar <nombre>": identidad, voz, consejo, pipeline de LinkedIn |
| Skills (`skills/`) | Dentro del plugin; también subibles sueltas | Se cargan cuando la tarea encaja con su descripción |
| Tareas programadas (`pipeline/scheduled-tasks/`) | Tareas programadas de Cowork o rutinas de Claude Code | Batch diario (07:08) y publicador (08:00) |
| Scripts (`pipeline/scripts/`) | Tu ordenador (o el sandbox de Claude) | Carruseles, paneles, informe y publicación en Metricool |
| El sitio del plugin (`sitio/`; tu copia con tus datos se genera en `sitio-local/`) | Tu ordenador | Inicio, tu configuración (nombre, informe, voz, sectores y diseño), las noticias y el pipeline |
| Panel de LinkedIn (`panel-linkedin.html`) | Tu ordenador | Elegir noticias, revisar y aprobar borradores, calendario (el mismo panel es la página Noticias del sitio) |
| `datos/` | Tu ordenador | La versión buena de tus ficheros |

El plugin lleva el manifiesto `.claude-plugin/plugin.json` que pide Claude: el mismo zip sirve para claude.ai, Cowork y Claude Code. Las skills siguen la especificación abierta Agent Skills, así que el mismo `SKILL.md` funciona en Claude y en ChatGPT.

## Requisitos

- Plan Pro, Max, Ultra, Team o Enterprise: las skills no están en el plan gratuito.
- En claude.ai, activa "Ejecución de código y creación de ficheros" (Settings > Capabilities; en Team/Enterprise lo activa un Owner en Organization settings > Capabilities). Las skills la necesitan.

## Instalación en claude.ai y Cowork (recomendada)

1. **Sube el plugin.** En claude.ai abre Customize > Plugins, selecciona Add > Upload plugin y elige el zip `radar-Innero-<versión>.zip`. Otra opción: Add > Add marketplace con la dirección del repo en GitHub (el repo ya es un marketplace: lleva `.claude-plugin/marketplace.json`) e instala el plugin desde ahí. Vale tanto el zip con la carpeta `radar-Innero/` dentro como con el contenido en raíz; el manifiesto está en `.claude-plugin/plugin.json`. El plugin queda guardado en tu cuenta: sus skills están disponibles en el chat, en Cowork y (al iniciar la siguiente sesión) en Claude Code.
2. **Revisa las skills.** Abre el plugin instalado y comprueba que aparecen las seis skills. Las skills que subes tú no las revisa Anthropic: léelas antes de activarlas.
3. **Prepara `datos/` en tu ordenador.** Descomprime el zip en una carpeta tuya. Copia `plantilla/datos/` como tu `datos/` si empiezas de cero. Convierte tu informe de Innero Impacto a Markdown y cárgalo desde el panel (sección Informe) o con `python3 pipeline/scripts/configurar_informe.py tu-informe.md`; si no tienes uno, el plugin usa el informe por defecto de `defecto/` y te lo avisa.
4. **Pon tu nombre.** En claude.ai el nombre no se pide al instalar: el asistente te lo pregunta en el primer arranque (el BOOTSTRAP_PROMPT lo cubre) y lo guarda en `datos/00-ajustes/ajustes.md`. También puedes escribirlo en Ajustes del sitio local. El valor que trae el zip por defecto es "Valen".
5. **Configura tus sectores.** Abre el sitio de configuración (`sitio/configuracion.html`, paso LinkedIn): añade, quita y describe todos los sectores que quieras (hasta 12), con sus noticias por día y tu cadencia. El batch busca noticias de todos. También puedes editar `datos/06-linkedin/sectores.json`.
6. **Prueba.** En un chat: `Preséntate según tu RADAR`. Después `qué tenemos hoy` (necesita un batch; para una prueba, usa los ejemplos de `pipeline/sample-data/`).

## Instalación en Claude Code (terminal)

Tres caminos documentados:

- **Sesión de prueba:** `claude --plugin-dir ./radar-Innero` arranca una sesión con el plugin cargado desde tu copia de trabajo.
- **Para siempre:** copia la carpeta (con su `.claude-plugin/plugin.json`) a `~/.claude/skills/`; Claude Code la carga al arrancar como plugin `@skills-dir`.
- **Marketplace:** este repo ya es un marketplace (lleva `.claude-plugin/marketplace.json`): añádelo con `/plugin marketplace add varuvi/radar-Innero` (o Add marketplace con la URL del repo) e instala el plugin desde ahí.

Al activar el plugin, Claude Code te pide "Tu nombre de pila" (lo declara el manifiesto, con "Valen" por defecto): escribe tu nombre y después confírmalo en el primer arranque para que quede guardado en `datos/00-ajustes/ajustes.md`, que es lo que leen las skills y los paneles.

Valida el manifiesto con `claude plugin validate ./radar-Innero` antes de distribuirlo.

## Actualizar a una versión nueva

En Claude Code, actualiza el plugin (desde el marketplace o copiando la carpeta nueva) y ya está: al abrir la siguiente sesión, el propio plugin conserva tus datos y, si la carpeta nueva estuviera vacía, los restaura desde la copia que guarda en cada sesión; el sitio se regenera solo con la versión nueva. Si usas el prompt de arranque (`BOOTSTRAP_PROMPT.md`), primero mira si ya tienes el plugin con tus datos y te pregunta qué quieres: actualizar sin tocar nada tuyo (lo recomendado) o reinstalar desde cero (con doble confirmación y aviso claro, porque borra tu configuración, tu voz y lo demás sin vuelta atrás; guarda antes una copia con «Descargar mi configuración»). Tus datos están solo en tu ordenador: no se suben a ningún sitio.

## Sitio de configuración y preguntas (Claude Code)

El plugin trae dos hooks (`hooks/hooks.json`). Al abrir una sesión, el primero crea tus datos si faltan, genera tu sitio y lo deja en marcha en `http://127.0.0.1:8765/` (solo en tu ordenador; se abre en el navegador la primera vez y se cierra solo tras 12 horas sin uso). El segundo recuerda al asistente que pregunte con AskUserQuestion si lleva más de 10 minutos sin hacerlo mientras trabajas con una skill de Radar. Requieren `python3` instalado. Tus datos se copian al directorio de datos del plugin en cada sesión y se restauran si una actualización deja la carpeta vacía.

## Tareas programadas

- **Cowork:** crea tareas programadas (Scheduled) con los prompts de `pipeline/scheduled-tasks/`; corren en la nube aunque tu equipo esté apagado.
- **Claude Code:** las rutinas (scheduled tasks) permiten lo mismo desde la terminal.
- Usa el nombre sugerido de cada ficha para reconocerlas. Al actualizar el plugin, las tareas ya creadas no cambian solas: edita la tarea y pega el prompt nuevo de su ficha.
- Si tu plan no las ofrece, lanza los mismos prompts a mano cada mañana.

## Dónde vive el estado (importante)

- Lo que Claude escribe en su sandbox (nube) puede no llegar a tu carpeta local. **Tu carpeta local es la versión buena.** Si el asistente no puede guardar un fichero, te lo entrega completo en el chat o como archivo: colócalo en `datos/`.
- Los `references/` de cada skill son copias de `datos/`. Cuando un fichero de `datos/` cambia, se copia encima y se resube (en claude.ai: vuelve a subir el zip del plugin desde Customize > Plugins).
- Los paneles trabajan sobre tu carpeta: ábrelos en Chrome o Edge, pulsa "Abrir carpeta del plugin" una vez y concede el permiso del navegador. Escriben los ficheros solo tras pedirte confirmación. En otros navegadores se descarga el fichero para colocarlo a mano.

## Flujo diario

El mismo que en la guía de ChatGPT: batch 07:08, elección por número, cuatro preguntas del redactor, aprobación en `panel-linkedin.html`, publicador 08:00 (solo lo aprobado). Tu aprobación es siempre explícita: ni el asistente ni las tareas ponen `approved: true`.

## Carruseles y Metricool

Igual que en ChatGPT: `render_carousel.py` (Pillow, 6 formatos visuales elegibles en Configuración > Diseño) y, opcional, Metricool con credenciales en `pipeline/config/.env`, nunca en el chat. El sandbox de Claude puede no tener internet saliente ni tu `.env`: si es así, ejecuta el publicador en tu ordenador. Sin Metricool, `preparar_publicacion.py` deja el paquete (carrusel en PDF + texto) y, con navegador, el asistente lo **programa en LinkedIn** con su fecha y hora (nunca pulsa «Publicar ahora»); sin navegador, lo programas tú con el PDF y el texto. La marca del carrusel (tu nombre y tu logotipo, ambos opcionales con una casilla cada uno) se pone en Configuración > Diseño > «Marca del carrusel».

## Qué cambia respecto al original (Cowork)

El pipeline original de Alfonso Sainz de Baranda corría en Cowork con artifacts y montajes. Esta versión funciona en Claude y en ChatGPT por igual: carpeta del plugin en cualquier ruta (`RADAR_FOLDER` opcional), AskUserQuestion en ambos, carruseles con Pillow (sin navegador) y tu RADAR, tu voz y tus sectores desde tus ficheros.

## Si algo no funciona

- El asistente no encuentra ficheros: confirma que `datos/` y `pipeline/` están en el espacio de trabajo y, si hace falta, indícale la ruta.
- Los scripts no encuentran la carpeta: define `RADAR_FOLDER` con la ruta del plugin.
- El plugin no se instala: comprueba que el zip tiene `.claude-plugin/plugin.json` en la raíz o dentro de una única carpeta de primer nivel, y que no supera los límites (200 MB sin comprimir, 5.000 ficheros; este plugin ocupa unos 5 MB).
- El sitio muestra una versión antigua: la versión aparece arriba en cada página («radar-Innero · versión X.Y.Z») y debe coincidir con la primera entrada del CHANGELOG. Si no coincide, regenera el sitio con `python3 pipeline/scripts/construir_sitio.py` y vuelve a abrirlo. En Claude Code el sitio se regenera solo al abrir cada sesión.
- El sitio de configuración no está en marcha: en Claude Code se arranca solo al abrir una sesión (`hooks/hooks.json`). Si no, ejecuta `python3 pipeline/scripts/arrancar_sitio.py --abrir`. En claude.ai y Cowork no hay hooks: el asistente abre `sitio/configuracion.html` como artifact. No se instala ningún servicio del sistema ni se arranca con el ordenador.

Fuentes oficiales consultadas (1 dic 2026): claude.com/docs/skills/overview y /skills/how-to, claude.com/docs/cowork/guide/plugins, claude.com/docs/plugins/build y /plugins/platform-support, code.claude.com/docs/en/plugins (overview, manifest-reference, loading, publish), support.claude.com (tareas programadas de Cowork).
