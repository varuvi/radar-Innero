# Cambios

## 1.15.0 · 2026-12-04 (instalar en un solo paso)
- **Instalador de un comando:** nuevo `instalar.py`. En unos segundos comprueba el equipo, crea o conserva tus datos, pone tu nombre (solo en una instalación nueva), carga tu informe si lo tienes, sincroniza las skills, reinicia el sitio y comprueba el resultado. Termina con «todo correcto» solo si lo está; si no, con la lista exacta de lo que falta.
- **Menos preguntas:** el prompt de arranque solo pregunta tu nombre (si no lo sabe) y una vez por el informe. Durante la instalación no salta el recordatorio de los 10 minutos; después sigue igual.
- **Actualizar nunca borra:** una actualización no toca tus datos ni cambia tu nombre; reinstalar desde cero solo si lo pides con esas palabras y lo confirmas dos veces.
- **Si no se puede ejecutar nada (ChatGPT web):** el prompt lo dice en una frase y da cuatro pasos manuales mínimos.
- **Icono del plugin:** se quita el manifiesto raíz (plugin.json), que apareció en la 1.13.0 y es lo único estructural que distingue de la última versión donde el icono salía (1.10.5); se añaden variantes oscuras del icono y una comprobación automática de que las rutas existen.

## 1.14.0 · 2026-12-04 (vistas previas reales de los seis formatos del carrusel)
- **Vista previa de verdad en cada formato:** en «Formato del carrusel», cada uno de los seis enseña ahora tres láminas seguidas (portada, lámina del cuerpo y cierre) para ver cómo cambia de una a otra, más grandes y con el aspecto real del carrusel.
- **Siguen tu diseño en vivo:** las seis vistas se redibujan con los colores que tienes en pantalla (sin esperar a guardar) y con tu marca (logotipo y nombre, según las casillas). Si cambias el diseño, se actualizan solas.
- **Vista grande del formato elegido** encima de las seis, con las tres láminas a buen tamaño.
- **Noticias:** el filtro por sector muestra el nombre del sector (acortado si es largo, con el nombre completo al pasar el ratón) y las tarjetas de sector ya no llevan la insignia S1, S2…, solo el nombre
- **Logotipo legible en formatos claros:** el logotipo blanco de Innero desaparecía sobre fondo claro; ahora se tiñe del color del texto.
- Mientras se dibujan se ve un aviso, y si una no se puede dibujar lo dice en lugar de dejar un hueco. La página suelta (sin el asistente) lo explica con claridad.

## 1.13.2 · 2026-12-04 (instalar y actualizar con comprobación y confianza)
- **Cierre de instalación/actualización con verificación automática:** nuevo `cerrar_instalacion.py`. Reinicia el sitio, comprueba que la versión instalada y la del sitio en marcha coinciden, que tus datos siguen ahí y si el texto de las tareas programadas 01 y 02 está al día, y da un resumen corto en palabras sencillas que acaba en «todo correcto» o en lo que falta. Si falta pegar el texto de una tarea, lo entrega listo para pegar.
- **Reinicio real del sitio:** `arrancar_sitio.py --reiniciar` cierra el sitio en marcha y levanta uno nuevo con el código que hay en disco. Se hace al cerrar una instalación/actualización y es el primer paso de la tarea de noticias diarias, para que cargue siempre lo último.
- **Tareas programadas sin huecos:** el texto de la tarea de noticias ya no lleva «[nombre de pila]» (lee el nombre de los ajustes) y los nombres sugeridos los da el asistente con tu nombre. Cada ficha lleva un sello «Revisión del texto de la tarea» para saber si lo que pegaste es lo actual.
- **Proceso de revisión:** `CONTRIBUTING.md` fija las siete verificaciones previas a cada versión y `docs/revisiones/` guarda el resultado de cada una. Nueva comprobación `comprobar_textos.py` (sin huecos por rellenar, con sello de revisión).
- **Calidad del código:** una sola fuente para la versión (antes había tres copias) y funciones de arranque más cortas.

## 1.13.1 · 2026-12-04 (el icono del plugin vuelve a salir y el arranque dice su versión)
- **Arreglo del icono:** el `plugin.json` raíz que llegó en la 1.13.0 llevaba el bloque de OpenAI y, según la documentación oficial, ese bloque reemplaza por completo al manifiesto de `.codex-plugin/`, donde va el icono; ChatGPT mostraba un icono genérico en la lista de plugins y en el chat. El raíz se queda solo con la identidad portable (nombre, versión, descripción, autor, licencia), y la presentación (icono, descripciones y dirección de la política de privacidad) vuelve a venir del manifiesto de `.codex-plugin/`, como cuando funcionaba.
- **Versión visible:** al arrancar o reiniciar el sitio, el aviso del asistente y la página dicen qué versión está en marcha, para saber siempre qué copia está viva.
- **Reiniciar ya no revive una instalación vieja:** si queda abierto el sitio de una instalación antigua, el arranque ya no lo reutiliza en silencio: levanta la copia nueva en otra dirección local y avisa con claridad de cuál es la buena y cuál la vieja (la vieja se cierra sola al dejar de usarse).
- **Actualización más fiable:** la guía de actualización del bootstrap refresca también la copia instalada que arranca sola al reiniciar (sin tocar datos, diseño ni claves) y pide comprobar la versión después de reiniciar.
- **README al día:** los pasos de instalación y actualización (zip nuevo, «Actualizar mi plugin», cerrar la copia vieja, comprobar la etiqueta de versión) están en el README en español e inglés.

## 1.13.0 · 2026-12-03 (política de privacidad, soporte visible, inglés y manifiesto raíz para OpenAI)
- **Política de privacidad publicada:** nuevo `PRIVACIDAD.md` con qué datos usa el plugin, dónde se guardan (solo en tu ordenador), qué sale y cuándo (Metricool y el diseño desde una web, siempre por acción tuya) y cómo borrarlo todo. Es requisito de los directorios de OpenAI y de Anthropic.
- **Contacto de soporte visible:** el README y la política apuntan al tablón de issues del repositorio como canal de ayuda.
- **Documentación también en inglés:** `PRIVACY.md` (misma política que `PRIVACIDAD.md`), `README_EN.md` (mismo contenido que el README) y las descripciones de los manifiestos en inglés, pensando en los revisores y las personas usuarias de los directorios. El plugin en sí sigue en español.
- **Manifiesto raíz para OpenAI:** nuevo `plugin.json` en la raíz con el bloque `extensions.com.openai` (el formato portable que OpenAI pide a los paquetes nuevos), ya con la dirección de la política de privacidad. El manifiesto de `.codex-plugin/` se mantiene como respaldo de compatibilidad y también lleva esa dirección.

