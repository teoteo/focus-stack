"""Cartelle di Focus Stack su ogni sistema: impostazioni, cache, registri e cartelle dell'utente.

macOS: ~/Library/… come sempre. Linux: le cartelle XDG (~/.config, ~/.cache, ~/.local/state) e, per Immagini e
Scaricati, quelle della lingua del sistema (~/.config/user-dirs.dirs), che possono chiamarsi «Immagini» o «Bilder».
Nessun import dal resto del backend: lo usano tutti, settings.py per primo.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

IS_MAC = sys.platform == "darwin"
IS_LINUX = sys.platform.startswith("linux")


def _xdg(var: str, default: str) -> Path:
    v = os.environ.get(var, "")
    return Path(v) if v.startswith("/") else Path.home() / default   # la specifica XDG vuole percorsi assoluti


def config_dir() -> Path:
    if IS_MAC:
        return Path.home() / "Library" / "Application Support" / "MyFocuserStack"
    return _xdg("XDG_CONFIG_HOME", ".config") / "focus-stack"


def cache_dir() -> Path:
    if IS_MAC:
        return Path.home() / "Library" / "Caches" / "MyFocuserStack"
    return _xdg("XDG_CACHE_HOME", ".cache") / "focus-stack"


def log_dir() -> Path:
    if IS_MAC:
        return Path.home() / "Library" / "Logs"
    return _xdg("XDG_STATE_HOME", ".local/state") / "focus-stack"


def data_home() -> Path:
    """Dati dell'utente su Linux (~/.local/share): qui stanno il Cestino e l'app installata dall'archivio."""
    return _xdg("XDG_DATA_HOME", ".local/share")


def user_dir(kind: str, default: str) -> Path:
    """Cartella dell'utente: kind "PICTURES" o "DOWNLOAD". Se non è definita o coincide con la home, ~/default."""
    home = Path.home()
    if not IS_MAC:
        try:
            text = (_xdg("XDG_CONFIG_HOME", ".config") / "user-dirs.dirs").read_text(encoding="utf-8")
        except OSError:
            text = ""
        m = re.search(rf'^\s*XDG_{kind}_DIR="(.+?)"\s*$', text, re.M)
        if m:
            p = Path(m.group(1).replace("$HOME", str(home)))
            if p.is_absolute() and p != home:
                return p
    return home / default


def downloads_dir() -> Path:
    """Dove salvare registro e tabelle: la cartella dei download, o la home se non c'è."""
    d = user_dir("DOWNLOAD", "Downloads")
    return d if d.is_dir() else Path.home()
