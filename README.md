# radar-Innero · Tu identidad profesional y tu pipeline de LinkedIn

[English](README_EN.md) | **Español**

Un plugin para **ChatGPT** y **Claude** que convierte tu **informe de Innero Impacto** (método RADAR de Arancha Ruiz Bachs) en un asistente que escribe como tú, te aconseja con honestidad, mantiene tus ficheros al día y mueve tu LinkedIn de la noticia al post, siempre con tu aprobación.

Todo vive en ficheros de texto en tu ordenador: son la única fuente de verdad, y nada se inventa.

## Instalación

Hay dos plataformas y, en cada una, varias formas de instalar. Todas acaban igual: un arranque guiado en el que el asistente te pregunta tu nombre, tu informe y tus sectores, paso a paso y con palabras sencillas.

### En ChatGPT

1. **La más sencilla: el zip y el prompt de arranque (un solo paso).** En la página del repo en GitHub, botón **Code > Download ZIP**. Abre un chat nuevo de ChatGPT, adjunta el zip y pega el contenido de `BOOTSTRAP_PROMPT.md`. El asistente ejecuta un instalador que lo deja todo montado y comprobado en unos segundos, y solo te pregunta tu nombre. Si ChatGPT no puede ejecutar programas en ese chat (pasa en la versión web), te lo dice en una frase y te da cuatro pasos manuales.
2. **Como plugin con @plugin-creator.** En un chat, menciona a `@plugin-creator` y súbele las seis skills de `skills/`, cada una con su `SKILL.md` y su `references/`, para que las incluya en un plugin llamado radar-Innero. Los detalles, en `docs/guia-chatgpt.md`.
3. **En Codex (marketplace).** El repo es un marketplace: `codex plugin marketplace add varuvi/radar-Innero`.

Los GPT personalizados se retiran el 11 de diciembre de 2026 (FAQ oficial de OpenAI): el camino de ChatGPT son los plugins con skills, y las skills de este repo siguen el formato abierto SKILL.md, el mismo que usa Claude.

### En Claude

Necesitas un plan de pago (Pro, Max, Team o Enterprise: las skills no están en el plan gratuito) y, en claude.ai, activar «Ejecución de código y creación de ficheros» (Settings > Capabilities).

1. **En claude.ai y Cowork.** En Customize > Plugins: Add > **Upload plugin** con el zip del repo, o Add > **Add marketplace** con la dirección del repo en GitHub (el repo ya es un marketplace). El plugin queda guardado en tu cuenta y sus skills sirven en el chat, en Cowork y en Claude Code.
2. **En Claude Code.** Para probar: `claude --plugin-dir ./radar-Innero`. Para siempre: copia la carpeta a `~/.claude/skills/` o añade el marketplace con `/plugin marketplace add varuvi/radar-Innero`. Al abrir sesión, el propio plugin deja en marcha tu sitio de configuración en tu ordenador.
3. **Después, el instalador.** Pega el contenido de `BOOTSTRAP_PROMPT.md` en un chat nuevo: instala o actualiza en un solo paso y sin tocar tus datos.

Las guías completas de cada plataforma están en `docs/guia-chatgpt.md` y `docs/guia-claude.md`.

### Cómo saber que estás en la versión buena

Arriba de cada página de tu sitio aparece «radar-Innero · versión …». Ese número tiene que coincidir con la última versión del repositorio (la primera entrada de `CHANGELOG.md`). Al arrancar o reiniciar el sitio, el asistente también te dice qué versión está en marcha. Si no coincide, estás viendo una copia vieja: sigue los pasos de abajo.

### Actualizar a una versión nueva

1. **Descarga el zip nuevo.** En la página del repo en GitHub: botón **Code > Download ZIP** (rama `main`).
2. **Vuelve a usar el prompt de arranque** (`BOOTSTRAP_PROMPT.md`) con ese zip. Detecta solo que ya tienes datos y actualiza sin preguntarte nada y sin tocarlos (tu configuración, tu voz, tus logros y tus sectores se conservan). Reinstalar desde cero solo ocurre si lo pides tú con esas palabras y lo confirmas dos veces; guarda antes una copia con «Descargar mi configuración».
3. **Cierra la copia vieja y reinicia el sitio.** Cierra la pestaña del sitio antiguo. La copia vieja se apaga sola tras 12 horas sin uso; para cerrarla ya, reinicia la aplicación (Codex, Claude) o el ordenador. Después reinicia el sitio.
4. **Lee el resumen final.** Al terminar, el asistente ejecuta una comprobación automática y te da un resumen con la versión instalada, la versión del sitio en marcha (reiniciado para que cargue lo último), si tus datos siguen ahí y si el texto de tus dos tareas programadas está al día; si no lo está, te da el texto nuevo listo para pegar. Termina con «todo correcto» o con lo que falta, nunca con un «hecho» sin comprobar.
5. **Comprueba la etiqueta de versión.** Arriba debe poner la versión nueva. Si pone una antigua, dile al asistente que sigue saliendo esa versión: el arranque de la versión nueva no reutiliza un sitio viejo y te avisa de cuál es cuál; si aun así sale la antigua, hay que corregir la carpeta que arranca (el prompt de arranque lo hace).

