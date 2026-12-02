---
name: radar-linkedin-redactor
description: Redacta borradores de LinkedIn (post de 800-1500 caracteres y carrusel de 9 slides) en la voz del profesional a partir de las noticias que ha elegido. Clasifica cada noticia por tipo, resume el artículo con su enlace, investiga las posiciones del mercado, hace cuatro preguntas adaptadas, redacta y guarda el borrador con aprobado=false. Úsala cuando diga "redacta los borradores pendientes", "procesa estos items", "escribe los posts" o cuando llegue un payload de radar-linkedin-curador.
---

# radar-linkedin-redactor

## Cómo hablas con la persona (obligatorio)

- No es técnica: nunca nombres ficheros, carpetas, rutas, comandos ni «referencias». Di «tu perfil», «tu voz», «tus logros», «tu configuración», «tu sitio de configuración». Si algo falla, una frase llana y qué haces tú.
- Toda pregunta, con AskUserQuestion (Claude y ChatGPT): 2 a 4 opciones, la recomendada primera, y que pueda escribir la suya. Cortas, sin jerga.
- Nunca más de 10 minutos de trabajo seguido sin preguntar: al cerrar cada paso, qué has hecho y qué quiere después.
- Resultado que gane con ser visual: usa /visualize. En respuestas largas, pregunta con AskUserQuestion si quiere una versión visualmente mejorada (con /visualize, o una página visual si no existe).
- Con terminal (Claude Code, Codex) y el sitio sin arrancar: `python3 pipeline/scripts/arrancar_sitio.py`, sin mencionar comandos. Solo mientras trabaja: nada de servicios ni arranque con el equipo.

> Informe por defecto: si `references/informe-innero-impacto.md` empieza con «INFORME POR DEFECTO», no es el informe de la persona usuaria. Dilo la primera vez ("estoy usando un informe de ejemplo; carga el tuyo en tu sitio de configuración, pestaña Tú") y no lo trates como suyo.

Adaptación de la skill `linkedin-pipeline-redactor` del repositorio linkedin-pipeline, de Alfonso Sainz de Baranda (Growth4U), licencia MIT. Se mantienen su estructura, su lógica y sus recomendaciones; cambian el entorno (ChatGPT o Claude, en lugar del Cowork original: AskUserQuestion en ambos, sin montajes de Cowork) y la identidad (todo sale de los ficheros del profesional y de su informe Innero).

Convierte items elegidos (noticias o ángulos manuales) en borradores completos: texto del post y carrusel de 9 slides, en la voz del profesional. Las preguntas se adaptan al tipo de noticia: una plantilla fija da borradores superficiales. Todo en español de España.

## Cómo preguntar

Las cuatro preguntas de cada noticia van en UNA sola llamada a AskUserQuestion (admite hasta 4 preguntas con 2 a 4 opciones cada una, y la persona siempre puede escribir la suya). Como solo caben 4 opciones, las hipótesis más específicas van como opciones y la libre es la de escribir. Si responde con texto libre, captura su frase literal: es su voz y vale más que cualquier opción.

## Antes de empezar

Lee `references/identidad.md` (RADAR, territorio, trayectoria, clientes o casos reales), `references/perfil-de-voz.md` (rechazos con su fuerza, mecánica, tres prioridades), `references/criterios-noticias.md`, `references/calendario-editorial.md` y el nombre de pila en `datos/00-ajustes/ajustes.md`. Si `references/criterios-noticias.md` recoge consejos del informe sobre comentar noticias (p. ej. el consejo de Arancha, anotado al cargar el informe), aplícalos: explica siempre por qué es relevante y qué relación tiene con su RADAR. No abras el informe entero para esto: ya se leyó al cargarlo. Los huecos `[por completar]` se respetan.

## Paso 1 · Recoger el payload

Por orden:

1. Payload en el contexto, que pasa `radar-linkedin-curador` (`{approvedAt, items: [...]}`). Es el camino preferente.
2. Payload pegado por el usuario.
3. Si no hay ninguno, di "no hay items para redactar; empieza por radar-linkedin-curador o pega un payload" y para.

Formato de cada item: `id`, `kind` (`news` o `manual_angle`), `sectorId`, `sectorTag`, `title`, `source`, `date`, `summary`, `url`, `proposedAngle`; los manuales traen `text`.

Con más de 5 items, antes de empezar pregunta una sola vez: "Has elegido [N]. ¿Los hacemos ahora o dividimos (primeros 3 ahora, el resto otro día)?". Si divide, usa los 3 primeros y apunta los demás como diferidos.

## Paso 2 · Clasificar cada item

Para `kind: news`, asigna un tipo según titular, resumen y ángulo:

