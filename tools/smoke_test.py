#!/usr/bin/env python3
"""Prova un'installazione di Focus Stack con i simulatori: avvio, pila, anteprime, calibrazione, Cestino, QR, uscita.

    python3 tools/smoke_test.py <comando di avvio…>        es. python3 tools/smoke_test.py /usr/bin/focus-stack

Usa una HOME temporanea e la porta 8797: non tocca impostazioni né hardware. Solo libreria standard, perché gira con il
Python del sistema nei container di prova (.github/workflows/linux.yml).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

PORT = 8797
BASE = f"http://localhost:{PORT}"


def get(path: str) -> tuple[bytes, str]:
    with urllib.request.urlopen(BASE + path, timeout=30) as r:
        return r.read(), r.headers.get("Content-Type", "")


def post(path: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(BASE + path, json.dumps(body or {}).encode(),
                                 {"X-FocusStack": "1", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as exc:
        raise AssertionError(f"{path}: {exc.code} {exc.read().decode('utf-8', 'replace')[:300]}") from exc


def state() -> dict:
    return json.loads(get("/api/state")[0])


def wait(what: str, cond, timeout: float = 90):
    end = time.time() + timeout
    while time.time() < end:
        v = cond()
        if v:
            return v
        time.sleep(0.3)
    raise AssertionError(f"tempo scaduto: {what}")


def check(name: str, ok: bool, info: object = "") -> None:
    print(("ok   " if ok else "KO   ") + name + (f"  ({info})" if info != "" else ""), flush=True)
    if not ok:
        raise AssertionError(name)


def scenario(home: Path, linux: bool) -> None:
    s = state()
    check("avvio", True, f"versione {s['app']['version']}")
    for page, kind in (("/", "html"), ("/viewer.html", "html"), ("/held.js", "javascript"), ("/guide/en.html", "html")):
        data, ctype = get(page)
        check(f"pagina {page}", kind in ctype and len(data) > 300, ctype)
    if linux:
        js = get("/lang.js")[0].decode()
        texts = json.loads(js.split("window.FS_STRINGS = ", 1)[1].rstrip().rstrip(";"))
        mac = [v for v in texts.values() if any(w in v for w in ("Finder", "macOS", " Mac"))]
        check("testi per Linux", '"linux"' in js and len(texts) > 10 and not mac, mac[:3] or f"{len(texts)} testi")
    check("cartella degli scatti", s["settings"]["output_root"].startswith(str(home)), s["settings"]["output_root"])

    post("/api/focuser/connect", {"simulate": True})
    post("/api/camera/connect", {"simulate": True})
    seq = dict(s["settings"]["sequence"])
    seq.update(start=1000, end=1300, step=100, settle_ms=50, post_shot_ms=50, session_name="prova", sound_on_end=False)
    post("/api/sequence/start", {**seq, "output_root": s["settings"]["output_root"]})
    st = wait("fine della pila", lambda: (q := state()["sequence"])["state"] in ("done", "error") and q)
    check("pila", st["state"] == "done" and st["shots"] == 4, st["message"])
    folder = Path(st["folder"])
    check("sequence.json", json.loads((folder / "sequence.json").read_text())["frames"][3]["position_steps"] == 1300)
    item = json.loads(get("/api/shots")[0])["items"][-1]["id"]
    for size in ("preview", "full"):
        data, ctype = get(f"/api/shots/{item}/image?size={size}")
        check(f"immagine {size}", ctype.startswith("image/") and len(data) > 5000, f"{ctype}, {len(data)} byte")

    post("/api/calibration/start", {"kind": "dark", "count": 2})
    wait("inizio dei dark", lambda: state()["calibration"]["busy"], 15)
    wait("fine dei dark", lambda: not state()["calibration"]["busy"])
    lib = Path(s["settings"]["output_root"]) / "_calibrazione"
    sets = [d.name for d in lib.iterdir() if (d / "calibration.json").is_file()]
    check("dark", len(sets) == 1, sets)
    post("/api/calibration/delete", {"name": sets[0]})
    check("set nel Cestino", not (lib / sets[0]).exists())
    if linux:
        trash = home / ".local/share/Trash"
        info = (trash / "info" / f"{sets[0]}.trashinfo").read_text()
        check("Cestino ripristinabile", (trash / "files" / sets[0] / "calibration.json").is_file() and "Path=/" in info)

    if sys.platform.startswith("linux"):   # sul Mac chiuderebbe i servizi della fotocamera anche a un'app aperta
        post("/api/camera/detect")
        check("libgphoto2", True, "rilevamento senza errori")
    r = post("/api/remote", {"enabled": True})
    if r.get("url"):     # senza rete (container) non c'è un indirizzo e quindi nemmeno il codice
        data, _ = get("/api/remote/qr.png")
        check("codice QR", data[:4] == b"\x89PNG", f"{len(data)} byte")
    if sys.platform.startswith("linux"):   # sul Mac aprirebbe una finestra del Finder
        r = post("/api/log/export")
        check("registro esportato", Path(r["path"]).is_file(), r["path"])


def main() -> int:
    cmd = sys.argv[1:]
    if not cmd:
        sys.exit(__doc__)
    linux = sys.platform.startswith("linux") or os.environ.get("FS_SMOKE_LINUX") == "1"
    with tempfile.TemporaryDirectory(prefix="fs-smoke-") as tmp:
        home = Path(tmp)
        env = {k: v for k, v in os.environ.items() if not k.startswith("XDG_")} | {"HOME": tmp}
        # la pagina per il telefono su una porta diversa dalla solita: potrebbe esserci un Focus Stack aperto
        conf = home / (".config/focus-stack" if linux else "Library/Application Support/MyFocuserStack")
        conf.mkdir(parents=True)
        (conf / "settings.json").write_text('{"remote": {"enabled": false, "port": 8787, "token": ""}}')
        log = open(home / "server.log", "w+")
        proc = subprocess.Popen([*cmd, "--no-browser", "--port", str(PORT)], env=env, stdout=log, stderr=log)
        try:
            def up():
                if proc.poll() is not None:
                    raise AssertionError(f"il server è uscito con codice {proc.returncode}")
                try:
                    return state()
                except OSError:
                    return None
            wait("avvio del server", up, 40)
            scenario(home, linux)
            if linux:   # un secondo clic sull'icona non deve riavviare il server
                again = subprocess.run([*cmd, "--reuse", "--no-browser", "--port", str(PORT)], env=env, timeout=20,
                                       stdout=log, stderr=log)
                check("secondo avvio", again.returncode == 0 and proc.poll() is None)
            post("/api/shutdown")
            proc.wait(timeout=20)
            check("uscita", True, f"codice {proc.returncode}")
        except Exception as exc:  # noqa: BLE001
            print(f"\nERRORE: {exc}\n--- registro del server", file=sys.stderr)
            for f in (home / "server.log", home / ".local/state/focus-stack/FocusStack.log"):
                if f.is_file():
                    print(f.read_text(errors="replace")[-4000:], file=sys.stderr)
            return 1
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            log.close()
    print("Tutto a posto")
    return 0


if __name__ == "__main__":
    sys.exit(main())
