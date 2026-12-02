#!/usr/bin/env python3
"""
convertir_informe.py - Convierte el informe de la persona (PDF, Word .docx, Markdown o texto) a Markdown.

Lo usa el sitio de configuración cuando eliges el archivo de tu informe. Solo biblioteca estándar, sin red
y sin ejecutar nada del archivo. Límites: 6 MB de archivo, 40 MB descomprimidos, 400 000 caracteres de texto.
Un PDF que es solo una imagen (escaneado) no se puede leer: se dice con claridad.

Uso: python3 convertir_informe.py informe.pdf > informe.md
"""
import base64
import io
import re
import statistics
import sys
import zipfile
import zlib
import xml.etree.ElementTree as ET

MAX_ARCHIVO = 6_000_000
MAX_DESCOMPRIMIDO = 40_000_000
MAX_TEXTO = 400_000
EXT = (".pdf", ".docx", ".md", ".markdown", ".txt")


class ConversionError(ValueError):
    pass


# ---------------------------------------------------------------- utilidades
def _limpia(t):
    t = t.replace("\r\n", "\n").replace("\r", "\n").replace("\x00", "")
    t = re.sub(r"[\x01-\x08\x0b\x0c\x0e-\x1f\x7f]", "", t)
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def _decodifica(b):
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            continue
    return b.decode("latin-1")


# ---------------------------------------------------------------- Word
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _texto_parrafo(p):
    out = []
    for e in p.iter():
        if e.tag == W + "t" and e.text:
            out.append(e.text)
        elif e.tag in (W + "tab",):
            out.append(" ")
        elif e.tag in (W + "br", W + "cr"):
            out.append("\n")
    return "".join(out).strip()


def desde_docx(b):
    try:
        z = zipfile.ZipFile(io.BytesIO(b))
    except zipfile.BadZipFile:
        raise ConversionError("Ese archivo no es un documento de Word válido.")
    if sum(i.file_size for i in z.infolist()) > MAX_DESCOMPRIMIDO:
        raise ConversionError("El documento es demasiado grande.")
    try:
        xml = z.read("word/document.xml")
    except KeyError:
        raise ConversionError("Ese archivo no es un documento de Word válido.")
    if b"<!DOCTYPE" in xml[:2000].upper() or b"<!ENTITY" in xml.upper():
        raise ConversionError("El documento tiene un formato no admitido.")
    try:
        raiz = ET.fromstring(xml)
    except ET.ParseError:
        raise ConversionError("No he podido leer el documento de Word.")
    cuerpo = raiz.find(W + "body")
    if cuerpo is None:
        raise ConversionError("El documento de Word está vacío.")
    L = []

    def parrafo(p):
        t = _texto_parrafo(p)
        if not t:
            return ""
        ppr = p.find(W + "pPr")
        estilo = ""
        lista = False
        if ppr is not None:
            ps = ppr.find(W + "pStyle")
            if ps is not None:
                estilo = (ps.get(W + "val") or "").lower()
            lista = ppr.find(W + "numPr") is not None
        m = re.match(r"(?:heading|titulo|título|ttulo)\s*(\d)", estilo)
        if estilo == "title":
            return "# " + t
        if m:
            return "#" * min(6, max(1, int(m.group(1)))) + " " + t
        if lista or "list" in estilo:
            return "- " + t
        return t

    for hijo in cuerpo:
        if hijo.tag == W + "p":
            s = parrafo(hijo)
            if s:
                L.append(s)
                if not s.startswith("- "):
                    L.append("")
        elif hijo.tag == W + "tbl":
            filas = []
            for tr in hijo.iter(W + "tr"):
                celdas = [" ".join(_texto_parrafo(p) for p in tc.iter(W + "p")).strip() for tc in tr.findall(W + "tc")]
                filas.append("| " + " | ".join(c.replace("|", "/") for c in celdas) + " |")
            if filas:
                n = filas[0].count("|") - 1
                filas.insert(1, "|" + " --- |" * max(1, n))
                L += filas + [""]
    return "\n".join(L)


