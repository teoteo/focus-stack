"""Livelli di un'immagine con fs-rawstat (tools/rawstat: LibRaw 0.22.3, la stessa di Focus Fusion).

I valori sono percentuali fra il nero e la saturazione del sensore (RAW, lineari) oppure, per JPEG/PNG,
stime linearizzate dalla curva sRGB ("linear": False). Vedi tools/rawstat/rawstat.cpp.
"""
from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

from .i18n import tr

APP_ROOT = Path(__file__).resolve().parent.parent
# nell'app compilata: Contents/Resources/app/bin; in sviluppo: build/rawstat (python3 tools/rawstat/build.py)
CANDIDATES = (APP_ROOT / "bin" / "fs-rawstat", APP_ROOT / "build" / "rawstat" / "fs-rawstat")


class RawStatError(Exception):
    pass


def tool_path() -> Path | None:
    return next((p for p in CANDIDATES if p.is_file() and os.access(p, os.X_OK)), None)


async def measure(path: str | Path, timeout_s: float = 60) -> dict:
    """Statistiche di un file (vedi rawstat.cpp). Solleva RawStatError se non si può misurare."""
    exe = tool_path()
    if exe is None:
        raise RawStatError(tr("Strumento di misura fs-rawstat mancante: python3 tools/rawstat/build.py"))
    proc = await asyncio.create_subprocess_exec(str(exe), str(path), stdout=asyncio.subprocess.PIPE,
                                                stderr=asyncio.subprocess.PIPE)
    try:
        out, _ = await asyncio.wait_for(proc.communicate(), timeout_s)
    except asyncio.TimeoutError as exc:
        proc.kill()
        raise RawStatError(tr("Misura troppo lenta: {name}", name=Path(path).name)) from exc
    try:
        data = json.loads(out.decode("utf-8", "replace").strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError) as exc:
        raise RawStatError(tr("Misura non riuscita: {name}", name=Path(path).name)) from exc
    if data.get("error"):
        raise RawStatError(tr("Misura non riuscita ({name}): {err}", name=Path(path).name, err=data["error"]))
    return data