## 1.12.0 · 2026-12-03 (carrusel con o sin logotipo y nombre, y documentación al día)
- **El carrusel, con o sin marca:** dos casillas nuevas en Configuración > Diseño > «Marca del carrusel»: «Poner un logotipo en los carruseles» (el tuyo si lo has subido; si no, el de Innero; y si la quitas, ese espacio queda vacío) y «Poner el nombre en los carruseles» (tu marca o «Radar» y tu nombre). Valen para los 6 formatos y la maquetación se mantiene sin ellos (la numeración de láminas queda centrada en el pie).
- **Documentación al día:** las guías de montaje todavía contaban la publicación antigua («borrador en LinkedIn») y no mencionaban los 6 formatos ni los resúmenes con referencias de las noticias. Actualizadas a cómo funciona hoy. (Era un residuo real de la 1.11.0; lo que se ve en la lista de ficheros de GitHub con números viejos es solo el historial de cambios de cada carpeta, no contenido desactualizado.)
- **Diseño de fábrica más claro:** el diseño por defecto ahora escribe las tres opciones del carrusel (formato, logotipo y nombre) para quien lo edita a mano.
- **Probado:** prueba automática en navegador real (3 comprobaciones: las casillas aparecen activas, quitarlas guarda la preferencia y volver a ponerlas también), los 6 formatos dibujados con marca, sin marca y con cada una por separado revisados a ojo, y las 4 revisiones en verde también sobre una copia limpia de GitHub.


## 1.11.0 · 2026-12-03 (noticias con resumen, prompt al copiar, borradores que avanzan, carrusel a tu gusto y publicación programada)
- **La versión ya no se cuela en tus cosas:** el número de versión del plugin salía dentro de los textos que se generan para el asistente y las tareas programadas. Se ha quitado de ahí; la versión solo aparece en la insignia del sitio.
- **Noticias con resumen y referencias:** cada noticia del batch trae un resumen en español de 4 a 6 frases y un apartado de referencias (quiénes son las personas y empresas citadas, qué hacen y dónde están). En la página de noticias se despliega con «Resumen y referencias».
- **«Elegir» copia un prompt completo:** antes copiaba solo los números de las noticias elegidas. Ahora copia un prompt listo para pegar en el chat que le dice al redactor qué noticias redactar y dónde guardar los borradores.
- **El pipeline ya se mueve al aprobar:** aprobar un borrador no cambiaba su estado en la página del pipeline (siempre salía «borrador») por un fallo al leer el estado. Corregido: propuesto → aprobado → programado/publicado.
- **Carrusel a tu gusto:** en la pestaña Diseño hay 6 formatos visuales predefinidos (oscuro, claro, cinta, contraste, acento y minimal), con muestra dibujada con tus colores. Tocas uno y los carruseles nuevos salen así.
- **Publicación = programar en LinkedIn:** lo aprobado ya no se deja en borradores (LinkedIn no los tiene): se programa en LinkedIn con la fecha y hora que digas, las del borrador, tu cadencia o, sin ninguna, tres semanas después a las 08:30. Nunca se pulsa «Publicar ahora». El panel marca esos borradores como «programado».
- **Probado:** prueba automática en navegador real sobre el sitio local (10 comprobaciones: resumen y referencias se ven, el prompt se copia completo, aprobar actualiza el pipeline, el estado programado aparece, los 6 formatos se dibujan y se guardan, y la versión no aparece en Configuración), con capturas revisadas a ojo. La programación en LinkedIn con la sesión real no se puede probar sin tu cuenta: el procedimiento quedó escrito paso a paso en la tarea programada.


## 1.10.5 · 2026-12-02 (retoques de claridad en Configuración)
- La portada del asistente decía «Cinco pasos» y son cuatro (Tú, Voz, LinkedIn y Diseño).
- Solo la tarjeta de LinkedIn llevaba un número («4 ·») y las demás no: numeración quitada para que todas se lean igual.

## 1.10.4 · 2026-12-02 (el aviso de «cambios sin guardar» solo salta cuando es verdad)
- **El fallo:** Chrome preguntaba «¿Quieres salir del sitio web?» muchas veces sin motivo en Configuración: solo moverse entre las pestañas del asistente ya marcaba la página como «con cambios», aunque no hubieras tocado nada o el autoguardado ya hubiera terminado. Ahora el aviso compara lo que hay en pantalla con lo último guardado de verdad y solo salta si hay cambios reales sin guardar (también en la primera pestaña, donde antes no protegía).
- **Guardar al salir:** si cierras o cambias de pestaña justo después de escribir (antes de que el autoguardado termine), la página guarda en ese momento; ya no hace falta esperar un segundo de más.
- **Aviso de estado fiable:** el indicador de arriba dice «Cambios sin guardar…» mientras espera, «Autoguardando…» mientras guarda, «Autoguardado» solo cuando de verdad se guardó y «No se pudo autoguardar» si falla (y entonces el aviso de salida sí te protege).
- **Probado:** prueba automática en navegador real sobre el sitio local (9 comprobaciones: navegar por pestañas ya no avisa, editar y deshacer tampoco, con cambios reales sí avisa, al salir guarda y el indicador dice la verdad en cada momento), con capturas revisadas a ojo.

