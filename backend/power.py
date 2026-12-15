"""Tiene sveglio il computer durante una pila o una serie di calibrazione.

Con le impostazioni di risparmio energia il sistema va in stop qualche minuto dopo l'ultimo tocco di tastiera o
trackpad, anche se un programma sta lavorando: l'USB viene sospesa, la fotocamera sparisce e la sequenza si ferma
(successo il 2026-11-17 allo scatto 102 di 191). Lo schermo può spegnersi, il sistema resta sveglio.
- macOS: `caffeinate -i -s`, la stessa richiesta di un lettore video; `-w <pid>` lo lega al server.
- Linux: `systemd-inhibit` su sleep e idle, attorno a un `tail --pid=<pid>` che finisce con il server.
In tutti e due i casi il blocco non sopravvive a Focus Stack nemmeno se il server si chiude male.

Chiudere il coperchio di un portatile senza monitor esterno lo manda comunque in stop: non si può evitare.
"""
from __future__ import annotations

import os
import shutil
import signal
import subprocess
import threading

from .desktop import clean_env
from .paths import IS_MAC

_lock = threading.Lock()
_holders = 0
_proc: subprocess.Popen | None = None


def _command() -> list[str]:
    pid = str(os.getpid())
    if IS_MAC:
        return ["/usr/bin/caffeinate", "-i", "-s", "-w", pid]
    return ["systemd-inhibit", "--what=sleep:idle", "--mode=block", "--who=Focus Stack", "--why=Focus stacking",
            "tail", f"--pid={pid}", "-f", "/dev/null"]


def hold() -> str:
    """Inizia a tenere sveglio il computer (conteggiato: ogni hold() vuole un release()). Restituisce "" o l'errore."""
    global _holders, _proc
    with _lock:
        _holders += 1
        if _proc is not None and _proc.poll() is None:
            return ""
        _proc = None
        if not IS_MAC and not shutil.which("systemd-inhibit"):
            return "systemd-inhibit"
        try:
            proc = subprocess.Popen(_command(), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL if IS_MAC else subprocess.PIPE,
                                    env=clean_env(), start_new_session=not IS_MAC)
        except OSError as exc:
            return str(exc)
        if not IS_MAC:   # senza una sessione grafica polkit può rifiutare: systemd-inhibit esce subito con l'errore
            try:
                proc.wait(timeout=0.4)
                err = (proc.stderr.read() if proc.stderr else b"").decode("utf-8", "replace").strip()
                return err.splitlines()[-1] if err else "systemd-inhibit"
            except subprocess.TimeoutExpired:
                pass
        _proc = proc
        return ""


def release() -> None:
    """Chiude un hold(); il computer può tornare in stop quando nessuno lo tiene più sveglio."""
    global _holders, _proc
    with _lock:
        _holders = max(0, _holders - 1)
        if _holders or _proc is None:
            return
        proc, _proc = _proc, None
    try:
        _signal(proc, signal.SIGTERM)
        proc.wait(timeout=2)
    except (OSError, subprocess.TimeoutExpired):
        try:
            _signal(proc, signal.SIGKILL)
        except OSError:
            pass


def _signal(proc: subprocess.Popen, sig: int) -> None:
    if IS_MAC:
        proc.send_signal(sig)
    else:
        os.killpg(proc.pid, sig)   # systemd-inhibit e il suo tail: sono un gruppo a sé (start_new_session)


def holding() -> bool:
    return _proc is not None and _proc.poll() is None
