#!/usr/bin/env python3
"""
comprobar_version.py - Comprueba que todo el repo usa la misma version.

La fuente unica es .claude-plugin/plugin.json (campo "version", MAYOR.MENOR.PARCHE).
Comprueba: .codex-plugin/plugin.json (version e iconos), la primera entrada del CHANGELOG, sitio/configuracion.html y que ningun fichero de
texto lleve otro numero escrito a mano en frases de version ("radar-Innero X.Y.Z", "version X.Y.Z").

Uso: python3 comprobar_version.py [--fijar]
  --fijar  reescribe sitio/configuracion.html con la version del manifiesto.
Sale con codigo 1 si hay incoherencias.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
NUM = r"\d+\.\d+\.\d+"
PATRON = re.compile(r"(radar-Innero[ -]|[Vv]ersi[oó]n(?: del plugin)?:? )(" + NUM + ")")


def main():
    fijar = "--fijar" in sys.argv[1:]
    v = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    if not re.fullmatch(NUM, v):
        print(f"Version del manifiesto no valida: {v}")
        return 1
    errores = []
    cx = ROOT / ".codex-plugin" / "plugin.json"
    if cx.exists():
        d = json.loads(cx.read_text(encoding="utf-8"))
        if d.get("version") != v:
            if fijar:
                d["version"] = v
                cx.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                print(f".codex-plugin/plugin.json: corregido a {v}")
            else:
                errores.append(f".codex-plugin/plugin.json: {d.get('version')} y manifiesto {v}")
        iconos = [d.get("interface", {}).get(k) for k in ("composerIcon", "logo")]
        iconos.append(json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("icon"))
        for ic in filter(None, iconos):
            f = ROOT / ic
            if not f.exists():
                errores.append(f"icono que no existe: {ic}")
                continue
            try:
                from PIL import Image
                w, h = Image.open(f).size
                if w != h or w < 48:
                    errores.append(f"icono {ic}: {w}x{h} (debe ser cuadrado y de 48 px o mas)")
            except ImportError:
                pass
    m = re.search(r"^## (" + NUM + ")", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M)
    if not m or m.group(1) != v:
        errores.append(f"CHANGELOG.md: primera entrada {m.group(1) if m else '?'} y manifiesto {v}")
    for p in ("sitio/configuracion.html",):
        f = ROOT / p
        t = f.read_text(encoding="utf-8")
        malas = [x for x in PATRON.findall(t) if x[1] != v]
        if malas and fijar:
            f.write_text(PATRON.sub(lambda k: k.group(1) + v, t), encoding="utf-8")
            print(f"{p}: corregido a {v}")
        elif malas:
            errores.append(f"{p}: {sorted({x[1] for x in malas})} y manifiesto {v}")
    for f in ROOT.rglob("*"):
        if not f.is_file() or ".git" in f.parts or f.suffix.lower() not in (".md", ".html", ".py", ".json", ".txt"):
            continue
        if f.name == "CHANGELOG.md":
            continue
        for x in PATRON.findall(f.read_text(encoding="utf-8", errors="ignore")):
            if x[1] != v:
                errores.append(f"{f.relative_to(ROOT)}: {x[1]} y manifiesto {v}")
    if errores:
        print("INCOHERENCIAS:\n- " + "\n- ".join(sorted(set(errores))))
        return 1
    print(f"OK: todo coincide con la version {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
