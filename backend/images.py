"""Conversione delle immagini per la pagina e per il telefono.

macOS: `sips`, che apre anche i RAW e i TIFF. Linux: Pillow per JPEG, PNG e TIFF; i RAW li sviluppa
`fs-rawstat --render` (LibRaw): l'anteprima JPEG incorporata quando è grande abbastanza, altrimenti il RAW
sviluppato con la luminosità di quell'anteprima, perché l'Ispettore mostri la stessa esposizione della fotocamera.
"""
from __future__ import annotations

import asyncio
import tempfile
from pathlib import Path

from . import rawstat
from .paths import IS_MAC

PIL_FORMATS = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".tif", ".tiff", ".bmp")


async def size(path: Path) -> tuple[int, int]:
    """Larghezza e altezza in pixel, (0, 0) se il file non si legge."""
    if IS_MAC:
        proc = await asyncio.create_subprocess_exec("sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path),
                                                    stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
        out, _ = await proc.communicate()
        vals = [int(line.split(":")[1]) for line in out.decode().splitlines() if "pixel" in line]
        return (vals[0], vals[1]) if len(vals) == 2 else (0, 0)
    return await asyncio.to_thread(_pil_size, path)


async def to_jpeg(src: Path, dst: Path, quality: int, max_px: int | None = None) -> bool:
    """Converte src in JPEG, ridotto a max_px sul lato lungo (None = dimensioni originali; non ingrandisce mai)."""
    if IS_MAC:
        args = ["sips", "-s", "format", "jpeg", "-s", "formatOptions", str(quality)]
        if max_px and max(await size(src)) > max_px:      # sips -Z ingrandirebbe le immagini piccole
            args += ["-Z", str(max_px)]
        proc = await asyncio.create_subprocess_exec(*args, str(src), "--out", str(dst),
                                                    stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
        await proc.wait()
        return proc.returncode == 0 and dst.exists()
    if src.suffix.lower() in PIL_FORMATS:
        return await asyncio.to_thread(_pil_jpeg, src, dst, quality, max_px)
    with tempfile.TemporaryDirectory(prefix="focusstack-") as tmp:
        out = Path(tmp) / "render"
        if not await rawstat.render(src, out, max_px):
            return False
        return await asyncio.to_thread(_pil_jpeg, out, dst, quality, max_px)


def _pil_size(path: Path) -> tuple[int, int]:
    from PIL import Image
    try:
        with Image.open(path) as im:
            return im.size
    except Exception:  # noqa: BLE001 - file incompleto o formato non riconosciuto (RAW)
        return 0, 0


def _pil_jpeg(src: Path, dst: Path, quality: int, max_px: int | None) -> bool:
    from PIL import Image, ImageOps
    try:
        with Image.open(src) as im:
            if max_px:
                im.draft("RGB", (max_px, max_px))     # JPEG: decodifica già ridotta, molto più veloce
            im = ImageOps.exif_transpose(im)
            if im.mode.startswith("I"):               # 16 bit in grigio: convert("RGB") taglierebbe a 255
                im = im.point(lambda v: v / 257).convert("L")
            im = im.convert("RGB")
            if max_px and max(im.size) > max_px:
                im.thumbnail((max_px, max_px), Image.Resampling.LANCZOS)
            im.save(dst, "JPEG", quality=quality)
        return True
    except Exception:  # noqa: BLE001
        dst.unlink(missing_ok=True)
        return False
