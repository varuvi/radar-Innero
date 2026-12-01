# Créditos y avisos

## Autor del plugin
**Valentin Ruiz** es el autor de radar-Innero (skills, paneles, scripts y sistema de diseño en carpeta aparte).

## Pipeline de LinkedIn
El pipeline de LinkedIn de este plugin (estructura de dos skills, clasificación en siete tipos de noticia, cuatro preguntas por noticia, investigación previa, borradores con aprobación, carrusel de 9 slides, publicador a Metricool, panel con Pool y Calendario) está adaptado de **linkedin-pipeline**, de **Alfonso Sainz de Baranda · Growth4U Systems**.

- Repositorio original: https://github.com/Growth4U-systems/linkedin-pipeline
- Licencia: MIT. Copyright (c) 2026 Alfonso Sainz de Baranda · Growth4U Systems.
- Cambios de esta versión: adaptación de Cowork a ChatGPT y Claude (skills en lugar de artifacts, sin Slack ni montajes de Cowork, preguntas numeradas en lugar de AskUserQuestion), scripts en Python con Pillow en lugar de Playwright, voz y criterios tomados del RADAR de cada persona, nombre del asistente obtenido en la instalación y editable, y diseño de Innero.

La licencia MIT original exige conservar el aviso de copyright y el texto de la licencia; ambos están en `LICENSE`.

## Método RADAR e Innero Impacto
El método RADAR y el informe de Innero Impacto son obra de **Arancha Ruiz Bachs, PhD** (Innero, https://innero.pro). Este repositorio no distribuye el método ni ningún informe: cada persona trabaja con el suyo.

## Diseño, iconos e imágenes
El diseño por defecto sigue la marca de Innero y vive en `diseno/` (copia original en `defecto/diseno-innero/`). El logotipo, los iconos y las imágenes de `diseno/imagenes/` se han descargado de https://innero.pro y son de Innero. **No tenemos constancia de un permiso de redistribución:** antes de publicar este repositorio, confirma con Innero que puedes redistribuirlos, o sustitúyelos (por ejemplo, con `disenar_desde_url.py` sobre un sitio tuyo o editando `diseno/diseno.json`).

Cuando cambias el diseño con la dirección de otro sitio, los colores, tipografías e imágenes son de ese sitio y de sus titulares: `diseno/diseno.json` guarda de dónde salen. Las tipografías por defecto, **Outfit** y **Manrope** (`diseno/fuentes/`, copia de respaldo en `pipeline/fuentes-respaldo/`), se distribuyen con licencia SIL Open Font License 1.1.

## Contenido personal
`datos/` trae los datos del autor de esta copia (en `plantilla/`, campos `[por completar]`). Si la persona que lo usa los rellena con los suyos, no deben publicarse (el `.gitignore` lo excluye). `plantilla/` es la estructura vacía.

## Informe por defecto
`defecto/informe-innero-impacto.md` es el informe de Innero Impacto de Valentin Ruiz, el autor, y lo usa el plugin mientras quien lo instala no cargue el suyo. Contiene datos personales de su autor y el `.gitignore` lo excluye del repositorio. El informe es obra de Innero (método de Arancha Ruiz Bachs): si algún día se publica, hace falta el consentimiento de su autor y la conformidad de Innero.