## 1.10.3 · 2026-12-02 (instalación desde cero: las skills reciben tus datos de verdad)
- **El fallo:** en una instalación nueva desde GitHub, las carpetas `references/` de las skills no existen (los datos personales no se publican) y las copias solo se escribían donde el fichero ya existía: el informe, la identidad, la voz, los logros, los pendientes y los criterios de noticias no llegaban a las skills. Ahora cada fichero se copia a las skills que lo citan en su `SKILL.md`, creando lo que falte, y también se sincronizan la identidad y los criterios de noticias (antes no se copiaban nunca).
- **Nuevo paso del arranque:** tras rellenar tus datos, el bootstrap ejecuta `sincronizar_skills.py` para dejar todas las references al día, y sirve para rehacerlo en cualquier momento.
- **Dos avisos honestos:** el informe de ejemplo no siempre está en la copia de GitHub (lleva datos de su autor y no se publica): si falta, el arranque lo dice claro y sigue con [por completar]. Y la tarea de noticias ya avisa de que los criterios de noticias pueden no existir todavía (se crean con el uso).
- **Probado:** prueba automática nueva que simula la instalación desde cero sobre una copia limpia (informe cargado llega a las cinco skills que lo citan, identidad y voz a las suyas, y ninguna skill recibe un fichero que no cita), y sitio construido, servido en local y panel generados desde esa copia.

## 1.10.2 · 2026-12-02 (repaso de control: dos retoques de seguridad)
- **Logotipo del carrusel:** el tamaño de la imagen se comprueba antes de decodificarla, así una imagen trucada y enorme no se llega a abrir. Siguen valiendo solo PNG, JPEG o WebP, guardados solo en tu equipo.
- **Preparación de publicación:** un borrador suelto pasado a mano con un id que no cumple el formato se rechaza en vez de prepararse. Los borradores de tu carpeta ya estaban validados.

## 1.10.1 · 2026-12-02 (tareas programadas con nombre propio y texto al día)
- **Nombres sugeridos:** las fichas de las dos tareas programadas proponen ahora un nombre («Radar [tu nombre]: noticias diarias» y «Radar [tu nombre]: publicar aprobados») para que las reconozcas en la lista de tu plataforma. Antes no indicaban nombre y cada asistente ponía el suyo, y parecía que faltaban tareas.
- **Al actualizar el plugin:** el arranque te pregunta si quieres el texto nuevo de cada tarea ya creada y te lo da listo para pegar editándola (las tareas programadas no se actualizan solas cuando cambia el plugin). Las guías de ChatGPT y Claude lo recuerdan.

## 1.10.0 · 2026-12-02 (publicar sin Metricool: el asistente te lo deja en borradores de LinkedIn)
- **Nueva vía de publicación sin Metricool:** si no tienes credenciales en tu ordenador, el publicador ya no se queda sin hacer nada: prepara el paquete de cada borrador aprobado en `datos/06-linkedin/publicados/<id>/` (el carrusel en PDF, que LinkedIn admite como documento, el texto del post y los pasos en palabras sencillas). Nada cambia si usas Metricool: esa vía sigue igual.
- **El asistente lo sube como borrador:** si tu plataforma tiene navegador con tu sesión de LinkedIn, la tarea programada le pide abrir LinkedIn despacio, comprobar que la sesión es la tuya, pegar el texto, adjuntar el PDF, supervisar con lupa que el carrusel carga y se ve bien (con capturas) y cerrar eligiendo «Guardar borrador». Nunca pulsa «Publicar» ni «Programar»: la última palabra es siempre tuya. Si LinkedIn pide iniciar sesión o un código, para y te avisa. Y si tu plataforma no tiene navegador, te entrega el PDF y el texto con cuatro pasos sencillos para publicarlo tú.
- **Protecciones:** el texto se valida (no vacío, máximo 3000 caracteres, que es el límite de LinkedIn), las láminas del PDF se cuentan contra el borrador y el paquete nunca marca nada como publicado ni aprobado: eso solo lo haces tú. La guía de ChatGPT, la de Claude y la skill del pipeline cuentan la nueva vía.
- **Carrusel con tu marca y tu diseño:** en la pestaña de diseño del sitio de configuración hay una tarjeta nueva, «Marca del carrusel»: pones el nombre de tu marca (sale en la insignia y en el pie) y subes tu logotipo desde tu ordenador (PNG, JPEG o WebP; se comprueba que es una imagen de verdad y se guarda solo en tu equipo, nunca en el repositorio). Con logotipo propio, el de Innero desaparece de las láminas. Los colores y las tipografías del carrusel salen del diseño que elijas (también el de «desde una dirección web», que sigue siendo solo estético y no copia logotipos). Quitar el logotipo devuelve el de Innero.
- **Probado:** la preparación del paquete tiene prueba automática nueva (paquete completo en una copia temporal, borrador intacto y aviso claro si el texto se pasa de largo) y también la marca del carrusel (logotipo válido, rechazo de archivos que no son imagen, nombre leído y carrusel que cambia de verdad); la lámina con logotipo y nombre propios se ha revisado a simple vista y el PDF generado se ha revisado a simple vista. Lo que no se puede probar sin tu cuenta real de LinkedIn es la subida del borrador en el navegador: la tarea lo deja escrito paso a paso y el asistente lo supervisa en vivo.

## 1.9.0 · 2026-12-02 (actualizar sin miedo: el arranque pregunta antes de tocar nada)
- **Modo actualización en el prompt de arranque:** si ya tienes el plugin montado con tus datos, el arranque ya no instala de cero sin más: primero te pregunta qué quieres. *Actualizar* (recomendado) no toca tu configuración, tu voz, tu identidad, tus sectores ni tus borradores: solo pone al día las skills, no duplica las tareas programadas y regenera tu sitio, y te dice qué versión tenías y cuál tienes. *Reinstalar desde cero* borra todo lo tuyo sin vuelta atrás: por eso avisa en palabras claras, sugiere guardar antes una copia («Descargar mi configuración») y pide una segunda confirmación explícita; sin ella, nunca borra nada.
- **Explicado donde hace falta:** el README y las guías de ChatGPT y Claude cuentan ahora cómo se actualiza y recuerdan que tus datos están solo en tu ordenador (en Claude Code, además, el plugin ya los conserva y restaura solo al actualizar).