Tus datos están solo en tu ordenador.

## Qué hace

| Pieza | Para qué |
|---|---|
| `skills/radar-espejo` | Escribe como tú: posts, bios, pitches, mensajes |
| `skills/radar-consejero` | Habla contigo desde tu RADAR y te reta |
| `skills/radar-actualizar` | Propone cambios cuando hay material nuevo |
| `skills/radar-linkedin` | Coordina el pipeline de LinkedIn de la noticia al post y al aprendizaje |
| `skills/radar-linkedin-curador` | Lista las noticias del día (de todos tus sectores) y te deja elegir por número |
| `skills/radar-linkedin-redactor` | Post y carrusel de 9 slides con tu voz, tras cuatro preguntas por noticia |
| `sitio/` | Tu sitio de configuración: inicio, configuración (nombre, informe, voz, sectores, diseño), noticias y pipeline |
| `datos/` | Tus ficheros, la única fuente de verdad |
| `diseno/` | El sistema de diseño, cambiable con la dirección de un sitio que te guste |
| `pipeline/` | Los scripts (carruseles, panel, Metricool), las tareas programadas y los ejemplos |

El asistente se llama **Radar** seguido de tu nombre de pila (por ejemplo, Radar Valen). Lo obtiene al instalar el plugin (o te lo pregunta en el primer arranque) y lo puedes cambiar cuando quieras en tu sitio de configuración.

## El pipeline de LinkedIn

```
batch diario         tú eliges            redactor: artículo,      tú revisas       publicación        aprendizaje
tus sectores     →    por número      →    posiciones, 4 preguntas  y apruebas   →   Metricool o    →   registro y mejora
(los que añadas)      (1 a 3, máx. 5)      post + carrusel de 9                      manual             de criterios
```

- Dos paradas obligatorias: **eliges las noticias** y **apruebas el borrador**. Nada se publica ni se programa sin tu OK explícito.
- La voz sale de tus ficheros: tus rechazos con su fuerza, tu mecánica, tus prioridades. Las cifras que no salgan de tus ficheros llevan `[verifica cifra]`.
- Metricool es opcional y sus credenciales van solo en tu ordenador, nunca en el chat ni en el repo.
- El batch y el publicador son tareas programadas (`pipeline/scheduled-tasks/`), en ChatGPT (Scheduled) o en Claude (tareas de Cowork / rutinas de Claude Code).

## Seguridad y protección de datos

Lo importante primero: **tus datos no salen de tu ordenador** y **nada se publica sin tu aprobación**.

- **Tus ficheros son tuyos y locales.** Voz, identidad, logros, pendientes, borradores y ajustes viven solo en `datos/` y `sitio-local/`, carpetas excluidas de GitHub por diseño. El repositorio público solo lleva contenido genérico, y un comprobador automático avisa si un dato personal, un teléfono, un correo o un token fuera a subirse por error.
- **El sitio de configuración solo existe en tu ordenador.** Escucha únicamente en 127.0.0.1, no envía nada a ningún servidor, no carga nada externo (tipografías e imágenes van incrustadas) y se cierra solo tras 12 horas sin uso. Guardar cambios exige una clave de sesión generada al arrancar y peticiones del propio sitio, y las peticiones están limitadas en tamaño. Todo esto está cubierto por pruebas automáticas.
- **Tu aprobación es siempre explícita.** Ni el asistente ni las tareas programadas pueden marcar un borrador como aprobado: eliges las noticias y apruebas el texto tú.
- **Las credenciales no se cuentan en el chat.** Las de Metricool (opcional) van en un fichero de tu ordenador.
- **El diseño desde una dirección web es solo estético.** Lee colores, tipografías, tamaño y color del texto de ese sitio; nunca copia logotipos ni imágenes. La descarga está limitada en tamaño y tiempo, no ejecuta nada y rechaza direcciones internas o trucadas (hay pruebas automáticas de esto).
- **Copias de seguridad discretas.** Al guardar ajustes se conservan las 8 últimas versiones de cada fichero, solo para tu usuario; en Claude Code, cada sesión copia tus datos para recuperarlos si una actualización deja la carpeta vacía. «Recordar en este navegador» está apagado por defecto.
- **Cada versión pasa cuatro revisiones automáticas antes de publicarse:** coherencia de versiones, privacidad, seguridad y experiencia de uso. Las pruebas están en `pipeline/scripts/` y puedes repetirlas.

