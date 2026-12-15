"""Testi dell'interfaccia e dei messaggi su Linux.

Le frasi sono scritte per il Mac («scollegato dal Mac», «Apri nel Finder»). Su Linux non si duplicano: si cambiano le
poche parole che nominano il sistema, dopo la traduzione. «Mac» → «PC» funziona in tutte e cinque le lingue perché
il genere e gli articoli restano gli stessi. Le frasi che descrivono davvero macOS (Privacy, Applicazioni, i
programmi Apple) hanno invece un testo proprio in LINUX.
"""
from __future__ import annotations

import re

FILE_MANAGER = {"it": "gestore di file", "en": "file manager", "fr": "gestionnaire de fichiers",
                "de": "Dateimanager", "es": "gestor de archivos"}

# frase italiana (la chiave delle traduzioni) → testo per Linux in ogni lingua
LINUX: dict[str, dict[str, str]] = {
    "Scegli la cartella nella finestra del Finder…": {
        "it": "Scegli la cartella nella finestra che si apre…",
        "en": "Choose the folder in the window that opens…",
        "fr": "Choisissez le dossier dans la fenêtre qui s'ouvre…",
        "de": "Wählen Sie den Ordner in dem Fenster, das sich öffnet…",
        "es": "Elige la carpeta en la ventana que se abre…",
    },
    "Scegli la cartella con il Finder": {
        "it": "Scegli la cartella", "en": "Choose the folder", "fr": "Choisir le dossier",
        "de": "Ordner wählen", "es": "Elegir la carpeta",
    },
    "Con “Automatica” l'app usa la lingua di macOS; se non è disponibile, l'inglese.": {
        "it": "Con “Automatica” l'app usa la lingua del sistema; se non è disponibile, l'inglese.",
        "en": "With “Automatic” the app uses the system language; if it is not available, English.",
        "fr": "Avec « Automatique », l'app utilise la langue du système ; si elle n'est pas disponible, l'anglais.",
        "de": "Mit „Automatisch“ verwendet die App die Systemsprache; ist sie nicht verfügbar, Englisch.",
        "es": "Con «Automático» la app usa el idioma del sistema; si no está disponible, el inglés.",
    },
    "Vale per l'interfaccia, i messaggi e il registro. Con “Automatica” l'app usa la lingua di macOS; se non è "
    "disponibile, l'inglese.": {
        "it": "Vale per l'interfaccia, i messaggi e il registro. Con “Automatica” l'app usa la lingua del sistema; se non "
              "è disponibile, l'inglese.",
        "en": "Applies to the interface, the messages and the log. With “Automatic” the app uses the system language; if it "
              "is not available, English.",
        "fr": "S'applique à l'interface, aux messages et au journal. Avec « Automatique », l'app utilise la langue du "
              "système ; si elle n'est pas disponible, l'anglais.",
        "de": "Gilt für die Oberfläche, die Meldungen und das Protokoll. Mit „Automatisch“ verwendet die App die "
              "Systemsprache; ist sie nicht verfügbar, Englisch.",
        "es": "Vale para la interfaz, los mensajes y el registro. Con «Automático» la app usa el idioma del sistema; si no "
              "está disponible, el inglés.",
    },
    "cambia il codice: quello vecchio smette di funzionare. Se macOS chiede di accettare le connessioni in entrata, "
    "rispondi Consenti.": {
        "it": "cambia il codice: quello vecchio smette di funzionare. Se il telefono non apre la pagina e il PC ha un "
              "firewall, consenti la porta 8766 (TCP).",
        "en": "changes the code: the old one stops working. If the phone cannot open the page and the PC has a firewall, "
              "allow port 8766 (TCP).",
        "fr": "change le code : l'ancien cesse de fonctionner. Si le téléphone n'ouvre pas la page et que le PC a un "
              "pare-feu, autorisez le port 8766 (TCP).",
        "de": "ändert den Code: Der alte funktioniert nicht mehr. Öffnet das Telefon die Seite nicht und hat der PC eine "
              "Firewall, geben Sie Port 8766 (TCP) frei.",
        "es": "cambia el código: el anterior deja de funcionar. Si el teléfono no abre la página y el PC tiene un "
              "cortafuegos, permite el puerto 8766 (TCP).",
    },
    "Impossibile aprire la fotocamera ({err}). Chiudi Foto, Anteprima, Acquisizione Immagine e i software del "
    "produttore; per Sony imposta USB 'PC Remote'.": {
        "it": "Impossibile aprire la fotocamera ({err}). Chiudi i programmi che la usano (gestore di foto, darktable, "
              "digiKam, Entangle) ed espellila dal gestore di file; per Sony imposta USB 'PC Remote'.",
        "en": "Cannot open the camera ({err}). Quit the programs that use it (photo manager, darktable, digiKam, "
              "Entangle) and eject it in the file manager; for Sony set USB to 'PC Remote'.",
        "fr": "Impossible d'ouvrir l'appareil photo ({err}). Quittez les programmes qui l'utilisent (gestionnaire de "
              "photos, darktable, digiKam, Entangle) et éjectez-le dans le gestionnaire de fichiers ; pour Sony, réglez "
              "l'USB sur « PC Remote ».",
        "de": "Die Kamera lässt sich nicht öffnen ({err}). Beenden Sie Programme, die sie verwenden (Fotoverwaltung, "
              "darktable, digiKam, Entangle), und werfen Sie sie im Dateimanager aus; bei Sony USB auf „PC Remote“ stellen.",
        "es": "No se puede abrir la cámara ({err}). Cierra los programas que la usan (gestor de fotos, darktable, "
              "digiKam, Entangle) y expúlsala en el gestor de archivos; en Sony pon el USB en 'PC Remote'.",
    },
    "Non ho i permessi per scrivere in {path}: sposta Focus Stack in Applicazioni con un account amministratore": {
        "it": "Non ho i permessi per scrivere in {path}: reinstalla Focus Stack con install.sh",
        "en": "No permission to write to {path}: reinstall Focus Stack with install.sh",
        "fr": "Pas d'autorisation d'écriture dans {path} : réinstallez Focus Stack avec install.sh",
        "de": "Keine Schreibrechte in {path}: Installieren Sie Focus Stack mit install.sh neu",
        "es": "No hay permisos para escribir en {path}: reinstala Focus Stack con install.sh",
    },
    "L'installazione della versione {version} non si è conclusa: riprova, oppure scarica l'app da GitHub e "
    "sostituiscila in Applicazioni": {
        "it": "L'installazione della versione {version} non si è conclusa: riprova, oppure scarica il pacchetto da GitHub "
              "e installalo di nuovo",
        "en": "The installation of version {version} did not finish: try again, or download the package from GitHub and "
              "install it again",
        "fr": "L'installation de la version {version} ne s'est pas terminée : réessayez, ou téléchargez le paquet depuis "
              "GitHub et réinstallez-le",
        "de": "Die Installation der Version {version} wurde nicht abgeschlossen: Versuchen Sie es erneut oder laden Sie das "
              "Paket von GitHub und installieren Sie es neu",
        "es": "La instalación de la versión {version} no ha terminado: inténtalo de nuevo o descarga el paquete de GitHub "
              "e instálalo otra vez",
    },
    "Impossibile impedire lo stop del Mac ({exc}): disattiva lo stop automatico nelle Impostazioni di Sistema (Batteria "
    "o Risparmio energia)": {
        "it": "Impossibile impedire la sospensione del PC ({exc}): disattiva la sospensione automatica nelle impostazioni "
              "di risparmio energetico",
        "en": "Cannot keep the PC awake ({exc}): turn off automatic suspend in the power settings",
        "fr": "Impossible d'empêcher la mise en veille du PC ({exc}) : désactivez la mise en veille automatique dans les "
              "réglages d'énergie",
        "de": "Der Ruhezustand des PCs lässt sich nicht verhindern ({exc}): Schalten Sie die automatische Bereitschaft in "
              "den Energieeinstellungen aus",
        "es": "No se puede impedir la suspensión del PC ({exc}): desactiva la suspensión automática en los ajustes de "
              "energía",
    },
}

_WORDS = re.compile(r"\b(Mac|Finder|macOS)\b")


def linux_text(key: str, text: str, lang: str) -> str:
    own = LINUX.get(key)
    if own:
        return own.get(lang) or own["en"]
    if not _WORDS.search(text):
        return text
    words = {"Mac": "PC", "Finder": FILE_MANAGER.get(lang, FILE_MANAGER["en"]), "macOS": "Linux"}
    return _WORDS.sub(lambda m: words[m.group(1)], text)


def linux_strings(strings: dict, keys, lang: str) -> dict:
    """Le traduzioni di una lingua con i testi per Linux. Per l'italiano, che non ha un file, restano solo le
    chiavi che cambiano."""
    out = {k: linux_text(k, v, lang) for k, v in strings.items()}
    if lang == "it":
        for k in keys:
            v = linux_text(k, k, "it")
            if v != k:
                out[k] = v
    return out