## 1.8.0 · 2026-12-02 (revisión completa en cinco pasadas: seguridad, datos, funcionamiento, consumo del asistente y experiencia)
- **Seguridad:** en el panel de noticias, el mensaje de error de un sector sin noticias ya se muestra como texto seguro (antes se insertaba sin escapar en la página). Revisados además el servidor local (solo tu ordenador, clave de sesión y origen), la descarga de páginas (rechaza direcciones trucadas y redes privadas), los permisos de escritura de los scripts y la ausencia de claves o secretos en el repositorio: todo correcto.
- **Protección de datos:** ni en los ficheros ni en todo el historial del repositorio hay correos, teléfonos ni datos personales ajenos al autor. Los ficheros personales (tu informe, tus ajustes, tus noticias y borradores) siguen fuera de lo que se publica.
- **Funcionamiento:** pasan las cuatro pruebas automáticas (seguridad, versión, experiencia y privacidad), el panel se genera bien con datos de ejemplo y el dibujo de carruseles produce las seis láminas esperadas, revisadas a simple vista. No se puede probar sin tus credenciales la programación en Metricool, ni la instalación en cada plan de ChatGPT y Claude.
- **Consumo del asistente:** las skills ya no releen tu informe entero cada vez. El consejero solo lo abre cuando hace falta el diagnóstico completo, y el consejo sobre comentar noticias se anota una vez (al completar tu voz desde el informe) donde el redactor lo lee directamente.
- **Experiencia:** revisadas a simple vista las cuatro páginas del sitio (inicio, configuración, noticias y pipeline): mismo aviso de versión y de autoguardado, lenguaje sin tecnicismos y avisos de privacidad visibles.

## 1.7.0 · 2026-12-02 (README nuevo: instalar, seguridad y qué hace, a lo primero)
- **README reescrito** para quien no es técnico: lo primero es la instalación, con las alternativas separadas entre ChatGPT (zip y prompt de arranque, @plugin-creator, marketplace de Codex) y Claude (subir el zip o añadir el marketplace en claude.ai, Claude Code), y un truco para saber si el sitio está al día (la versión de arriba). Después, qué hace el plugin y las seis skills, la seguridad y la protección de datos con su propio apartado, la estructura de carpetas y los créditos (método RADAR de Arancha Ruiz Bachs, linkedin-pipeline de Alfonso Sainz de Baranda, autor y licencia).
- **Seguridad sin promesas vacías:** el apartado solo afirma lo probado (sitio solo en tu ordenador, clave de sesión y origen para guardar, rechazo de direcciones trucadas, copias locales, aprobación siempre tuya) y dice claro qué no se puede probar: cada plataforma en cada plan.
- **Lo técnico, aparte:** nuevo `docs/tecnico.md` con la regeneración del sitio, los scripts, las variables, los manifiestos, Metricool, las cuatro pruebas y cómo publicar tu copia en GitHub.

## 1.6.0 · 2026-12-02 (todas las vías de instalación abren el sitio actual)
- **Causa del «portal de configuración antiguo»:** el repo publicaba páginas sueltas y viejas (`plantilla/panel-linkedin.html`, de la 1.1.0 y sin versión visible) y los restos del panel RADAR retirado en la 1.2.0 (`build_panel_radar.py`, `radar_panel_datos.py`, `panel-radar.template.html`). Al instalar con el zip y el prompt de arranque, el asistente podía abrir una de esas páginas en vez del sitio. Se borran todas: la puerta es siempre el sitio (inicio, configuración, noticias y pipeline).
- **Prompt de arranque:** nuevo paso que comprueba la versión: la que aparece arriba de cada página («radar-Innero · versión X.Y.Z») tiene que coincidir con la última del repositorio; si no, el asistente regenera el sitio y lo abre de nuevo. Además: abrir siempre el sitio, nunca una página suelta del repositorio.
- **Marketplace de Claude:** nuevo `.claude-plugin/marketplace.json`, así el repo se puede añadir como marketplace en claude.ai (Customize > Plugins > Add marketplace) y en Claude Code (`/plugin marketplace add`), igual que ya pasaba con ChatGPT/Codex.
- **Documentación al día:** README, guías de ChatGPT y Claude y LEEME de diseño ya no nombran el panel RADAR retirado, explican cómo reconocer la versión del sitio y la guía de Claude suma la vía marketplace. Las guías de diseño ya no decían que se copian imágenes de otra web (desde la 1.4.0 nunca se copian).
- `aplicar_diseno.py` ya no regenera el panel viejo: reconstruye el sitio (el tuyo y el genérico) y el panel de noticias.
- Pruebas nuevas: vías de instalación presentes y marketplace válido, ninguna página HTML suelta fuera del sitio, las cuatro páginas del sitio muestran la versión actual y el comprobador de versión no deja publicar una página vieja.

## 1.5.0 · 2026-12-02 (un solo indicador de versión y de autoguardado)
- **Faldón unificado:** en todas las páginas, un único indicador «radar-Innero · versión X.Y.Z» arriba a la derecha de la barra, con el mismo estilo. Se quitan las repeticiones (cabecera de cada página, pie y «Sitio local · versión»).
- **Autoguardado:** el aviso dice «Autoguardado» (antes «se guarda solo» o «Cambios guardados») y en Configuración tiene el mismo estilo que en Noticias.
- La barra ya no lleva ningún nombre propio por defecto: sale el de pila de quien configura (o nada).
- Prueba nueva: la versión sale una sola vez por página.

## 1.4.0 · 2026-12-02 (el diseño desde una web es solo estético)
- **Diseño desde una dirección web:** ahora solo toma colores, tipografías, tamaño y color del texto. Ya no copia logotipos, imágenes ni fondos de esa web (antes se incrustaba su logo en la cabecera de Noticias). Los logotipos e imágenes siempre son los de Innero y los iconos se tiñen con la paleta nueva. Para quitar un logo ajeno de un diseño anterior: «Volver al diseño de Innero» o aplicar de nuevo la dirección.
- Prueba nueva que comprueba que ninguna imagen de la web de origen entra en el diseño.