# ---------------------------------------------------------------- PDF (lector mínimo)
def _inflar(b, tope=20_000_000):
    d = zlib.decompressobj()
    try:
        return d.decompress(b, tope)
    except zlib.error:
        return None


def _balanceado(t, ini):
    """Texto entre << y >> que empieza en ini (donde hay '<<')."""
    nivel, i = 0, ini
    while i < len(t) - 1:
        if t[i:i + 2] == b"<<":
            nivel += 1
            i += 2
        elif t[i:i + 2] == b">>":
            nivel -= 1
            i += 2
            if nivel == 0:
                return t[ini:i]
        else:
            i += 1
    return t[ini:]


class _Pdf:
    def __init__(self, datos):
        self.obj = {}
        self.total = 0
        self._leer(datos)

    def _leer(self, datos):
        for m in re.finditer(rb"(\d{1,7})\s+\d{1,5}\s+obj\b(.*?)endobj", datos, re.S):
            num = int(m.group(1))
            cuerpo = m.group(2)
            i = cuerpo.find(b"stream")
            if i < 0:
                self.obj[num] = (cuerpo, None)
                continue
            dic, flujo = cuerpo[:i], cuerpo[i + 6:]
            flujo = flujo[2:] if flujo.startswith(b"\r\n") else flujo[1:] if flujo[:1] in (b"\n", b"\r") else flujo
            j = flujo.rfind(b"endstream")
            if j >= 0:
                flujo = flujo[:j]
            flujo = self._filtros(dic, flujo)
            self.total += len(flujo or b"")
            if self.total > MAX_DESCOMPRIMIDO:
                raise ConversionError("El PDF es demasiado grande.")
            self.obj[num] = (dic, flujo)
            if b"/ObjStm" in dic and flujo:
                self._objstm(dic, flujo)

    @staticmethod
    def _filtros(dic, flujo):
        m = re.search(rb"/Filter\s*(\[[^\]]*\]|/\w+)", dic)
        nombres = re.findall(rb"/(\w+)", m.group(1)) if m else []
        for f in nombres:
            if f in (b"FlateDecode", b"Fl"):
                flujo = _inflar(flujo)
            elif f in (b"ASCII85Decode", b"A85"):
                try:
                    s = flujo.strip()
                    flujo = base64.a85decode(s[:-2] if s.endswith(b"~>") else s)
                except ValueError:
                    flujo = None
            elif f in (b"ASCIIHexDecode", b"AHx"):
                try:
                    flujo = bytes.fromhex(re.sub(rb"[^0-9A-Fa-f]", b"", flujo.split(b">")[0]).decode())
                except ValueError:
                    flujo = None
            else:
                return b""  # DCT (imágenes), LZW y otros: no llevan texto
            if flujo is None:
                return b""
        return flujo

    def _objstm(self, dic, flujo):
        n = re.search(rb"/N\s+(\d+)", dic)
        f = re.search(rb"/First\s+(\d+)", dic)
        if not n or not f:
            return
        n, f = int(n.group(1)), int(f.group(1))
        pares = re.findall(rb"(\d+)\s+(\d+)", flujo[:f])[:n]
        for k, (num, off) in enumerate(pares):
            ini = f + int(off)
            fin = f + int(pares[k + 1][1]) if k + 1 < len(pares) else len(flujo)
            self.obj.setdefault(int(num), (flujo[ini:fin], None))

    def dic(self, num):
        return self.obj.get(num, (b"", None))[0]

    def flujo(self, num):
        return self.obj.get(num, (b"", None))[1] or b""

    def ref(self, dic, clave):
        m = re.search(clave + rb"\s+(\d+)\s+\d+\s+R", dic)
        return int(m.group(1)) if m else None

    def sub(self, dic, clave):
        """Diccionario que hay tras `clave`: en línea o por referencia."""
        m = re.search(clave + rb"\s*", dic)
        if not m:
            return b""
        i = m.end()
        if dic[i:i + 2] == b"<<":
            return _balanceado(dic, i)
        r = re.match(rb"(\d+)\s+\d+\s+R", dic[i:])
        return self.dic(int(r.group(1))) if r else b""


