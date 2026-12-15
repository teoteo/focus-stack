"""Integrazione con il sistema: aprire cartelle, scegliere una cartella, Cestino, suoni, programmi che occupano
la fotocamera.

Tutte le chiamate al sistema stanno qui (con power.py per lo stop, images.py per le immagini e paths.py per le
cartelle), così il resto del backend non dipende da macOS o da Linux.
- macOS: `open`, AppleScript, `afplay`. Nell'app per Mac la scelta della cartella la fa la finestra nativa
  (web/native.js → /api/output-root), quindi qui si arriva solo dal browser.
- Linux: xdg-open, zenity o kdialog, il Cestino della specifica freedesktop.org, pw-play o paplay.
"""
from __future__ import annotations

import asyncio
import os
import shutil
import subprocess
import time
from pathlib import Path
from urllib.parse import quote

from . import paths
from .i18n import tr
from .paths import IS_MAC


def _spawn(args: list[str]) -> None:
    subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     env=clean_env(), start_new_session=True)


def clean_env() -> dict[str, str]:
    """Ambiente per i programmi del sistema: senza le variabili che servono solo al Python incluso nell'app."""
    return {k: v for k, v in os.environ.items() if k not in ("PYTHONHOME", "PYTHONPATH", "LD_LIBRARY_PATH")}


def open_path(path: str | Path) -> None:
    """Apre una cartella (o un file) con il programma predefinito: il Finder su macOS."""
    if IS_MAC:
        _spawn(["open", str(path)])
    elif shutil.which("xdg-open"):
        _spawn(["xdg-open", str(path)])
    else:
        raise RuntimeError(tr("Impossibile aprire {path}", path=path))


def reveal(path: str | Path) -> None:
    """Mostra un file selezionato nella sua cartella. Su Linux non c'è un comando comune a tutti i gestori di file:
    si apre la cartella, e se non si può (nessun ambiente grafico) il file resta comunque salvato."""
    if IS_MAC:
        _spawn(["open", "-R", str(path)])
        return
    try:
        open_path(Path(path).parent)
    except RuntimeError:
        pass


async def choose_folder(start: Path, prompt: str) -> str | None:
    """Finestra "Scegli cartella" aperta dal server. Restituisce il percorso, o None se l'utente annulla."""
    if IS_MAC:
        # il percorso iniziale passa come argomento (argv), non dentro il testo dello script
        args = ["osascript",
                "-e", "on run argv",
                "-e", "tell current application to activate",
                "-e", "set f to choose folder with prompt (item 2 of argv) default location (POSIX file (item 1 of argv))",
                "-e", "return POSIX path of f",
                "-e", "end run",
                str(start), prompt]
    elif _is_kde() and shutil.which("kdialog"):
        args = ["kdialog", "--title", prompt, "--getexistingdirectory", str(start)]
    elif shutil.which("zenity"):
        args = ["zenity", "--file-selection", "--directory", f"--title={prompt}", f"--filename={start}/"]
    elif shutil.which("kdialog"):
        args = ["kdialog", "--title", prompt, "--getexistingdirectory", str(start)]
    else:
        raise RuntimeError(tr("Per scegliere la cartella serve il programma zenity o kdialog: installalo e riprova"))
    proc = await asyncio.create_subprocess_exec(*args, stdout=asyncio.subprocess.PIPE,
                                                stderr=asyncio.subprocess.PIPE, env=clean_env())
    out, err = await proc.communicate()
    if proc.returncode != 0:
        # Annulla: osascript dà l'errore -128, zenity e kdialog il codice 1 (sullo stderr possono esserci avvisi di GTK o Qt)
        if (b"-128" in err) if IS_MAC else (proc.returncode == 1 and b"cannot open display" not in err.lower()):
            return None
        raise RuntimeError(tr("Impossibile aprire la finestra di selezione: {err}", err=err.decode().strip()))
    return out.decode().strip().rstrip("/") or "/"


def _is_kde() -> bool:
    return "KDE" in os.environ.get("XDG_CURRENT_DESKTOP", "").upper()


# ---------------- Cestino ----------------
def move_to_trash(folder: Path) -> Path:
    """Sposta una cartella nel Cestino dell'utente e restituisce dov'è finita. RuntimeError se non si può."""
    return _trash_mac(folder) if IS_MAC else _trash_freedesktop(folder)