## 1.3.0 · 2026-12-02 (Tú lo reúne todo, voz desde el informe, icono)
- **Tú:** nombre de pila, idioma y tono directamente, sin título ni cartel «Radar + nombre». Al empezar todo está a cero (el nombre también: ya no hay ninguno por defecto). Debajo, el gráfico de araña con su porcentaje y el estado del informe: aquí se carga el informe, o se pulsa «Completar mi voz a mano». La pestaña Informe desaparece (quedan Tú, Voz, LinkedIn y Diseño).
- **Voz desde el informe:** al decir «completa mi voz con mi informe», el asistente pide el informe si falta y, si está, propone una primera versión de quién eres, prioridades, rechazos, cómo escribes, límites y ejemplos y logros, solo con lo que el informe dice y con la frase de origen. Con tu sí, se guarda sin pisar lo que ya escribiste, los logros quedan por confirmar y el sitio avisa «Primera versión sacada de tu informe: revísala y cámbiala». Nada de contenido personal viaja en GitHub: la voz sale del informe de quien instala.
- **Icono de pestaña** en las cuatro páginas del sitio (incrustado, sin cargar nada externo).
- Pruebas ampliadas.

## 1.2.0 · 2026-12-02 (correcciones de diseño del sitio de configuración)
- **Pestaña «Tú»:** nuevo gráfico de araña (radar) con los siete apartados de tu voz, cada uno clicable. Aquí están ahora «Descargar mi configuración» y «Cargar mi configuración». Desaparece la pestaña Guardar: los cambios se guardan solos (indicador «Cambios guardados»).
- **Informe:** ya no se pega texto. Se elige un archivo (PDF, Word o texto) y se convierte a Markdown en tu ordenador, sin programas externos (límite 6 MB). Los PDF escaneados (solo imagen) no se pueden leer: se avisa y se pide exportar a Word o texto.
- **Voz:** campos homogéneos (Prioridad 1, 2, 3), al menos tres Rechazos y tres Logros con opción de añadir más, títulos más claros en «Cómo escribes», apartado renombrado «Límites y ejemplos», sin Pendientes (los datos y archivos de pendientes se conservan), «Otros datos» en texto libre. La página ya no salta arriba al pulsar botones.
- **Diseño desde una dirección web:** además de la paleta toma tipografías, tamaño y color del texto, imágenes y fondos. Los iconos y gráficos se tiñen con la paleta (no se sustituyen por los del sitio). Nuevo control de tamaño del texto (14 a 20).
- Nueva ruta local de subida de informe: exige el token y el origen del propio sitio, limita tamaños y no ejecuta programas.
- Pruebas ampliadas en `probar_experiencia.py`.

## 1.1.1 · 2026-12-02 (icono y catálogo para instalar desde GitHub)
- **Catálogo de plugins.** Nuevo `.agents/plugins/marketplace.json`: el repo se presenta a ChatGPT/Codex como catálogo con un solo plugin (`radar-innero`, ruta `./`), de modo que al instalarlo desde la URL de GitHub se lee el manifiesto con su icono de Innero (`assets/icon.png`, `assets/logo.png`) en vez de la bombilla por defecto. Causa probable, no verificada en ChatGPT real.
- Sin cambios en skills, sitio ni datos.

## 1.1.0 · 2026-12-02 (experiencia para personas no técnicas)
- **Lenguaje llano.** Las skills, el sitio y las guías de uso ya no mandan a la persona a ficheros, carpetas ni comandos: hablan de «tu perfil», «tu voz», «tu configuración» y «tu sitio de configuración». Cada skill lleva un bloque de reglas de conversación.
- **AskUserQuestion siempre**, en Claude y en ChatGPT, también para elegir noticias, aprobar cambios y cerrar cada paso. Las cuatro preguntas del redactor van en una sola llamada.
- **Pregunta al menos cada 10 minutos.** Regla en las skills y, en Claude Code, un hook que avisa al asistente si pasan 10 minutos de trabajo con una skill de Radar sin preguntar (`pipeline/scripts/ritmo_preguntas.py`). Guarda solo tres marcas de tiempo.
- **Sitio embebido y arrancado en local.** Nuevo `hooks/hooks.json` y `pipeline/scripts/arrancar_sitio.py`: al abrir sesión crea los datos si faltan, genera el sitio, lo arranca en 127.0.0.1 (se abre solo la primera vez) y lo cierra tras 12 h sin uso. Sin servicios del sistema ni arranque con el equipo. En ChatGPT con Codex lo arranca el asistente con el mismo script. Copia de tus datos en el directorio de datos del plugin y restauración tras una actualización.
- **La página Noticias guarda sola** fechas, textos y aprobaciones (`/api/borrador`): sin elegir carpetas ni descargar ficheros. Solo cambia borradores que ya existen y nunca toca `published`.
- Se retira el panel antiguo `panel-radar.html` del servidor (el sitio cubre todo). La configuración se llama «mi configuración» y su texto queda plegado.
- **/visualize** para resultados visuales y, en respuestas largas, pregunta si quiere una versión visualmente mejorada.
- Nuevo `pipeline/scripts/probar_experiencia.py`: prueba de hooks, skills, lenguaje del sitio, ritmo de preguntas, servidor local, guardado y restauración.

## 1.0.9 · 2026-12-01 (icono de Innero y enlaces del plugin)
- **Icono correcto.** El `icono-innero.png` anterior (160 px) era el dibujo del radar, no el logo. Ahora el icono es el de innero.pro (512x512, cuadrado): `assets/icon.png` (compositor) y `assets/logo.png` (ficha). Mismo permiso pendiente con Innero que el resto de imágenes (ver `NOTICE.md`).
- **Manifiesto de ChatGPT/Codex nuevo:** `.codex-plugin/plugin.json` con `interface` (nombre, descripcion, `composerIcon`, `logo`, `websiteURL`, color) siguiendo la documentación de OpenAI. El icono es el mismo en escritorio y móvil: no hay campo distinto por dispositivo.
- **Enlaces en los metadatos de ambos manifiestos:** `homepage` = https://innero.pro, `repository` = https://github.com/varuvi/radar-Innero, `author.url` = https://github.com/varuvi, junto a versión y autor. En Claude el campo `icon` apunta a `assets/logo.png`.
- `comprobar_version.py` vigila también `.codex-plugin/plugin.json` (versión) y que los iconos existan, sean cuadrados y de 48 px o más; `--fijar` sincroniza la versión.

