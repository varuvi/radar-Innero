# Plantilla para tu informe de Innero Impacto

Esta carpeta es la estructura vacía de `datos/`. Para montar tu versión:

1. Copia `plantilla/datos/` a la raíz del repo como `datos/` (tu carpeta personal; el `.gitignore` la mantiene fuera de GitHub).
2. Convierte tu informe de Innero Impacto a Markdown y cárgalo con el panel (sección Informe) o con `pipeline/scripts/configurar_informe.py`: queda en `datos/05-fuentes/` y es la fuente (no se edita). Sin informe propio, el plugin usa el de `defecto/`.
3. Escribe tu nombre de pila en `datos/00-ajustes/ajustes.md` (o en Ajustes del sitio local): el asistente será "Radar <tu nombre>". Rellena `datos/01-identidad/identidad.md` con tu RADAR y tu trayectoria, siempre a partir de tu informe y de lo que tú confirmes.
4. Completa `datos/02-voz/perfil-de-voz.md` con tu gusto: rechazos (con su fuerza), mecánica de escritura y tus tres prioridades. El panel te lo pide con campos; lo que no deduzca queda `[por completar]`.
5. Las carpetas `references/` de cada skill son copias de estos ficheros para subir al plugin: cuando un md cambia, se copia encima y se resube.
6. Para LinkedIn, ajusta `datos/06-linkedin/criterios-noticias.md` y `calendario-editorial.md` a tu territorio.

Reglas que hereda toda la plantilla: nada se inventa, lo no verificado lleva `[por confirmar]`, y nada se publica sin tu aprobación.