def _trash_mac(folder: Path) -> Path:
    trash = Path.home() / ".Trash"
    target = trash / folder.name
    n = 2
    while target.exists():
        target = trash / f"{folder.name} {n}"
        n += 1
    try:
        os.rename(folder, target)            # stesso disco: istantaneo
    except OSError:
        try:
            shutil.move(str(folder), str(target))
        except OSError:
            # Cestino non raggiungibile da qui (o altro disco): lo sposta il Finder
            r = subprocess.run(["osascript", "-e", f'tell application "Finder" to delete (POSIX file "{folder}" as alias)'],
                               capture_output=True, text=True)
            if r.returncode != 0:
                raise RuntimeError(tr("Impossibile spostare nel Cestino {name}: {err}", name=folder.name,
                                      err=r.stderr.strip())) from None
            target = trash / folder.name
    return target


def _trash_freedesktop(folder: Path) -> Path:
    """Specifica Trash di freedesktop.org: la cartella in files/ e un .trashinfo in info/, con cui il gestore di file
    la può ripristinare. Su un altro disco ci pensa `gio trash`, che usa il cestino di quel disco."""
    base = paths.data_home() / "Trash"
    files, info = base / "files", base / "info"
    try:
        files.mkdir(parents=True, exist_ok=True, mode=0o700)
        info.mkdir(parents=True, exist_ok=True, mode=0o700)
        name, n = folder.name, 2
        while True:
            try:   # creazione esclusiva del .trashinfo: prenota il nome, come chiede la specifica
                with open(info / f"{name}.trashinfo", "x", encoding="utf-8") as f:
                    f.write(f"[Trash Info]\nPath={quote(str(folder))}\nDeletionDate={time.strftime('%Y-%m-%dT%H:%M:%S')}\n")
            except FileExistsError:
                pass
            else:
                if not (files / name).exists():
                    break
                (info / f"{name}.trashinfo").unlink()
            name = f"{folder.name} {n}"
            n += 1
        try:
            os.rename(folder, files / name)
            return files / name
        except OSError:
            (info / f"{name}.trashinfo").unlink(missing_ok=True)
            raise
    except OSError as exc:
        err = str(exc)
        if shutil.which("gio"):
            r = subprocess.run(["gio", "trash", str(folder)], capture_output=True, text=True, env=clean_env())
            if r.returncode == 0:
                return base
            err = r.stderr.strip() or err
        raise RuntimeError(tr("Impossibile spostare nel Cestino {name}: {err}", name=folder.name, err=err)) from None


# ---------------- suoni ----------------
# suoni di sistema: uno chiaro se la sequenza è completata, uno grave se si è fermata per un errore
_MAC_SOUNDS = {True: "/System/Library/Sounds/Glass.aiff", False: "/System/Library/Sounds/Basso.aiff"}
_LINUX_SOUNDS = {True: "/usr/share/sounds/freedesktop/stereo/complete.oga",
                 False: "/usr/share/sounds/freedesktop/stereo/dialog-error.oga"}


def play_sound(ok: bool) -> bool:
    """Suona una volta e aspetta la fine (da chiamare in un thread). False se non si può suonare."""
    if IS_MAC:
        cmd: list[str] | None = ["afplay", _MAC_SOUNDS[ok]]
    else:
        player = next((p for p in ("pw-play", "paplay") if shutil.which(p)), None)
        cmd = [player, _LINUX_SOUNDS[ok]] if player and Path(_LINUX_SOUNDS[ok]).exists() else None
    if not cmd:
        return False
    try:
        return subprocess.run(cmd, timeout=10, check=False, env=clean_env(),
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


# ---------------- programmi che occupano la fotocamera ----------------
def free_camera() -> None:
    """Chiude i servizi del sistema che si prendono la fotocamera appena la si collega e la terrebbero occupata.
    macOS: i demoni di Foto e Acquisizione Immagine. Linux: GVFS, che la mostra come disco nel gestore di file.
    Il sistema li riavvia da solo quando servono; su Linux si toccano solo i processi dell'utente."""
    if IS_MAC:
        for name in ("ptpcamerad", "mscamerad-xpc", "PTPCamera"):
            subprocess.run(["killall", "-9", name], capture_output=True)
        return
    for name in ("gvfsd-gphoto2", "gvfs-gphoto2-volume-monitor"):
        try:
            subprocess.run(["pkill", "-u", str(os.getuid()), "-f", f"^([^ ]*/)?{name}( |$)"], capture_output=True,
                           timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            return