## 1.0.8 · 2026-12-01 (experiencia de uso)
- **Cargar un ajustes.md** desde el primer paso: sigues donde lo dejaste, también sin servidor local. Se lee como dato no fiable (solo el bloque `json radar-ajustes`, validado) y el texto se muestra siempre como texto.
- **Aviso al salir** si hay cambios sin guardar o descargar.
- **Móvil:** los seis pasos caben en una cuadrícula de 3x2 (antes había que desplazar) y la cabecera se ajusta.
- **Teclado y lector de pantalla:** al cambiar de paso el foco pasa al título del paso y se anuncia el estado de la carga.
- Revisado en móvil (390 px) y escritorio; el aspecto de iconos vacíos en las capturas es solo falta de fuentes emoji del equipo de pruebas.

## 1.0.7 · 2026-12-01 (protección de datos)
- Nuevo `comprobar_privacidad.py`: revisa lo que Git vigila y avisa de carpetas personales (`datos/`, `sitio-local/`, copias, `.env`), tokens y claves, teléfonos y correos. `--hook` lo instala como pre-commit; `--staged` mira solo lo que vas a subir.
- Las copias previas de `aplicar_ajustes.py` van a una carpeta con permisos solo para tu usuario.
- README: nueva sección de privacidad (dónde viven tus datos, qué no sale de tu equipo, cómo borrarlo todo).
- Revisado: la web no envía datos fuera, no guarda nada en el navegador salvo que lo actives, y los ficheros personales siguen fuera de Git.

## 1.0.6 · 2026-12-01 (auditoría de seguridad)
- Nuevo `probar_seguridad.py`: pruebas sin red de SSRF (loopback, redes privadas, metadatos de nube, IP en decimal y hexadecimal, IPv6 mapeado, esquemas raros, usuario en la dirección, puertos) y de las direcciones que acepta la configuración. Úsalo antes de cada entrega.
- Direcciones: la configuración y `aplicar_ajustes.py` exigen un dominio con terminación válida (TLD) y rechazan `.local`, `.internal`, `.corp`, `.intranet`, `.lan`, `.home` y el punto final.
- Servidor local: una descarga de diseño cada 5 s como máximo y cabecera Permissions-Policy (sin cámara, micrófono ni ubicación).
- Panel de LinkedIn: el escapado de texto también cubre la comilla simple.
- Las páginas del sitio y el panel mantienen CSP sin red ni recursos externos; revisado que no hay `innerHTML` con datos sin escapar ni enlaces sin validar.
- Revisado sin cambios: `radar_web.py` conecta a la IP ya validada (sin segunda resolución DNS), valida cada redirección y limita tamaño, tiempo y peticiones.

## 1.0.5 · 2026-12-01 (sitio del plugin, diseño por dirección, sectores dinámicos, voz completa)
- **Sitio del plugin.** Cuatro páginas con el mismo diseño y la misma navegación: inicio, configuración, noticias (el panel de LinkedIn) y pipeline (etapas, borradores por estado, cadencia, tareas programadas). `construir_sitio.py` las genera: `sitio/` genérico (se publica) y `sitio-local/` con tus datos (no se publica). Se crea al instalar (paso 7 del BOOTSTRAP_PROMPT). `servidor_config.py` las sirve en local y guarda directamente.
- **Diseño desde una dirección pública, en la configuración.** El paso Diseño admite la URL de un sitio público: el plugin toma sus colores, tipografías e imágenes (`disenar_desde_url.py`, descarga segura). Se valida en la página (solo https, nada de IP ni redes internas) y otra vez en el servidor.
- **Sectores dinámicos.** La configuración admite añadir, quitar y describir sectores (hasta 12) y fija las noticias por día de cada uno. El batch diario, las skills y el panel buscan y muestran TODOS los sectores, no solo los cinco iniciales.
- **Voz completa.** El paso Voz recoge todo lo que hace falta: identidad núcleo y RADAR, tres prioridades, rechazos con su fuerza y ejemplo literal, mecánica, líneas rojas, tarjeta rápida, textos de muestra, logros con cifra y fuente, pendientes con «Lo confirmo» y otros datos.
- **Aplicar de verdad.** Nuevo `aplicar_ajustes.py`: lee el bloque `json radar-ajustes` de `ajustes.md` (como entrada no fiable, validada campo a campo) y escribe sectores.json, perfil de voz, logros, pendientes, identidad y diseño, con copia previa en `datos/00-ajustes/copias/`. Con `--comprobar` enseña qué cambiaría.
- **Experiencia.** Pasos con anterior/siguiente, subpasos de voz, validación en directo, accesibilidad (etiquetas, foco visible, lector de pantalla, sin animaciones si lo pides) y «Recordar en este navegador» apagado por defecto.
- Seguridad: la página no usa `innerHTML` con datos de la persona, lleva una política CSP sin red y sin recursos externos, y el servidor local exige token, Host y Origin propios.

## 1.0.4 · 2026-12-01 (una sola versión en todo el repo)
- Revisado el repo entero: había números distintos según el sitio. `panel-radar.template.html` (bloque "Versión" y pie) decía 1.0.2 y los paneles generados con él heredaban ese número; `guia-claude.md` nombraba `radar-Innero-1.0.2.zip` y el README sugería un commit "1.0.2", cuando el manifiesto ya iba por 1.0.3.
- La versión vive solo en `.claude-plugin/plugin.json`. El panel la lee al generarse (`radar_common.read_version`, marcador `__VERSION__` en la plantilla): ya no hay número escrito a mano en la plantilla.
- Las guías y el README ya no llevan número fijo (`radar-Innero-<versión>.zip`).
- `sitio/configuracion.html` pasa a 1.0.4 (es un único fichero autónomo y no puede leer el manifiesto; lleva el número en tres sitios).
- Nuevo `pipeline/scripts/comprobar_version.py`: comprueba que manifiesto, sitio y CHANGELOG coinciden (`--fijar` corrige el sitio). Úsalo antes de cada entrega.
- Eliminado `4-README.md`, copia duplicada y mal nombrada del README.
- Nota histórica: las entradas v1-v9 de más abajo son del esquema antiguo; el esquema actual empieza en 1.0.0.

