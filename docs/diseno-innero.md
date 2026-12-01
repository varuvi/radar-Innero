# Sistema de diseño Innero (tokens por defecto)

Este es el diseño por defecto. El diseño activo vive en `diseno/` (ver `diseno/LEEME.md`) y se puede cambiar a mano o con la URL de un sitio público; este documento describe el de Innero.


Los paneles del plugin siguen la imagen de Innero tal como aparece en el informe de Innero Impacto.

## Tipografías

- **Outfit**: titulares, botones y etiquetas. Pesos 400-700.
- **Manrope**: texto corrido y campos. Pesos 400-700.
- Ambas van incrustadas en los paneles (@font-face en base64): funcionan sin internet. Los ficheros están en `diseno/fuentes/` (SIL OFL 1.1).

## Paleta

| Token | Valor | Uso |
|---|---|---|
| `--verde-fondo` | `#07170b` | cabeceras, fondos oscuros |
| `--verde-oscuro` | `#0e2b15` | botones principales, titulares |
| `--verde` | `#46c368` | acento, marca del radar, estados OK |
| `--verde-claro` | `#a1dfb3` | texto sobre fondo oscuro |
| `--verde-suave` | `#eaf6ee` | fondo de página |
| `--verde-borde` | `#cfe6d6` | bordes y separadores |
| `--verde-texto` | `#587a63` | texto secundario |
| `--verde-medio` | `#7ea88b` | bordes discontinuos |
| `--ambar` | `#ffab30` | estados "propuesto", avisos |

## Grafismo e iconos

- La marca es el **radar pentagonal**: pentágono de trazo verde con el pentágono interior relleno y un punto central (los cinco ejes del RADAR: Relevancia, Audiencias, Diferencial, Networking, Comunicación).
- Desde la v5 se usan el logotipo, los iconos y las imágenes oficiales de innero.pro (`diseno/imagenes/`: logo blanco, radar, id, certification, avatar y group; se quitan en v7 las fotos con rostros y los logos del pie). Son de Innero: ver `NOTICE.md`. Los iconos de trazo restantes (guardar, calendario, noticias) son SVG propios en `--verde`, 2px, esquinas redondeadas, y son sustituibles.
- Tarjetas blancas con borde `--verde-borde` y radio 14px sobre fondo `--verde-suave`.
- Estados con "pastillas": pendiente (borde verde), aprobada (verde), rechazada (rojo suave), propuesto (ámbar).

## Reglas

- Nada de sombras pesadas ni degradados llamativos: la marca es sobria y verde.
- Los textos van en español de España, tono cercano y sin grandilocuencia (la voz del dueño del RADAR).