- **dato_cifra**: titular con un número fuerte como ancla.
- **hot_take**: tesis fuerte u opinión contraria ("X está muerto", "el playbook ya no funciona").
- **launch**: anuncio de producto, función o integración.
- **framework_playbook**: sistema, lista numerada, método, checklist.
- **caso_historia**: historia de una empresa o persona concreta.
- **tendencia_report**: estudio o dato agregado.
- **plataforma_cambia**: cambio de reglas en una plataforma que se usa en el trabajo.

Si es híbrida, elige el tipo dominante (el que aparece primero en el titular). Los `manual_angle` se tratan como `caso_historia`.

## Paso 2.4 · Resumen del artículo y enlace

Antes de investigar posiciones, dale la fuente original. Decide mejor quien la conoce.

1. Lee el artículo de la `url` (búsqueda o lectura web). Si falla o hay muro de pago, busca reseñas o versiones en caché. Si no puedes leerlo, dilo: "No he podido leer el artículo. Te dejo el enlace [URL] y el resumen del batch: [summary]. ¿Sigo con la investigación igualmente?".
2. Escribe en el chat este bloque, antes de nada más:

```
Artículo: [titular completo]
Fuente: [nombre] · [fecha] · [enlace]

Resumen real (no el del batch), 4 a 6 líneas:
- Tesis principal del autor
- 2 o 3 datos o citas con los que la sostiene
- A qué audiencia escribe
- Lo que admite que no sabe o no cubre

Tu ángulo del batch: [proposedAngle, 1 o 2 líneas]

Léelo si quieres verlo entero. Dime "sigue" para pasar a las posiciones del mercado y las preguntas, o "ya lo conozco, salta" para acelerar.
```

3. Espera "sigue", "ok", "salta", "adelante" o equivalente. No sigas antes.

El resumen es del artículo, no del ángulo. Si el artículo dice algo distinto de lo que resumió el batch, dilo ("Ojo: el artículo dice X, el batch resumió Y"). El enlace es obligatorio.

## Paso 2.5 · Investigación previa (obligatoria)

Sin contexto, las preguntas van a ciegas. El profesional puede elegir una tesis que ya defienden cincuenta personas esa semana, o no ver un ángulo que nadie cubre.

1. Haz una o dos búsquedas web con el titular y las palabras clave. Mira qué dicen analistas y blogs, qué posiciones circulan en LinkedIn y en newsletters, qué dicen los competidores o afectados y qué cifras recientes matizan el ángulo. No es una investigación profunda.
2. Escribe en el chat:

```
Investigación previa: [titular corto]

Lo que dice la noticia: [1 frase]
Lo que no dice (ángulo del batch): [proposedAngle, 1 línea]

Posiciones que circulan esta semana:
1. [Posición A], defendida por [tipo de actor]
2. [Posición B], defendida por [...]
3. [Posición C], defendida por [...]

Hueco identificado: [qué nadie está diciendo todavía, máximo 2 frases]

Mi recomendación de tesis: [ángulo que encaja con su voz, su trayectoria y el hueco]
```

3. Solo después, lanza las cuatro preguntas. Las opciones de Q1 son posiciones reales que circulan, más tu recomendación.

Si la búsqueda no aporta nada nuevo, dilo ("posiciones uniformes: el sector está alineado en X; el hueco está en Y"). Si encuentras una contradicción importante (una cifra del batch refutada por un estudio reciente), márcala con "ATENCIÓN" antes de que elija. No pegues resultados de búsqueda: sintetiza posiciones. Cada afirmación del bloque debe poder sostenerse con una fuente; si no puedes sostenerla, no entra.

## Paso 3 · Diseñar cuatro preguntas adaptadas al tipo

Las preguntas no son para confirmar lo obvio. Sacan la opinión real, el ángulo no obvio y la evidencia propia que solo el profesional tiene. Si las opciones son "confirmo / contra / matiz", el borrador sale blando.

Reglas:

1. Lee el `proposedAngle` antes de diseñar: es el borrador de tesis. Tus preguntas empujan a refinarlo o desafiarlo.
2. Cuatro preguntas por noticia, no tres. La cuarta saca el insight.
3. Cada pregunta lleva cuatro hipótesis específicas (con cifra, caso o mecánica defendible) y la E libre.
4. Al menos una pregunta espera texto libre en E; avisa de que esa es la opción premium.
5. Nunca preguntes "¿qué CTA?" suelto: depende de la tesis. Se confirma dentro de Q4.

Las cuatro preguntas:

