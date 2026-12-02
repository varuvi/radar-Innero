# Sistema de diseño

Esta carpeta es el diseño del plugin y está fuera del núcleo: se puede editar a mano o cambiar entera. Por defecto es el de Innero.

```
diseno/
├── diseno.json    paleta, tipografías y qué fichero es cada imagen; de dónde viene el diseño
├── fuentes/       .ttf .otf .woff .woff2
└── imagenes/      logo, hero, dial, hoja y cinco iconos (png, jpg, webp, gif; nunca svg)
```

## Editar a mano

1. Cambia un color en `diseno.json` (clave `colores`, formato `#rrggbb`), una tipografía (`tipografias` y `fuentes`) o sustituye un fichero de `imagenes/` por otro con el mismo nombre.
2. Ejecuta `python3 pipeline/scripts/aplicar_diseno.py`. Regenera el sitio (`sitio/` y `sitio-local/`) y `panel-linkedin.html`. Los carruseles (`render_carousel.py`) leen este diseño directamente.
3. Todo lo que se lee de `diseno.json` se valida: un color mal escrito o un fichero que falta vuelve al valor por defecto, no rompe nada.

Colores: `fondo_profundo` (cabeceras), `fondo` (secciones oscuras), `acento` (marca y estados OK), `claro` (texto sobre oscuro), `pagina` (fondo claro), `borde`, `texto_suave`, `aviso`, `tinta`.
Imágenes: `logo` (cabecera y pie), `hero` (cabecera del sitio), `dial` y `hoja` (fondos de sección), `icono_*` (pasos del pipeline).

## Cambiar de diseño con una dirección web

En el sitio de configuración (`python3 pipeline/scripts/servidor_config.py`), sección Diseño: pega la dirección de un sitio público. O por terminal: `python3 pipeline/scripts/disenar_desde_url.py https://ejemplo.com`. Toma colores, tipografía, tamaño y color del texto del sitio (nunca logotipos ni imágenes), guarda la copia anterior en `diseno-copias/` y regenera el sitio y el panel. `--defecto` vuelve al diseño de Innero.

Solo se toman colores, tipografías, tamaño y color del texto: nunca logotipos ni imágenes de otra web. Las tipografías pueden tener derechos. `diseno.json` guarda de dónde salen (`origen_url`, `aviso_derechos`).