async def render(src: str | Path, dst: str | Path, max_px: int | None = None, timeout_s: float = 90) -> bool:
    """Sviluppa un RAW in un PPM (fs-rawstat --render): serve dove il sistema non sa aprire i RAW (Linux)."""
    exe = tool_path()
    if exe is None:
        return False
    proc = await asyncio.create_subprocess_exec(str(exe), "--render", str(src), str(dst),
                                                *(["--max", str(max_px)] if max_px else []),
                                                stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
    try:
        await asyncio.wait_for(proc.wait(), timeout_s)
    except asyncio.TimeoutError:
        proc.kill()
        return False
    return proc.returncode == 0 and Path(dst).exists()


async def ptc(flats: list, darks: list, timeout_s: float = 120) -> dict:
    """Analisi del sensore da due flat e due dark con le stesse impostazioni (fs-rawstat --ptc, vedi rawstat.cpp):
    guadagno, rumore di lettura, pieno pozzetto, gamma dinamica."""
    exe = tool_path()
    if exe is None:
        raise RawStatError(tr("Strumento di misura fs-rawstat mancante: python3 tools/rawstat/build.py"))
    if len(flats) < 2 or len(darks) < 2:
        raise RawStatError(tr("Servono due flat e due dark"))
    proc = await asyncio.create_subprocess_exec(str(exe), "--ptc", *[str(f) for f in (*flats[:2], *darks[:2])],
                                                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    try:
        out, _ = await asyncio.wait_for(proc.communicate(), timeout_s)
    except asyncio.TimeoutError as exc:
        proc.kill()
        raise RawStatError(tr("Misura troppo lenta: {name}", name=Path(flats[0]).name)) from exc
    try:
        data = json.loads(out.decode("utf-8", "replace").strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError) as exc:
        raise RawStatError(tr("Misura non riuscita: {name}", name=Path(flats[0]).name)) from exc
    if data.get("error"):
        raise RawStatError(tr("Misura non riuscita ({name}): {err}", name=Path(flats[0]).name, err=data["error"]))
    return data


async def focus(path: str | Path, roi, source: str = "auto", timeout_s: float = 30) -> dict:
    """Nitidezza di un'area (frazioni x0, y0, x1, y1 dell'immagine vista): {"focus", "mean", "source", "roi_px",
    "image"}. source: auto (anteprima incorporata nei RAW, o il RAW a metà risoluzione se l'area è troppo piccola
    nell'anteprima), preview, raw. Vedi rawstat.cpp, focus_file."""
    exe = tool_path()
    if exe is None:
        raise RawStatError(tr("Strumento di misura fs-rawstat mancante: python3 tools/rawstat/build.py"))
    args = [str(exe), "--focus", *(f"{float(v):.6f}" for v in roi)]
    if source != "auto":
        args += ["--source", source]
    proc = await asyncio.create_subprocess_exec(*args, str(path), stdout=asyncio.subprocess.PIPE,
                                                stderr=asyncio.subprocess.PIPE)
    try:
        out, _ = await asyncio.wait_for(proc.communicate(), timeout_s)
    except asyncio.TimeoutError as exc:
        proc.kill()
        raise RawStatError(tr("Misura troppo lenta: {name}", name=Path(path).name)) from exc
    try:
        data = json.loads(out.decode("utf-8", "replace").strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError) as exc:
        raise RawStatError(tr("Misura non riuscita: {name}", name=Path(path).name)) from exc
    if data.get("error"):
        raise RawStatError(tr("Misura non riuscita ({name}): {err}", name=Path(path).name, err=data["error"]))
    return data


async def track(ref: str | Path, roi, path: str | Path, near=(0.0, 0.0), margin: float = 0.75,
                timeout_s: float = 30) -> dict:
    """Dove è finito in path il contenuto dell'area roi di ref (frazioni dell'immagine vista), cercando attorno a
    roi spostata di near: {"roi", "score" (correlazione −1…1), "flat" (area senza dettagli)}. Vedi rawstat.cpp, track."""
    exe = tool_path()
    if exe is None:
        raise RawStatError(tr("Strumento di misura fs-rawstat mancante: python3 tools/rawstat/build.py"))
    args = [str(exe), "--track", str(ref), *(f"{float(v):.6f}" for v in roi), str(path),
            "--near", f"{float(near[0]):.6f}", f"{float(near[1]):.6f}", "--margin", f"{float(margin):.3f}"]
    proc = await asyncio.create_subprocess_exec(*args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    try:
        out, _ = await asyncio.wait_for(proc.communicate(), timeout_s)
    except asyncio.TimeoutError as exc:
        proc.kill()
        raise RawStatError(tr("Misura troppo lenta: {name}", name=Path(path).name)) from exc
    try:
        data = json.loads(out.decode("utf-8", "replace").strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError) as exc:
        raise RawStatError(tr("Misura non riuscita: {name}", name=Path(path).name)) from exc
    if data.get("error"):
        raise RawStatError(tr("Misura non riuscita ({name}): {err}", name=Path(path).name, err=data["error"]))
    return data


RAW_EXT = (".nef", ".nrw", ".cr2", ".cr3", ".crw", ".arw", ".srf", ".sr2", ".raf", ".orf", ".rw2", ".dng",
           ".pef", ".srw", ".3fr", ".iiq", ".x3f", ".erf", ".mef", ".mos", ".kdc", ".rwl")


def pick_file(files: list[str]) -> str | None:
    """Il file da misurare: il RAW se c'è (dati lineari del sensore), altrimenti il primo."""
    return next((f for f in files if f.lower().endswith(RAW_EXT)), files[0] if files else None)


# misure per l'esposizione dei light: percentile del canale più chiaro (più alto = più severo con riflessi e
# punti chiari, ma il soggetto viene più scuro) o media (flat)
STATS = {"highlights": "p99_5", "p99_9": "p99_9", "p99_99": "p99_99", "mean": "mean"}
STAT_PERCENTILE = {"highlights": 99.5, "p99_9": 99.9, "p99_99": 99.99}


def level(stats: dict, stat: str) -> float:
    """Livello usato per l'esposizione: "mean" = media del canale più chiaro (flat), "highlights" = 99,5°
    percentile del canale più chiaro (light: le luci non devono bruciare), "p99_9" e "p99_99" = 99,9° e 99,99°
    (più severi: anche riflessi e punti chiari piccoli)."""
    key = STATS.get(stat, "mean")
    vals = [c.get(key) for c in (stats.get("channels") or {}).values() if c]
    if not vals:
        raise RawStatError(tr("Misura vuota"))
    if any(v is None for v in vals):
        raise RawStatError(tr("fs-rawstat è da aggiornare: python3 tools/rawstat/build.py"))
    return max(vals)


def saturation(stats: dict) -> dict:
    """Pixel saturi e massimo per canale ("burnt": pixel al livello di saturazione del sensore, che fs-rawstat
    trova dal picco in cima all'istogramma; "max_pct": il pixel più chiaro, in % fra nero e bianco)."""
    out: dict = {"channels": {}}
    total = pixels = 0
    for name, c in (stats.get("channels") or {}).items():
        if not c:
            continue
        n = c.get("pixels") or 0
        b = c.get("burnt")
        if b is None:   # fs-rawstat vecchio: solo la quota
            b = round((c.get("burnt_pct") or 0) * n / 100)
        out["channels"][name] = {"saturated_pixels": int(b), "saturated_pct": round(100 * b / n, 4) if n else 0,
                                 "max_pct": round(c.get("max") or 0, 2)}
        total += b
        pixels += n
    out["saturated_pixels"] = int(total)
    out["saturated_pct"] = round(100 * total / pixels, 4) if pixels else 0
    return out


def summary(stats: dict) -> dict:
    """Valori essenziali da salvare per ogni fotogramma."""
    ch = stats.get("channels") or {}
    out = {"mean_pct": {k: round(v["mean"], 3) for k, v in ch.items() if v},
           "p99_5_pct": round(level(stats, "highlights"), 3),
           "burnt_pct": (stats.get("all") or {}).get("burnt_pct"),
           "linear": stats.get("linear")}
    if stats.get("center_mean") is not None:
        out["center_mean_pct"] = round(stats["center_mean"], 3)
    return out