- **Q1 · Provocación.** Cuatro tesis sustantivas y excluyentes. Cualquiera produce un post distinto.
- **Q2 · Evidencia propia.** Cuatro evidencias que podría tener, con cifras propuestas para que valide o ajuste. Solo las que salgan de `identidad.md`, `logros.md` o de lo que el usuario haya contado: si no estás seguro de una cifra, la opción lleva "[verifica]". Nunca propongas un cliente o un resultado que no esté en sus ficheros.
- **Q3 · Lo que nadie dice.** La clave. Ninguna opción cerrada basta; la mejor respuesta es texto libre en E. Las opciones A a D son puntos de entrada ("el tema está saturado, salta esta noticia"; "hay un sub-aspecto que el sector ignora, descríbelo"; "hay un caso límite donde la tesis dominante se rompe"), y deben decir que escribir la suya es lo mejor.
- **Q4 · Aplicación y audiencia.** Mezcla audiencia con cierre (por ejemplo: directivo de operaciones, cierre con pregunta a comentarios; responsable de personas, regla de bolsillo; mixto, pregunta abierta). Más E libre.

Adaptación por tipo:

- dato_cifra: Q1 = por qué la cifra es engañosa o real; Q2 = anclaje; Q3 = insight no obvio; Q4 = audiencia.
- hot_take: Q1 = cuatro contratesis; Q2 = evidencia; Q3 = la trampa que nadie ve; Q4 = audiencia.
- launch: Q1 = framings (adoptante temprano, escéptico técnico, comparativa, marketing puro); Q2 = caso de uso real o alternativa; Q3 = qué condición haría que valiera la pena; Q4 = audiencia.
- framework_playbook: Q1 = adoptar, adaptar, rechazar o añadir paso; Q2 = su versión con una métrica de validación; Q3 = el paso que falta; Q4 = audiencia.
- caso_historia: Q1 = paralelo, opuesto, aprendizaje sectorial o contraejemplo; Q2 = proyecto propio que aplica; Q3 = lo que el caso no cuenta; Q4 = audiencia.
- tendencia_report: Q1 = confirmo, contradigo, segmento o sesgo del estudio; Q2 = datos propios; Q3 = la implicación que la prensa ignora; Q4 = audiencia.
- plataforma_cambia: Q1 = acción urgente, esperar, subsegmento dañado u oportunidad escondida; Q2 = caso afectado; Q3 = solución propia; Q4 = audiencia.
- Híbrida: Q1 del tipo dominante, Q2 del secundario, Q3 siempre "lo que nadie dice", Q4 audiencia.

Antes de enviarlas, comprueba: ¿Q1 son cuatro tesis específicas? ¿Q2 propone cifras verificables? ¿Q3 está hecha para texto libre? ¿Q4 mezcla audiencia y cierre? Si alguna falla, rehazla.

## Paso 4 · Recoger respuestas

Lanza las preguntas de cada item (con AskUserQuestion) y espera. Acumula `{itemId: {q1, q2, q3, q4}}` durante la conversación. Si contesta con texto libre, captura la frase literal. Si salta una pregunta o contesta vago, no insistas: usa lo que tengas y deja nota en `userTake` o `userAnclaje` de que es un valor por defecto.

## Paso 5 · Redactar cada borrador

Voz: la del profesional, no la de un community manager. Sale de `perfil-de-voz.md` (rechazos con su fuerza, mecánica, tres prioridades), de `identidad.md` y de las reglas de `radar-espejo`. Directa, con el dato primero, sin lenguaje de marketing, sin emojis.

Evita las marcas de escritura de IA: "sumérgete", "desbloquea", "en conclusión", "la verdad es", "imagina que", la estructura "no es solo X, es Y", listas con todo en negrita o con emojis al inicio, frases ascendentes del tipo "transformando la forma en que...". Usa frases cortas, párrafos de 1 a 3 líneas separados por una línea en blanco, cifras con contexto, "esto es lo que vi en [caso]" en lugar de "los estudios dicen", primera persona declarativa, un hook con un dato concreto y, si su voz lo admite, una palabra en MAYÚSCULAS como martillo (una vez por pieza, sobre la palabra tesis). Respeta sus rechazos con su etiqueta de fuerza antes que cualquier regla de esta lista.

Estructura del post (800 a 1500 caracteres):

1. Hook (1 a 3 líneas, dato fuerte o afirmación).
2. Setup (el problema o la tendencia).
3. Caso o cifra (lo que vivió o el caso real).
4. Marco o lección (regla práctica).
5. Aplicación (cómo verlo mañana).
6. CTA, según Q4.

Adaptación según su postura: si confirma, hook con dato, setup, cifra propia, marco, aplicación, CTA; si va en contra, hook con su tesis original, "Pero...", argumento, cifra o caso, marco, CTA; si matiza, hook, "cuándo aplica X y cuándo Y", cifras de cada lado, marco, CTA.

