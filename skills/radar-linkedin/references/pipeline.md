# Pipeline de LinkedIn

El flujo completo para publicar en LinkedIn con tu voz, sin que nada salga sin tu aprobación. Inspirado en el consejo del informe de Innero Impacto: "cuando compartas contenido en LinkedIn, explica por qué te parece relevante y qué relación tiene con tu RADAR".

Pipeline original: linkedin-pipeline, de Alfonso Sainz de Baranda (Growth4U), licencia MIT. Esta versión conserva su estructura, su lógica y sus recomendaciones, adaptadas a ChatGPT y a Claude, y al RADAR de Innero.

Las skills que lo ejecutan son `radar-linkedin` (coordina), `radar-linkedin-curador` y `radar-linkedin-redactor`. Este fichero es la definición operativa: etapas, cadencia y quién hace qué.

## Las 5 etapas

### 1. Batch diario (cada mañana)
- La tarea `pipeline/scheduled-tasks/01-batch-diario.md` busca noticias frescas: 5 por sector, en los sectores de `sectores.json`.
- Cada noticia lleva titular, fuente, fecha, enlace verificado, resumen y un ángulo propuesto con tu voz y relacionado con tu RADAR.
- Salida: `datos/06-linkedin/news/{sector}.json` y `_meta.json`.

### 2. Tú eliges (primera parada)
- Skill `radar-linkedin-curador`, o el Pool del panel (casillas "Elegir" y "Copiar selección").
- Eliges por número: de 1 a 3 recomendadas, 5 como máximo. Noticia sin elegir, noticia sin borrador.

### 3. Borrador
- Skill `radar-linkedin-redactor`: tipo de noticia, resumen del artículo con enlace, investigación de posiciones del mercado, cuatro preguntas, post de 800 a 1500 caracteres y carrusel de 9 slides con tu voz.
- Salida: `datos/06-linkedin/drafts/d-AAAA-MM-DD-N.json` con `approved: false` y `published: false`.

### 4. Tú apruebas (segunda parada)
- En `panel-linkedin.html` ajustas fecha y hora, retocas y pulsas Aprobar, o dices "aprueba [id o slug]" en el chat.
- Nada pasa a programado sin tu OK explícito.

### 5. Publicación y aprendizaje
- Metricool (opcional): `publish_due_drafts.py` programa los aprobados con fecha vencida o del día. Las credenciales viven en `pipeline/config/.env`, nunca en el chat. Sin Metricool, `preparar_publicacion.py` deja el paquete listo (carrusel en PDF + texto) y el asistente lo programa en LinkedIn con el navegador (nunca pulsa «Publicar ahora»: sale solo el día y la hora programados) o te lo entrega para programarlo tú.
- Cada publicación se anota en `registro.md`. Lo que se aprenda se propone a `radar-actualizar`.

## Cadencia

- Batch: cada mañana (propuesta: 07:08).
- Publicador: cada mañana (propuesta: 08:00).
- Posts: según `calendario-editorial.md` y `sectores.json` (propuesta inicial: 3 por semana [por confirmar]).

## Quién hace qué

| Tarea | La IA | Tú |
|---|---|---|
| Buscar noticias | Sí, con criterio RADAR | Eliges cuáles |
| Escribir el borrador | Sí, con tu voz | Respondes las preguntas y retocas |
| Aprobar | No | Sí, siempre |
| Programar / publicar | Prepara texto, carrusel y slot; programa solo lo aprobado | Decides y autorizas |
| Registrar y aprender | Propone el registro | Confirmas |

## Reglas

- Nada se publica ni se programa sin tu aprobación explícita. Sin excepciones.
- Nunca se inventan datos, cifras ni opiniones: lo que no está en las referencias o no lo has dicho tú, no existe. Cifras dudosas, `[verifica cifra]`.
- Una noticia sin enlace verificable no entra.
- Lo escrito en tu nombre es siempre borrador hasta tu OK.
- Credenciales, claves y tokens, nunca en el chat.