Alcance, con honestidad: lo anterior está probado en local (el sitio y los scripts). Las rutas de instalación siguen la documentación oficial de OpenAI y Anthropic; no es posible probar cada plataforma en cada plan.

## Estructura de carpetas

```
radar-Innero/
├── .claude-plugin/             ← manifiesto y marketplace para Claude (claude.ai, Cowork, Claude Code)
├── .codex-plugin/              ← manifiesto para ChatGPT/Codex
├── .agents/plugins/            ← marketplace para ChatGPT/Codex
├── README.md · LICENSE · NOTICE.md · CHANGELOG.md · BOOTSTRAP_PROMPT.md
├── sitio/                      ← el sitio del plugin (genérico) · sitio-local/ = el tuyo (no se publica)
├── panel-linkedin.html         ← panel del pipeline con tus datos (no se publica)
├── diseno/                     ← sistema de diseño (colores, tipografías, imágenes), editable a mano
├── defecto/                    ← informe por defecto y copia del diseño de Innero
├── datos/                      ← tus md (personales, no se publican)
│   ├── 00-ajustes/             ← nombre de pila y título del sitio
│   ├── 01-identidad/ · 02-voz/ · 03-logros/ · 04-pendientes/
│   ├── 05-fuentes/             ← tu informe de Innero Impacto (no se edita)
│   └── 06-linkedin/            ← sectores.json, criterios, calendario, news/, drafts/, registro
├── hooks/                      ← Claude Code: arranca tu sitio y recuerda preguntar cada 10 minutos
├── pipeline/                   ← scripts/ · scheduled-tasks/ · config/ · sample-data/
├── docs/                       ← guías de ChatGPT y de Claude, documentación técnica, diseño Innero
├── plantilla/                  ← estructura vacía de datos/, para empezar de cero
└── skills/                     ← seis skills, cada una con sus references/
```

## Tu informe de Innero Impacto

El plugin trabaja con tu informe. Lo cargas desde tu sitio de configuración (pestaña Tú) o durante el arranque guiado; si no tienes uno, usa el informe de ejemplo de `defecto/` y las skills te avisan de que no es el tuyo.

## El diseño

El diseño vive en `diseno/`, fuera del núcleo, y por defecto es el de Innero. Para cambiarlo, pega en la sección Diseño de tu sitio la dirección de un sitio público que te guste: toma sus colores, tipografías y tamaño del texto (nunca logotipos ni imágenes), y la copia anterior queda guardada por si quieres volver. Más detalle en `diseno/LEEME.md`.

## Créditos

- **Metodología RADAR e Innero Impacto:** Arancha Ruiz Bachs (Innero, innero.pro). Este plugin no distribuye la metodología: se apoya en el informe que cada persona ya tiene.
- **Pipeline de LinkedIn:** adaptado de linkedin-pipeline, de Alfonso Sainz de Baranda (Growth4U, licencia MIT). Créditos completos en `NOTICE.md`.
- **Autor del plugin:** Valentin Ruiz, con licencia MIT (`LICENSE`).
- Los iconos e imágenes de Innero son de Innero y no hay constancia de permiso de redistribución: confírmalo con Innero antes de republicar.
- Todo texto que genera el plugin es un borrador para revisión de su autor.

## Documentación técnica

Lo detallado (regenerar el sitio, los scripts, las variables, las pruebas y cómo publicar tu copia en GitHub) está en `docs/tecnico.md`. Las guías de instalación completas, en `docs/guia-chatgpt.md` y `docs/guia-claude.md`.

## Soporte y privacidad

¿Dudas, fallos o sugerencias? Escríbelo en el tablón de soporte del repositorio: [issues de GitHub](https://github.com/varuvi/radar-Innero/issues). Para avisos de seguridad, sigue el canal privado de [SECURITY.md](SECURITY.md).

La política de privacidad está en [PRIVACIDAD.md](PRIVACIDAD.md) ([English version](PRIVACY.md)): tus datos viven en tu ordenador, nada llega a servidores del autor, y solo sale lo que tú decides (por ejemplo, el post que apruebas para programar con Metricool).