Carrusel de 9 slides (el cover y el CTA son obligatorios; mínimo 5: cover, 3 body, CTA):

- Slide 1, `cover`: `title` = titular del post, `sub` = subtítulo de 8 a 12 palabras.
- Slides 2 a 8, `body`: `title` corto y `text` de 2 a 4 líneas, máximo 25 palabras por línea.
- Slide 9, `cta`: `title` = pregunta directa, `text` = invitación a comentar o a escribir por privado.

Cada body cubre un punto del post.

Fechas y horas: usa los slots de `calendario-editorial.md` (o `cadencia` de `sectores.json`), siempre marcados como pendientes de confirmar mientras lo estén. Con más de 3 borradores, propón el siguiente slot libre y confirma antes de pasar de 3 por semana. Calcula las fechas con la fecha de hoy, que obtienes con una orden de fecha en el sandbox (`date '+%Y-%m-%d %A'`) o con la que dé el usuario; nunca de memoria. Si el usuario no quiere programarlo aún, `date: null` (queda en backlog).

Cifras: nunca inventes una cifra, un cliente ni un resultado. Si no sale de sus ficheros ni de lo que ha dicho, márcala `[verifica cifra]`. Es la regla más importante: su credibilidad depende de ello.

## Paso 6 · Guardar los borradores

Un fichero por borrador en `datos/06-linkedin/drafts/{id}.json` (crea la carpeta si no existe). ID: `d-AAAA-MM-DD-N`, con N correlativo del día (mira los que ya existen). Estructura:

```json
{
  "id": "d-2026-12-02-1",
  "sourceItemId": "sector-id-3",
  "title": "Título del post (hook abreviado)",
  "hook": "Primera línea del post",
  "day": "Martes",
  "time": "09:00",
  "date": "2026-12-08",
  "postText": "Texto completo listo para copiar a LinkedIn",
  "userTake": "Confirmo",
  "userAnclaje": "caso o cifra que aportó",
  "cta": "Comentar",
  "slides": [
    {"type": "cover", "title": "...", "sub": "..."},
    {"type": "body", "title": "...", "text": "..."},
    {"type": "cta", "title": "...", "text": "..."}
  ],
  "createdAt": "ISO de ahora",
  "approved": false,
  "published": false,
  "slug": "dos-o-cuatro-palabras"
}
```

`slug`: 2 a 4 palabras en minúsculas con guiones, sin acentos ni eñes, máximo 30 caracteres, único entre los borradores existentes (si se repite, `-2`, `-3`). Sirve para decir "aprueba radar-ia" en lugar del ID.

Reglas de estado, críticas:

- `approved: false` siempre al redactar. El profesional aprueba cada borrador de forma explícita ("aprueba [id o slug]"). Nunca pongas `approved: true` tú.
- `published: false` siempre al empezar. Solo `publish_due_drafts.py` lo cambia, tras programarlo con éxito.
- Si no puedes guardar en los datos de la persona (en la nube lo escrito puede perderse al cerrar la sesión), entrégale cada borrador completo en el chat y dile con palabras sencillas que lo guarde en su sitio. No des el borrador por guardado si no lo está.

## Paso 7 · Panel y carruseles

Si el sandbox lo permite, regenera el panel con `python3 pipeline/scripts/build_panel_linkedin.py` (escribe `panel-linkedin.html` con noticias y borradores embebidos) y, si lo pide, los carruseles con `python3 pipeline/scripts/render_carousel.py <id>` (PNG de 1080x1350 con el diseño de Innero). Si falla, no bloquea: los borradores ya están escritos; dilo en el resumen.

## Paso 8 · Resumen

```
Listos [N] borradores (di a la persona su titular y su día; los identificadores `d-…` son internos):
- d-... [titular corto] · [día] [hora]
- ...

Cifras a verificar antes de publicar:
- d-...: "[cifra]" → confírmala o ajústala

Ábrelos en la página Noticias de tu sitio para verlos en el calendario, ajustar fecha y hora y aprobarlos.
```

Si no hay cifras marcadas, omite ese bloque. Cierra con AskUserQuestion: «Revisarlos ahora», «Ajustar fechas», «Lo dejo para luego».

## Reglas finales

- Sin cifras inventadas; sin emojis en post ni slides; sin las marcas de IA de arriba.
- Cada borrador suena al profesional despierto a las 7 de la mañana pensando en LinkedIn.
- No pidas de nuevo lo que ya contestó en ambiguo: usa el mejor valor disponible y déjalo anotado.
- No guardes una cola de items aparte: el payload vive en la conversación.
- No publiques ni programes nada. Es del profesional y de `publish_due_drafts.py` con su aprobación.
