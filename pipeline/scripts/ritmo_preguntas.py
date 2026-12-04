#!/usr/bin/env python3
"""
ritmo_preguntas.py - Recordatorio para que el asistente pregunte a la persona al menos cada 10 minutos.

Lo ejecuta Claude Code como hook (UserPromptSubmit y PostToolUse). Solo actúa si en esta sesión se ha usado una skill de
radar-Innero en las últimas 3 horas: en otras conversaciones no hace nada. Guarda solo tres marcas de tiempo
(sin texto de la conversación) en una carpeta temporal del usuario. Siempre sale con código 0 y nunca bloquea nada.
"""
import json
import os
import sys
import tempfile
import time
from pathlib import Path

MAX_SIN_PREGUNTAR = 10 * 60   # segundos
ENTRE_AVISOS = 5 * 60
ACTIVO_HORAS = 3 * 3600


def estado_ruta():
    base = os.environ.get("CLAUDE_PLUGIN_DATA") or tempfile.gettempdir()
    return Path(base) / "radar-innero-ritmo.json"


def leer(p):
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        return {k: float(d.get(k, 0)) for k in ("activo", "pregunta", "aviso", "instalando")} if isinstance(d, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def escribir(p, d):
    try:
        if p.is_symlink():  # en una carpeta compartida, nunca escribir a través de un enlace ajeno
            return
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({k: d.get(k, 0) for k in ("activo", "pregunta", "aviso", "instalando")}), encoding="utf-8")
    except OSError:
        pass


def decidir(evento, entrada, d, ahora):
    """Devuelve (estado nuevo, texto de aviso o None). Función pura, para poder probarla."""
    nombre = str(entrada.get("tool_name", ""))
    uso = json.dumps(entrada.get("tool_input", ""), ensure_ascii=False).lower() if nombre == "Skill" else ""
    if nombre == "AskUserQuestion":
        d["pregunta"] = ahora
        d["aviso"] = 0
        return d, None
    if nombre == "Skill" and "radar" in uso:
        if ahora - d.get("activo", 0) > ACTIVO_HORAS:
            d["pregunta"] = ahora
        d["activo"] = ahora
        return d, None
    if ahora - d.get("activo", 0) > ACTIVO_HORAS or ahora < d.get("instalando", 0):  # no avisa durante una instalación
        return d, None
    if ahora - d.get("pregunta", 0) > MAX_SIN_PREGUNTAR and ahora - d.get("aviso", 0) > ENTRE_AVISOS:
        d["aviso"] = ahora
        return d, ("Radar: más de 10 minutos sin preguntar. Al cerrar este paso, usa AskUserQuestion: qué llevas hecho y qué quiere después.")
    return d, None


def main():
    evento = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        entrada = json.loads(sys.stdin.read() or "{}")
        if not isinstance(entrada, dict):
            entrada = {}
    except ValueError:
        entrada = {}
    p = estado_ruta()
    d, aviso = decidir(evento, entrada, leer(p), time.time())
    escribir(p, d)
    if aviso and evento in ("UserPromptSubmit", "PostToolUse"):
        print(json.dumps({"hookSpecificOutput": {"hookEventName": evento, "additionalContext": aviso}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # noqa: BLE001  un hook de ayuda nunca debe romper la sesión
        sys.exit(0)