def _cmap(flujo):
    mapa, bytes_codigo = {}, 1
    cs = re.search(rb"begincodespacerange\s*<([0-9A-Fa-f]+)>", flujo)
    if cs:
        bytes_codigo = max(1, len(cs.group(1)) // 2)

    def u(h):
        try:
            return bytes.fromhex(h.decode()).decode("utf-16-be", "ignore")
        except ValueError:
            return ""
    for bloque in re.findall(rb"beginbfchar(.*?)endbfchar", flujo, re.S):
        for a, b in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", bloque):
            mapa[int(a, 16)] = u(b)
    for bloque in re.findall(rb"beginbfrange(.*?)endbfrange", flujo, re.S):
        for a, b, c in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*(<[0-9A-Fa-f]+>|\[[^\]]*\])", bloque):
            ini, fin = int(a, 16), int(b, 16)
            if fin - ini > 70000:
                continue
            if c.startswith(b"["):
                for k, h in enumerate(re.findall(rb"<([0-9A-Fa-f]+)>", c)):
                    mapa[ini + k] = u(h)
            else:
                base = u(c[1:-1])
                if base:
                    for k in range(fin - ini + 1):
                        mapa[ini + k] = base[:-1] + chr(ord(base[-1]) + k)
    return mapa, bytes_codigo


_TOK = re.compile(
    rb"\s*(?:(\((?:\\.|[^\\()]|\((?:\\.|[^\\()])*\))*\))|<([0-9A-Fa-f\s]*)>|(\[)|(\])|/([^\s/\[\]()<>]*)|([-+]?\d*\.?\d+)|([A-Za-z'\"*]+))", re.S)
_ESC = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f", b"(": b"(", b")": b")", b"\\": b"\\"}


def _cadena(s):
    s = s[1:-1]
    out = bytearray()
    i = 0
    while i < len(s):
        c = s[i:i + 1]
        if c == b"\\" and i + 1 < len(s):
            n = s[i + 1:i + 2]
            if n in _ESC:
                out += _ESC[n]
                i += 2
            elif n.isdigit():
                o = re.match(rb"[0-7]{1,3}", s[i + 1:])
                out.append(int(o.group(0), 8) & 255)
                i += 1 + len(o.group(0))
            else:
                i += 2
        else:
            out += c
            i += 1
    return bytes(out)


def _decodifica_fuente(b, fuente):
    if fuente and fuente["mapa"]:
        n, mapa = fuente["bytes"], fuente["mapa"]
        return "".join(mapa.get(int.from_bytes(b[i:i + n], "big"), "") for i in range(0, len(b), n))
    if fuente and fuente["bytes"] == 2:
        return ""
    return b.decode("cp1252", "replace")


