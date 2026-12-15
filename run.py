"""Avvia il server locale e apre l'interfaccia nel browser predefinito."""
import argparse
import json
import os
import socket
import sys
import threading
import time
import urllib.request
import webbrowser

import uvicorn

DEFAULT_PORT = 8765
AUTO_PORTS = [DEFAULT_PORT, *range(8767, 8776)]   # non la 8766: è quella della pagina per lo smartphone

parser = argparse.ArgumentParser(description="Focus Stack – server locale")
parser.add_argument("--port", type=int, default=None, help=f"predefinita {DEFAULT_PORT}")
parser.add_argument("--no-browser", action="store_true")
parser.add_argument("--reuse", action="store_true",
                    help="se Focus Stack è già in esecuzione apre solo la pagina, senza riavviarlo; se la porta è di un "
                         "altro programma ne usa una libera vicina (icona su Linux)")
args = parser.parse_args()


def port_busy(port: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


def is_focus_stack(port: int) -> bool:
    """Sulla porta risponde Focus Stack (anche una versione vecchia)? Su Linux la 8765 può essere di un altro
    programma (KStars, per esempio): a quello non si chiede mai di chiudersi."""
    try:
        with urllib.request.urlopen(f"http://localhost:{port}/api/state", timeout=3) as resp:
            return "focuser" in json.loads(resp.read())
    except (OSError, ValueError):
        return False


def choose_port() -> int:
    """Con --reuse senza --port: la porta di un Focus Stack già aperto, altrimenti la prima libera da 8765 in su."""
    if args.port is not None or not args.reuse:
        return args.port or DEFAULT_PORT
    busy = [p for p in AUTO_PORTS if port_busy(p)]
    running = next((p for p in busy if is_focus_stack(p)), None)
    if running:
        return running
    free = next((p for p in AUTO_PORTS if p not in busy), None)
    if free is None:
        sys.exit(f"Le porte {AUTO_PORTS[0]}–{AUTO_PORTS[-1]} sono tutte occupate da altri programmi.")
    if free != DEFAULT_PORT:
        print(f"La porta {DEFAULT_PORT} è di un altro programma: Focus Stack usa la {free}.")
    return free


PORT = choose_port()
URL = f"http://localhost:{PORT}/"
os.environ["FOCUSSTACK_PORT"] = str(PORT)   # dopo un aggiornamento su Linux si riparte sulla stessa porta


def stop_previous_instance() -> None:
    """Se Focus Stack è già in esecuzione (magari con codice vecchio) lo chiude, così riparte aggiornato."""
    if not port_busy(PORT):
        return
    if not is_focus_stack(PORT):
        sys.exit(f"La porta {PORT} è occupata da un altro programma: chiudilo, oppure avvia Focus Stack con --port <numero>.")
    print("Focus Stack è già in esecuzione: lo riavvio con la versione aggiornata…")
    pid = None
    try:
        req = urllib.request.Request(URL + "api/shutdown", data=b"{}", method="POST",
                                     headers={"X-FocusStack": "1", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=3) as resp:
            pid = json.loads(resp.read() or b"{}").get("pid")
    except (OSError, ValueError):
        pass
    for _ in range(50):
        if not port_busy(PORT):
            break
        time.sleep(0.2)
    else:
        sys.exit(f"La porta {PORT} è occupata da un altro programma (o da una versione vecchia di Focus Stack).\n"
                 "Chiudi le altre finestre del Terminale di Focus Stack e riprova.")
    # La porta d'ascolto si libera subito, ma il processo vecchio chiude focheggiatore e fotocamera solo alla fine:
    # finché non è uscito la porta seriale è ancora sua (il nuovo server non riuscirebbe a collegarsi).
    for _ in range(60):
        if not pid or not process_alive(int(pid)):
            return
        time.sleep(0.2)


def process_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except OSError:
        return True
    return True


def open_when_ready():
    for _ in range(50):
        try:
            urllib.request.urlopen(URL + "api/state", timeout=0.5)
            webbrowser.open(URL)   # browser predefinito (macOS e Linux)
            return
        except OSError:
            time.sleep(0.2)


# Un secondo clic sull'icona non deve riavviare il server: potrebbe esserci una sequenza in corso.
if args.reuse and port_busy(PORT) and is_focus_stack(PORT):
    if not args.no_browser:
        webbrowser.open(URL)
    sys.exit(0)
stop_previous_instance()
if not args.no_browser:
    threading.Thread(target=open_when_ready, daemon=True).start()
# Solo localhost: il controllo dell'hardware non viene esposto in rete.
# timeout_graceful_shutdown: senza limite lo spegnimento aspettava per sempre la fine dei flussi del live view
# (il browser li tiene aperti), con la porta del focheggiatore ancora occupata.
uvicorn.run("backend.main:api", host="127.0.0.1", port=PORT, log_level="warning", timeout_graceful_shutdown=3)