## 1.0.3 · 2026-12-01 (sitio de configuración propio del plugin)
- Nuevo `sitio/configuracion.html`: la web de configuración del propio plugin. Un solo fichero HTML dinámico, sin dependencias ni conexión, visual y en cinco pasos (nombre, informe, voz, pipeline de LinkedIn y diseño). Muestra el radar animado, el asistente "Radar <nombre>" en vivo, un anillo de progreso de la voz, el flujo del pipeline con sus dos paradas obligatorias y una vista previa de colores. Genera el fichero `ajustes.md`.
- En Claude se pega como artifact (un solo fichero). En ChatGPT se abre como sitio o se pega el HTML en el chat. La página no guarda nada por sí sola: copias o descargas `ajustes.md` y el asistente lo aplica pidiéndote confirmación.
- Sin cambios en las skills.

## 1.0.2 · 2026-12-01 (créditos sin tilde, icono de Innero)
- Créditos del autor sin tilde: Valentin Ruiz.
- Icono del plugin: `icono-innero.png` en la raíz (icono de Innero) y campo `icon` en el manifiesto (`.claude-plugin/plugin.json`), para que Claude lo muestre; la guía de ChatGPT indica subirlo al crear el plugin.
- Permiso de Innero para logotipo, iconos e imágenes: pendiente (lo gestiona el autor con Innero). El repo se mantiene privado mientras tanto.
- Desde esta versión las entregas van al repo de GitHub radar-Innero; el email solo si lo pide el autor.

## 1.0.1 · 2026-12-01 (el plugin se llama radar-Innero)
- Renombrado: radar-Innero-plugin pasa a radar-Innero. Carpeta del zip, manifiesto (name: radar-innero), créditos, guías, pie de los paneles y nombre del zip (radar-Innero-1.0.1.zip). El repositorio de GitHub también se llama radar-Innero.
- Sin cambios de funcionalidad.

## 1.0.0 · 2026-12-01 (nuevo esquema de versionado)
- Nueva numeración: se abandona el esquema v1-v9 y se adopta MAYOR.MENOR.PARCHE. Cada nueva versión suma en el último dígito; al llegar a 9, suma en el segundo, y así sucesivamente. Esta 1.0.0 es la primera con el nuevo esquema (continúa a la v9.1: sin contenido de prueba, montada con el informe del autor).
- Manifiesto, paneles, pie y README usan 1.0.0; el zip se nombra radar-Innero-1.0.0.zip.


## v9 · 2026-12-01 (nombre del plugin, nombre del instalador, paridad ChatGPT/Claude)
- El plugin pasa a llamarse **radar-Innero** (carpeta y zip).
- El nombre del sitio es "Radar <nombre de pila de quien lo instala>": se obtiene en la instalación (en Claude Code se pide al activar el plugin vía `userConfig` del manifiesto; en ChatGPT puede salir de la memoria o del perfil; si la plataforma no lo da, el asistente lo pregunta en el primer arranque). El valor por defecto pasa de "Prueba" a **"Valen"**. Sigue editable en Ajustes del sitio local.
- Paridad ChatGPT/Claude: nuevo manifiesto `.claude-plugin/plugin.json` (el mismo zip se sube a claude.ai en Customize > Plugins, sirve en Cowork y se carga en Claude Code); nueva `docs/guia-claude.md`; `docs/guia-chatgpt.md` revisada con la documentación oficial (retirada de GPT el 11 dic 2026, creación con @plugin-creator, Scheduled, límites del chat Instant con scripts). BOOTSTRAP_PROMPT multiplataforma. Las skills ya no presuponen ChatGPT.
- Se mantienen las correcciones de seguridad de v6, la protección de datos de v7 y el diseño en carpeta aparte de v8.
- Sin contenido de prueba: el sitio y el panel se entregan montados con los datos reales del informe del autor (radar, claves, frenos, plan, pendientes y sectores de LinkedIn), con aspecto de producto terminado. El contenido del panel vive en `datos/panel-radar.json` (excluido de git); la plantilla vacía muestra estados `[por completar]`.

## v8 · 2026-12-01 (créditos, informe del instalador, diseño en carpeta aparte)
- Créditos: Valentin Ruiz figura como autor del plugin (`LICENSE`, `NOTICE.md`, README y paneles), junto a Arancha Ruiz Bachs / Innero (método RADAR) y Alfonso Sainz de Baranda / Growth4U (pipeline, MIT).
- Informe: el plugin usa el informe de Innero Impacto de quien lo instala (`datos/05-fuentes/`). Si no hay, usa `defecto/informe-innero-impacto.md` (por ahora, el del autor) y las skills avisan. Nueva sección Informe en el sitio de configuración y `configurar_informe.py`.
- Diseño en carpeta aparte: `diseno/` (diseno.json, fuentes, imagenes), editable a mano; `aplicar_diseno.py` regenera los paneles; los carruseles leen la misma carpeta. Se sustituye `assets/`. Copia del diseño de Innero en `defecto/diseno-innero/`.
- Diseño desde una URL: `disenar_desde_url.py` y sección Diseño del sitio de configuración (`servidor_config.py`, solo en 127.0.0.1). Descarga segura (`radar_web.py`: solo sitios públicos, SSRF, límites, sin ejecutar nada), valida colores, tipografías e imágenes, y guarda la copia anterior.
- Imágenes e iconos de Innero restaurados en la cabecera (sin el certificado personal ni el paquete de fotos con rostros). Falta confirmar el permiso de redistribución con Innero.
- Se mantienen las correcciones de seguridad de v6.