def _lineas_pagina(pdf, contenido, fuentes):
    """Devuelve [(texto, tamaño, salto_antes)] de un flujo de contenido."""
    pila, fuente, tf, esc = [], None, 10.0, 1.0
    tam = 10.0
    y = x = 0.0
    ult_y, ult_x = None, 0.0
    lineas = []  # [texto, tamaño, y]
    for m in _TOK.finditer(contenido):
        cad, hexa, ab, ce, nombre, num, op = m.groups()
        if cad is not None and m.group(0).strip().startswith(b"("):
            pila.append(("s", _cadena(m.group(0).strip())))
            continue
        if hexa is not None:
            h = re.sub(rb"\s", b"", hexa)
            h += b"0" * (len(h) % 2)
            pila.append(("s", bytes.fromhex(h.decode())))
            continue
        if ab:
            pila.append(("[", None))
            continue
        if ce:
            arr = []
            while pila and pila[-1][0] != "[":
                arr.append(pila.pop())
            if pila:
                pila.pop()
            pila.append(("a", arr[::-1]))
            continue
        if nombre is not None:
            pila.append(("n", nombre.decode("latin-1")))
            continue
        if num is not None:
            try:
                pila.append(("d", float(num)))
            except ValueError:
                pass
            continue
        if op is None:
            continue
        op = op.decode()
        nums = [v for t, v in pila if t == "d"]
        if op == "Tf":
            nom = [v for t, v in pila if t == "n"]
            if nom:
                fuente = fuentes.get(nom[-1])
            if nums:
                tf = abs(nums[-1]) or tf
            tam = tf * esc
        elif op == "Td" or op == "TD":
            if len(nums) >= 2:
                x += nums[-2] * esc
                y += nums[-1] * esc
        elif op == "Tm":
            if len(nums) >= 6:
                x, y = nums[-2], nums[-1]
                esc = abs(nums[3]) if abs(nums[3]) > 0.01 else 1.0
                tam = tf * esc
        elif op == "T*":
            y -= tam * 1.2
        elif op == "BT":
            x = y = 0.0
            esc = 1.0
            tam = tf
        elif op in ("Tj", "'", '"', "TJ"):
            if op == "'" or op == '"':
                y -= tam * 1.2
            texto = ""
            if op == "TJ":
                for t, v in (pila[-1][1] if pila and pila[-1][0] == "a" else []):
                    if t == "s":
                        texto += _decodifica_fuente(v, fuente)
                    elif t == "d" and v < -220:
                        texto += " "
            else:
                for t, v in pila:
                    if t == "s":
                        texto += _decodifica_fuente(v, fuente)
            if texto:
                if lineas and ult_y is not None and abs(y - ult_y) < 0.6 and x >= ult_x:
                    lineas[-1][0] += texto  # los espacios ya vienen dentro del texto
                    lineas[-1][1] = max(lineas[-1][1], tam)
                else:
                    lineas.append([texto, tam, y, (ult_y - y) if ult_y is not None else 0.0])
                ult_y, ult_x = y, x
        pila = []
    return lineas


