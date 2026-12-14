# Revisión de mantenimiento: piloto privado

No es una nueva versión del plugin. No cambia lo que se instala, los manifiestos, la política de privacidad, los hooks, el sitio existente ni sus tareas. Google y las cuentas de asistentes no se han usado para desplegar ni para programar tareas.

1. Seguridad: prueba del repositorio y revisión del piloto: entrada limitada, enlaces HTTPS, texto sin HTML, lista cerrada de operaciones, control de revisión y bloqueo de escritura. Manifiesto de acceso de un solo propietario; pendiente comprobarlo en un despliegue autorizado.
2. Privacidad: comprobación automática del lote y revisión de la lista exacta de archivos. Solo código, documentación y datos ficticios. Sin claves, datos de cuentas, variables del entorno ni URL de despliegue.
3. Funcionamiento: regeneración del sitio, versiones, textos y experiencia del plugin; pruebas locales del piloto con servicios simulados, incluida persistencia e invalidación del lote. Falta toda verificación en producción.
4. Experiencia: ambas vistas se probaron a 320, 390 y 1280 px. Revisión visual en pantalla móvil: botones de texto, mensajes dentro de la página y distinción explícita entre lote guardado y automatización.
5. Consumo: validación, fechas, estados y comprobaciones locales por código; un mensaje manual de prueba por plataforma. No se añade ninguna tarea ni llamada a un modelo desde el sitio.
6. Código: validación sintáctica y pruebas repetibles para concurrencia, errores y guardado; no se agrega una dependencia al plugin.
7. Prácticas del plugin: verificación de versión y manifiestos del plugin sin cambios. Prototipo fuera de los manifiestos y rutas de instalación; no es una solicitud de alta en directorios. Licencia y política existentes sin cambios.
