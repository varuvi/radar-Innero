# Como contribuir

Este repositorio es de lectura publica: puedes descargarlo, usarlo y hacer tu propia copia (fork).

No se aceptan cambios directos. Solo el propietario (@varuvi) puede modificar la rama `main`.

- Si tienes una idea o has visto un error, abre un issue.
- Si quieres proponer un cambio, abre un pull request desde tu fork. Se revisa y solo se incorpora con aprobacion del propietario.
- Para temas de seguridad no uses issues: sigue [SECURITY.md](SECURITY.md).
- No subas datos personales, credenciales ni informes de terceros.

El uso de nombres, logos e imagenes de terceros (por ejemplo Innero) depende de su permiso. Lee [NOTICE.md](NOTICE.md) antes de redistribuir.

## Cómo se revisa cada versión

Antes de subir cualquier versión a GitHub se pasan estas siete verificaciones, en este orden. Si una obliga a cambiar algo, se repiten todas las automáticas hasta que queden en verde. El resultado de cada una se anota en `docs/revisiones/X.Y.Z.md` (una página por versión).

1. **Seguridad y vulnerabilidad.** `python3 pipeline/scripts/probar_seguridad.py` y una lectura de todo lo nuevo que abre puertos, ejecuta órdenes, lee o escribe ficheros o acepta datos de fuera.
2. **Protección de datos.** `python3 pipeline/scripts/comprobar_privacidad.py` y comprobar que nada personal, ninguna clave ni código de verificación entra en el repositorio.
3. **Funcionamiento correcto.** `python3 pipeline/scripts/probar_experiencia.py`, `python3 pipeline/scripts/comprobar_version.py` (con el sitio regenerado: `python3 pipeline/scripts/construir_sitio.py --vacio`) y `python3 pipeline/scripts/comprobar_textos.py`, más una prueba a mano de lo nuevo.
4. **Experiencia de usuario.** Recorrer lo nuevo como lo vería una persona sin conocimientos técnicos: mensajes en palabras sencillas, pocos pasos, nada que rellenar a mano y confianza de que se hizo bien.
5. **Minimizar consumo de LLM.** Que lo que se pueda comprobar con un programa no lo haga el asistente, que los textos de instalación y de las tareas programadas no crezcan sin motivo y que no se vuelquen al chat textos largos si no hacen falta.
6. **Calidad del código.** Que compile, sin importaciones ni código sin uso, sin duplicados (una sola fuente para cada dato, por ejemplo la versión), funciones cortas y con una sola tarea, errores tratados con un mensaje claro y pruebas para lo nuevo.
7. **Compliance con buenas prácticas de desarrollo de plugins.** Manifiestos válidos y coherentes entre sí, rutas e iconos que existen, hooks seguros y rápidos, skills con su descripción, datos de la persona fuera de lo que se publica, política de privacidad y licencia al día, y lo que piden las guías de los directorios de OpenAI y Anthropic.