## v7 · 2026-12-01 (protección de datos)
- El plugin ya no contiene datos personales ni de identidad. Solo quedan los créditos de quienes crearon el método (Innero Impacto) y el pipeline (linkedin-pipeline).
- `datos/` y las `references/` de las skills pasan a ser la plantilla vacía (`[por completar]`) o datos de prueba claramente marcados. Se quitan el informe de Innero, la identidad, el perfil de voz, los logros, los pendientes, los sectores y los borradores anteriores.
- Se elimina el certificado (PDF y PNG) y su sección del panel; se quita la imagen con un rostro de la cabecera de `panel-radar.html`.
- `panel-radar.html` y `panel-linkedin.html` muestran datos de prueba (radar, claves, frenos, acciones, pendientes). Se editan desde el propio panel o desde `datos/`.
- Las skills hablan de «la persona usuaria»; no llevan nombre, empleador ni rasgos de nadie. `radar-actualizar` ya no da por aprobado un md solo porque lo haya generado el panel: pide confirmación en la conversación.
- Nombre configurable: se mantiene (Ajustes del panel y `datos/00-ajustes/ajustes.md`). El nombre por defecto es «Prueba».
- Se mantienen las correcciones de seguridad de v6.
- Se elimina `docs/guia-valen.md`.

## v5 · 2026-12-01
- Pipeline de LinkedIn completo, adaptado de **linkedin-pipeline** (Alfonso Sainz de Baranda, Growth4U, MIT) a ChatGPT, con su estructura, su lógica y sus recomendaciones: batch diario de 25 noticias (5 sectores x 5), curaduría por número, clasificación en 7 tipos, resumen del artículo con enlace, investigación de posiciones del mercado, 4 preguntas por noticia, post de 800 a 1500 caracteres, carrusel de 9 slides, aprobación explícita y publicación en Metricool.
- Nuevas skills `radar-linkedin-curador` y `radar-linkedin-redactor`; `radar-linkedin` pasa a coordinar las etapas.
- Nuevos scripts en `pipeline/scripts/` (Python estándar y Pillow, sin Playwright ni Cowork): generador de carruseles con el diseño de Innero, publicador a Metricool y constructor del panel.
- Nuevas tareas programadas en `pipeline/scheduled-tasks/` (batch 07:08 y publicador 08:00) como prompts para ChatGPT, y `pipeline/config/.env.example` para las credenciales (nunca en el chat).
- `panel-linkedin.html` rehecho con Pool (sectores dinámicos, "Elegir", "Copiar selección") y Calendario de 7 días, con modal de borrador (aprobar, publicar, fecha y hora) y guardado directo en la carpeta del plugin.
- Diseño y activos de Innero: logotipo, iconos e imágenes oficiales de innero.pro, y tipografías Outfit y Manrope en `assets/`.
- `panel-radar.html` (sitio local principal) actualizado: nueva sección del pipeline, créditos y Ajustes.
- El nombre del asistente es "Radar" + el nombre de pila de quien aporta el informe (por ejemplo, Radar Prueba) y se cambia desde Ajustes en el sitio local; se guarda en `datos/00-ajustes/ajustes.md`.
- `NOTICE.md` con los créditos; `LICENSE` añade el copyright de Alfonso Sainz de Baranda; `docs/guia-chatgpt.md` con la instalación.


## v4 · 2026-12-01
- Nueva skill `radar-linkedin`: pipeline completo de LinkedIn (radar de 3 noticias al día, borrador con tu voz, revisión, publicación manual o por Metricool, registro y aprendizaje). Dos aprobaciones obligatorias: la noticia y el borrador.
- Nuevo `panel-linkedin.html` con el sistema de diseño de Innero: aprobar/rechazar noticias, revisar borradores, calendario editorial y guardado directo en `datos/06-linkedin/borradores.md` (Chrome/Edge), con descarga y copia como alternativa.
- Nueva carpeta `datos/06-linkedin/`: pipeline, criterios de noticias, calendario editorial, cola de borradores y registro.
- Estructura lista para GitHub: README público, BOOTSTRAP_PROMPT.md, LICENSE (MIT), CHANGELOG, .gitignore que excluye lo personal, `docs/` con las guías y `plantilla/` para que cualquier persona con su informe de Innero Impacto monte su versión.
- `panel-radar.html` enlaza al nuevo panel de LinkedIn.
- Todo lo de v3 se conserva: las tres skills, los cinco bloques de datos y el panel de voz.

## v3 · 2026-11-28
- Panel con campos editables («Tu voz, en tus palabras») que escribe en los md con confirmación.
- Carpeta `datos/` ordenada en 01-identidad a 05-fuentes; skills apuntando a las rutas nuevas.
- Cobertura completa del post «I am just a text file»: rechazos con etiquetas de fuerza, entrevista de 100 preguntas, voice profile de 7 secciones.

## v2 · 2026-11-27
- Rediseño con la marca Innero (Outfit + Manrope, verdes, grafismo del informe) y certificado.
- Método RADAR explicado en el panel.

## v1 · 2026-11-27
- Primera versión: identidad profesional sintética como plugin con tres skills (ips-espejo, ips-consejero, ips-actualizar) y el informe de Innero Impacto como ancla.

## v6 (auditoría de seguridad)
- Panel de LinkedIn: los datos (noticias, borradores, configuración) se incrustan con JSON escapado (`<`, `>`, `&`), cerrando una inyección de script vía `</script>` en noticias de la web. El nombre de pila se sanea y se inserta como literal JS seguro.
- Paneles: política CSP (sin red saliente, sin recursos externos), `referrer` desactivado, enlaces de noticias solo http/https, colores validados, `innerHTML` escapado.
- Borradores: `id` (`d-...`), fecha y hora se validan; el id debe coincidir con el nombre del fichero. Evita rutas arbitrarias al guardar PDF/JSON.
- Publicación: `publish_due_drafts.py` solo simula salvo `--confirm-publish`; la tarea programada ya no publica, solo simula y avisa.
- Metricool: sin redirecciones, errores sin cabeceras, aviso si `.env` es legible por otros, ya no lee `.env` del directorio actual.
- `find_root` ya no recorre todo `/mnt/data`.
- `panel-linkedin.panel.js` pasa a `.js.txt`: Gmail bloquea `.js` incluso dentro de un zip.
- Permisos de ficheros normalizados (sin bit ejecutable); `pipeline/requirements.txt` con versiones mínimas.