def desde_pdf(b):
    if not b.startswith(b"%PDF"):
        raise ConversionError("Ese archivo no es un PDF válido.")
    if b"/Encrypt" in b[-3000:] or b"/Encrypt" in b[:3000]:
        raise ConversionError("El PDF está protegido con contraseña. Quita la protección y vuelve a subirlo.")
    pdf = _Pdf(b)
    # tipografías
    fuentes_obj = {}
    for num, (dic, _) in pdf.obj.items():
        if re.search(rb"/Type\s*/Font\b", dic):
            tu = pdf.ref(dic, rb"/ToUnicode")
            mapa, nb = ({}, 1)
            if tu:
                mapa, nb = _cmap(pdf.flujo(tu))
            elif re.search(rb"/Subtype\s*/Type0", dic):
                nb = 2
            fuentes_obj[num] = {"mapa": mapa, "bytes": nb}
    # páginas en orden
    paginas = []
    raices = [n for n, (d, _) in pdf.obj.items() if re.search(rb"/Type\s*/Pages\b", d) and b"/Parent" not in d]

    def recorre(n, prof=0):
        d = pdf.dic(n)
        if prof > 20:
            return
        if re.search(rb"/Type\s*/Page\b", d):
            paginas.append(n)
            return
        k = re.search(rb"/Kids\s*\[(.*?)\]", d, re.S)
        if k:
            for r in re.findall(rb"(\d+)\s+\d+\s+R", k.group(1)):
                recorre(int(r), prof + 1)
    for r in raices[:1]:
        recorre(r)
    if not paginas:
        paginas = sorted(n for n, (d, _) in pdf.obj.items() if re.search(rb"/Type\s*/Page\b", d))
    todas = []
    for pn in paginas[:300]:
        d = pdf.dic(pn)
        res = pdf.sub(d, rb"/Resources")
        padre = pdf.ref(d, rb"/Parent")
        while not res and padre and padre in pdf.obj:
            pd = pdf.dic(padre)
            res = pdf.sub(pd, rb"/Resources")
            padre = pdf.ref(pd, rb"/Parent")
        fdic = pdf.sub(res, rb"/Font")
        fuentes = {}
        for nombre, r in re.findall(rb"/([^\s/\[\]()<>]+)\s+(\d+)\s+\d+\s+R", fdic):
            f = fuentes_obj.get(int(r))
            if f:
                fuentes[nombre.decode("latin-1")] = f
        cont = []
        c = re.search(rb"/Contents\s*(\[(.*?)\]|(\d+)\s+\d+\s+R)", d, re.S)
        if c:
            cont = [int(x) for x in re.findall(rb"(\d+)\s+\d+\s+R", c.group(1))]
        datos = b"\n".join(pdf.flujo(n) for n in cont)
        todas.append(_lineas_pagina(pdf, datos, fuentes))
    lineas = [l for p in todas for l in p]
    if not lineas:
        return ""
    tams = [round(l[1], 1) for l in lineas for _ in range(max(1, len(l[0]) // 20))]
    med = statistics.median(tams) if tams else 10
    out = []
    for p in todas:
        for t, tam, _y, gap in p:
            t = re.sub(r"[ \t]+", " ", t).strip()
            if not t:
                continue
            if gap > tam * 1.9:
                out.append("")
            if tam >= med * 1.55 and len(t) < 120:
                out.append("# " + t)
                out.append("")
            elif tam >= med * 1.2 and len(t) < 120:
                out.append("## " + t)
                out.append("")
            else:
                out.append(t)
        out.append("")
    return "\n".join(out)


# ---------------------------------------------------------------- entrada
def convertir(nombre, datos):
    """Devuelve el informe en Markdown. Lanza ConversionError con un mensaje para la persona."""
    nombre = str(nombre or "").lower()
    if not nombre.endswith(EXT):
        raise ConversionError("Formato no admitido. Sube un PDF, un documento de Word (.docx), Markdown o texto.")
    if not isinstance(datos, (bytes, bytearray)) or not datos:
        raise ConversionError("El archivo está vacío.")
    if len(datos) > MAX_ARCHIVO:
        raise ConversionError("El archivo es demasiado grande (máximo 6 MB).")
    datos = bytes(datos)
    if nombre.endswith(".pdf"):
        try:
            t = desde_pdf(datos)
        except ConversionError:
            raise
        except (RecursionError, MemoryError, ValueError, IndexError, KeyError, TypeError, OverflowError):
            raise ConversionError("No he podido leer ese PDF. Expórtalo a Word o a texto y vuelve a subirlo.")
        if len(re.findall(r"[A-Za-zÁÉÍÓÚáéíóúñÑ]{3,}", t)) < 25:
            raise ConversionError("No he podido leer texto en ese PDF (puede ser una imagen escaneada). "
                                  "Expórtalo a Word o a texto y vuelve a subirlo.")
    elif nombre.endswith(".docx"):
        try:
            t = desde_docx(datos)
        except ConversionError:
            raise
        except (RecursionError, MemoryError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError):
            raise ConversionError("No he podido leer ese documento de Word.")
    else:
        t = _decodifica(datos)
    t = _limpia(t)[:MAX_TEXTO]
    if len(t) < 200:
        raise ConversionError("El informe parece vacío o demasiado corto.")
    if not t.startswith("#"):
        t = "# Informe de Innero Impacto\n\n" + t
    return t + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Uso: python3 convertir_informe.py informe.pdf > informe.md")
    from pathlib import Path
    p = Path(sys.argv[1])
    try:
        print(convertir(p.name, p.read_bytes()), end="")
    except ConversionError as e:
        sys.exit(str(e))
