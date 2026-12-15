"""Pulizia della cache delle immagini (anteprime e copie JPEG degli scatti, immagini per il telefono, codici QR).

Ogni scatto lascia in cache un'anteprima e una copia a piena risoluzione, circa 2 MB: senza pulizia la cartella
cresceva per sempre (35 GB in due mesi e mezzo, dicembre 2026). Sono tutte copie che si rifanno quando servono: qui si
tengono le più recenti fino a LIMIT_BYTES e si cancellano le altre, partendo da quelle non usate da più tempo. Chi
riusa un file della cache lo «tocca» (touch), così le immagini guardate di recente restano.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

LIMIT_BYTES = 2 * 1024 ** 3    # circa 1000 immagini: più pile intere da rivedere nel visualizzatore
KEEP_RECENT_S = 15 * 60        # file appena creati o usati: possono servire alla pagina proprio adesso
INTERVAL_S = 10 * 60


def touch(path: Path) -> None:
    """Segna un file della cache come appena usato."""
    try:
        os.utime(path)
    except OSError:
        pass


def prune(folder: Path, limit: int = LIMIT_BYTES) -> tuple[int, int]:
    """Cancella i file meno usati di recente finché la cartella sta sotto `limit` byte. Solo i file al primo
    livello; le cartelle (es. af-track dell'autofocus) restano. Restituisce (file cancellati, byte liberati)."""
    files = []
    try:
        with os.scandir(folder) as it:
            for e in it:
                try:
                    if e.is_file(follow_symlinks=False):
                        st = e.stat(follow_symlinks=False)
                        files.append((st.st_mtime, st.st_size, e.path))
                except OSError:
                    continue
    except OSError:
        return 0, 0
    total = sum(f[1] for f in files)
    removed = freed = 0
    now = time.time()
    for mtime, size, path in sorted(files):          # dal meno recente
        if total <= limit or now - mtime < KEEP_RECENT_S:
            break
        try:
            os.unlink(path)
        except OSError:
            continue
        total -= size
        removed += 1
        freed += size
    return removed, freed
