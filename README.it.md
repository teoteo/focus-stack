<p align="center"><img src="docs/img/icon.png" width="128" height="128" alt="Focus Stack"></p>

# Focus Stack — focheggiatore myFocuserPro2 o Ardufocus + fotocamera per microscopia

*[English](README.md) · Italiano*

Controlla da un'app per Mac o, su Linux e Mac, da un browser web un focheggiatore DIY **myFocuserPro2** oppure **Ardufocus** montato sul
microscopio e una fotocamera **Sony / Nikon / Canon** via USB, eseguendo sequenze automatiche
*muovi → attendi → scatta* pronte da elaborare in **Helicon Focus**.

![La scheda Sessione: focheggiatore, sequenza e fotocamera, con l'ultimo scatto](docs/img/session.jpg)
*La scheda Sessione: a sinistra posizione e fine corsa del focheggiatore, al centro la sequenza con la cartella della pila, il riepilogo (▶ mostra profilo ottico e calibrazione) e l'avanzamento, a destra le impostazioni della fotocamera e l'ultimo scatto.*

![Il visualizzatore con un fotogramma della pila: le zone a fuoco in rosso sull'immagine scurita, e l'Ispettore con i blocchi Vista e Fuoco](docs/img/viewer.jpg)
*Il visualizzatore segue la pila scatto per scatto. L'Ispettore colora le zone a fuoco (focus peaking) e misura la nitidezza con la stessa misura dell'autofocus; può anche capovolgere la vista o mostrare un solo canale.*

![Gli aiuti per l'esposizione dell'Ispettore: zebra sulle luci, istogramma, forma d'onda e valori sotto il puntatore](docs/img/inspector-exposure.jpg)
*Aiuti per l'esposizione, come in un monitor da ripresa: zebra (luci e toni medi), falsi colori, istogramma e forma d'onda. I blocchi del pannello si possono nascondere e riordinare.*

![L'autofocus su un punto nel visualizzatore: l'area scelta sull'immagine, il pannello con la curva della nitidezza e il fuoco trovato](docs/img/autofocus.jpg)
*Autofocus su un punto: clic sul dettaglio, la curva della nitidezza si riempie scatto per scatto e il focheggiatore torna sul picco, con uno scatto di verifica. L'area resta fissa o segue il soggetto quando l'immagine scorre (macro); il pannello si trascina dove non copre il soggetto.*

![La scheda Ottica: indice a sinistra, il profilo dell'obiettivo macro al centro, ingrandimento, scala e profondità di campo a destra](docs/img/optics.jpg)
*Ottica: un profilo per ogni obiettivo da microscopio o obiettivo macro (obiettivi dal database Lensfun, lenti addizionali, tubi di prolunga). Il riepilogo a destra calcola ingrandimento, µm per pixel sul campione, profondità di campo e passo consigliato, che si può salvare nel profilo insieme al diaframma.*

![La scheda Calibrazione: esposizione dei light, frame di calibrazione e riepilogo, con la libreria sotto](docs/img/calibration.jpg)
*Calibrazione: esposizione della luce misurata sui RAW, dark e flat scattati in automatico (un fotogramma diverso dagli altri viene segnalato subito), i set che userà la prossima pila, una libreria che collega ogni pila alla calibrazione giusta e l'analisi del sensore.*

![Analisi del sensore di una Sony A6400: gamma dinamica e rumore di lettura per ogni ISO da 100 a 102400](docs/img/sensor-chart-it.png)
*Analisi del sensore (novità della 1.4.0), misurata su una Sony A6400 con coppie di flat e di dark a ogni ISO. ISO 100 ha la gamma dinamica più ampia (13,3 stop). A ISO 400 il sensore passa a un secondo guadagno e il rumore di lettura scende da 3 a 1,2 elettroni: 12,9 stop con tempi quattro volte più brevi. Da lì in su alzare l'ISO toglie solo gamma; meglio evitare ISO 160–320, e oltre 3200 la fotocamera filtra il rumore nel RAW.*

*Le immagini mostrano l'interfaccia in inglese; l'app è anche in italiano.*

## Focheggiatori supportati

| Scheda | Firmware | Note |
|---|---|---|
| **myFocuserPro2** (Robert Brown), versione con driver DRV8825 | quello di Focus Stack, incluso nell'app | con il firmware originale myFocuserPro2 si collega subito e l'app propone di aggiornarlo con un clic |
| **Ardufocus** (circuito stampato rev1 con DRV8825) | quello di Focus Stack, compilato con `ARDUFOCUSPCB` | il firmware originale Ardufocus (protocollo Moonlite) **non** è supportato: la prima volta va caricato a mano (sotto); dopo si aggiorna dall'app |

Entrambe le schede usano lo stesso firmware (myFocuserPro2 330 modificato, vedi [Firmware](#firmware)) e
lo stesso protocollo seriale; l'app riconosce la scheda e sceglie il file giusto per gli aggiornamenti.

**Primo caricamento sull'Ardufocus.** L'Ardufocus non si riavvia dal cavo USB: premi il tasto reset della
scheda e subito dopo lancia (con [avrdude](https://github.com/avrdudes/avrdude), `brew install avrdude`):

```
avrdude -p m328p -c arduino -b 57600 -P /dev/cu.wchusbserialXXXX \
  -U flash:w:"/Applications/Focus Stack.app/Contents/Resources/app/firmware/build/firmware-ardufocus.hex":i
```

`57600` è la velocità del bootloader vecchio dell'Arduino Nano; con il bootloader nuovo usa `115200`.
Se avrdude non trova la scheda, ripeti premendo il reset un istante prima. Conviene salvare prima il
firmware originale (`-U flash:r:ardufocus-originale.hex:i`) per poterlo rimettere.

## Perché un server locale + PWA (e non una PWA pura)

Non si può contare sul supporto di Web Serial e WebUSB nei browser web, quindi una pagina web non
può parlare direttamente con l'Arduino o con la fotocamera. L'app è quindi divisa in due parti:

```
Finestra dell'app o browser web  ⇄  http://localhost:8765  ⇄  server Python
                                                              ├─ pyserial  → myFocuserPro2 (USB seriale)
                                                              └─ libgphoto2 → fotocamera (USB PTP)
```

Il server ascolta solo su `127.0.0.1`, quindi non è raggiungibile da altri computer. La pagina
facoltativa *Avanzamento da smartphone* (vedi sotto) è un server separato e di sola lettura.

## Installazione

1. Scarica `FocusStack-<versione>.zip` dall'[ultima release](https://github.com/teoteo/focus-stack/releases/latest)
   e aprilo: compare **Focus Stack**.
2. Trascina *Focus Stack* nella cartella **Applicazioni** (prima di aprirla).
3. Aprila. macOS avvisa che non può verificare lo sviluppatore (l'app non è firmata da Apple):
   apri **Impostazioni di Sistema › Privacy e sicurezza**, scorri in basso e premi **Apri comunque**.
   Serve solo la prima volta.

L'app contiene già tutto (Python, librerie, firmware): non serve installare altro. Funziona sui Mac
Apple Silicon (macOS 14 o successivo) e Intel (macOS 13 o successivo).

**Aggiornamenti:** all'avvio, e poi ogni 6 ore, l'app controlla le release su GitHub. Se c'è una
versione nuova compare una barra in alto con **Aggiorna e riavvia**: l'app scarica la nuova versione,
si chiude e si riapre da sola. Lo stesso controllo si fa a mano da *Configurazione › Aggiornamenti*.

**Firmware del focheggiatore:** l'app contiene anche il firmware. Quando il focheggiatore collegato ha
un firmware più vecchio (o quello originale myFocuserPro2), la barra in alto lo segnala e in
*Configurazione › Aggiornamenti* si aggiorna con un clic (circa 20 secondi, le impostazioni del
focheggiatore restano). Il caricamento usa il bootloader dell'Arduino, senza avrdude né Arduino IDE.
L'app sceglie il firmware adatto alla scheda (myFocuserPro2 o Ardufocus). L'Ardufocus non si
riavvia da USB: durante l'aggiornamento l'app chiede di premere il tasto reset del focheggiatore.

### Linux

Per PC a 64 bit (`x86_64`) e computer ARM come i Raspberry Pi 4 e 5 (`aarch64`), con glibc 2.35 o successiva: Ubuntu
22.04, Debian 12, Linux Mint 21, Raspberry Pi OS 12, Fedora e versioni più recenti. È tutto incluso, anche Python.

- **Ubuntu, Debian, Mint, Raspberry Pi OS:** scarica `focus-stack_<versione>_amd64.deb` (`arm64` per ARM)
  dall'[ultima release](https://github.com/teoteo/focus-stack/releases/latest) e aprilo, oppure
  `sudo apt install ./focus-stack_<versione>_amd64.deb`. Quando esce una versione nuova l'app lo segnala: scarica il
  pacchetto nuovo e installalo allo stesso modo.
- **Qualsiasi distribuzione:** scarica `FocusStack-<versione>-linux-x86_64.tar.gz` (`aarch64` per ARM), estrailo ed
  esegui `./install.sh` nella cartella `focus-stack`. Si installa nella tua home e chiede la password di amministratore
  solo per le regole di accesso all'USB. Questa versione si aggiorna da sola con **Aggiorna e riavvia**, come l'app per
  Mac. Per toglierla: `./install.sh --uninstall`.

Apri **Focus Stack** dal menu delle applicazioni: l'interfaccia appare nel browser. Chiudere la pagina *non* ferma il
programma; lo fa il pulsante **⏻** in alto a destra. Il registro è in `~/.local/state/focus-stack/FocusStack.log`, le
impostazioni in `~/.config/focus-stack`.

Se qualcosa non si collega:

- **La porta del focheggiatore non compare.** Su Ubuntu 22.04 e altri sistemi il servizio per i display braille `brltty`
  può occupare l'adattatore CH340. Se non usi un display braille: `sudo apt remove brltty`, poi ricollega il cavo.
- **Mancano i permessi per la porta.** Dopo l'installazione stacca e riattacca il cavo. Se ti colleghi via SSH, aggiungi
  il tuo utente al gruppo della porta (`sudo usermod -aG dialout $USER`), poi esci e rientra nella sessione.
- **La fotocamera è occupata.** Focus Stack chiude da solo il collegamento automatico del desktop; chiudi darktable,
  digiKam o Entangle se sono aperti.
- **Il telefono non apre la pagina dell'avanzamento.** Consenti la porta nel firewall: `sudo ufw allow 8766/tcp`
  (Fedora: `sudo firewall-cmd --add-port=8766/tcp`).

## Avvio

1. Fai doppio clic su **`Avvia Focus Stack.command`**. La prima volta crea l'ambiente
   Python e installa le dipendenze; poi apre `http://localhost:8765` nel browser web.
2. Per provare senza hardware, spunta **Simulatore** nei pannelli Focheggiatore e Fotocamera.

**Come app per Mac:** Focus Stack.app avvia il server senza finestra del Terminale, mostra
l'interfaccia in una finestra sua e resta nel Dock finché il server è acceso; un clic sull'icona nel
Dock riapre la finestra. Chiudere la finestra *non* spegne il server. Se il server non parte mostra un
avviso; il registro è in `~/Library/Logs/FocusStack.log`. La stessa interfaccia si apre anche in
qualsiasi browser web su `http://localhost:8765`.
Il punto 1 qui sopra (`Avvia Focus Stack.command`) serve solo per lo sviluppo, con il codice di
questa cartella.

Da Terminale: `.venv/bin/python run.py [--port 8765] [--no-browser]`

**Spegnimento:** chiudi l'app Focus Stack (⌘Q, oppure Esci dal menu dell'icona nel Dock). Il
server prima interrompe un'eventuale sequenza (l'app chiede conferma) e ferma il motore, poi si
spegne; una pagina rimasta aperta nel browser mostra “Focus Stack è chiuso” e si ricarica da sola quando riapri l'app.
Se il server è stato avviato con “Avvia Focus Stack.command”, si spegne con `Ctrl+C` nella finestra
del Terminale (o chiudendola).
Chiudere il browser *non* spegne il server.
Se apri l'app mentre il server è già acceso, mostra solo la pagina; per ricaricare il codice dopo
un aggiornamento chiudi l'app e riaprila. “Avvia Focus Stack.command” invece chiude un server già
acceso e lo sostituisce con la versione aggiornata.

Requisiti: macOS con Python 3.10 o successivo (`brew install python`). La libreria libgphoto2
è già inclusa nel pacchetto `gphoto2` di pip, quindi Homebrew non serve per la fotocamera.

## Lingue

L'app è in **italiano, inglese, francese, tedesco e spagnolo**. Con *Configurazione › Lingua* su
“Automatica” segue la lingua di macOS (inglese se non è una di queste); si può anche scegliere una
lingua fissa. Vale per l'interfaccia, i messaggi, il Registro e i dialoghi dell'app.

- Le chiavi delle traduzioni sono i testi italiani; le traduzioni stanno in `web/lang/<lingua>-web.json`
  (pagina) e `web/lang/<lingua>-server.json` (server), condivise da `backend/i18n.py` e `web/i18n.js`.
- Per aggiungere una lingua: i due file JSON, il codice in `SUPPORTED` (`backend/i18n.py`), il locale in
  `web/i18n.js`, la voce nel menu Lingua di `web/index.html` e i testi del programma di avvio.
- `python3 tools/i18n_check.py --lang <lingua>` elenca i testi senza traduzione (esce con 1 se ne mancano).

## Guida all'uso (PDF e nell'app)

Una guida per lingua, allegata a ogni release in PDF: interfaccia con schermate annotate, calcoli della
configurazione meccanica e del passo della sequenza. Lo stesso testo è anche **dentro l'app**, come pagina
HTML con indice e ricerca: si apre dal **?** in alto a destra (sul capitolo della scheda aperta) e dai **?** nel
titolo delle card. Si rigenera con un'istanza di prova sulla porta 8799, con una home separata (vedi
`docs/guida/cattura_schermate.py`):

```
python3.11 docs/guida/cattura_schermate.py --lang it    # schermate (una volta per lingua, server di prova riavviato)
python3.11 docs/guida/genera_guida.py all               # PDF in docs/
python3.11 docs/guida/genera_guida_web.py               # guida HTML in web/guide/ (la rifà anche build_release.sh)
```

I link dell'app puntano a nomi fissi dei capitoli (`ALIASES` in `genera_guida_web.py`): se i capitoli cambiano
numero si aggiorna solo quella tabella.

## Interfaccia

Il tema scuro è quello predefinito; il pulsante ◐ in alto a destra passa al tema chiaro.
L'app è divisa in tre schede:

- **Sessione**: posizione, barra dei fine corsa, movimento manuale, sequenza, fotocamera e ultimo scatto.
- **Configurazione**: fine corsa, meccanica, comandi manuali, motore (firmware), temperatura e calcolo
  della profondità di campo.
- **Registro**: tutti gli eventi della sessione.

**Movimento manuale:** un tocco su *Allontana*/*Avvicina* sposta dell'ampiezza scelta (per decine, fino
a 1000, 10 000 o 100 000 passi secondo *Configurazione › Comandi manuali*). Tenendo premuto il motore
si muove senza fermarsi e rallenta fino a fermarsi al rilascio; se la pagina smette di rispondere il
server lo ferma dopo circa un secondo.

Nella barra sotto la posizione:

- le **zone tratteggiate rosse** sono quelle vietate;
- la **fascia blu** è l'intervallo della sequenza, con una tacca per ogni scatto;
- la **linea bianca** è la posizione attuale.

Tastiera nella scheda Sessione:

| Tasto | Azione |
|---|---|
| ↑ | allontana l'obiettivo |
| ↓ | avvicina l'obiettivo |
| ⇧ con ↑ o ↓ | passo ×10 |
| 1, 2, 3, … | ampiezza del passo: 1, 10, 100, … passi (tante quante le ampiezze scelte in *Comandi manuali*) |
| Esc | STOP |

## Fine corsa (sicurezza del microscopio)

In **Configurazione › Fine corsa di sicurezza** imposti il fine corsa inferiore e quello superiore,
anche con *⌖ Usa posizione attuale*, e indichi in quale verso l'obiettivo si avvicina al campione.

- **Movimenti comandati dall'app**: il server controlla vai-a, jog, sequenza e compensazione del gioco
  *prima* di muovere il motore. Il jog si ferma al fine corsa; una sequenza che uscirebbe dai limiti non parte.
- **Pulsanti fisici del focheggiatore**: muovono il motore senza passare dall'app.
  - Il server legge la posizione ogni 0,2–0,5 s. Se esce dai limiti invia STOP e mostra un allarme rosso,
    ma tra una lettura e l'altra il motore può superare il limite di qualche decina di passi.
  - Protezione consigliata, applicata dal firmware stesso anche ai pulsanti:
    1. porta l'obiettivo al punto più basso sicuro e premi **Imposta qui lo zero**
       (fine corsa e sequenza vengono traslati di conseguenza);
    2. porta l'obiettivo al punto più alto sicuro, usalo come fine corsa superiore e premi
       **Scrivi il massimo nel firmware**.
  - Verifica una volta, a mano e lentamente, che il tuo firmware blocchi davvero i pulsanti a 0 e al massimo.
- **Pulsanti premuti durante una sequenza**: la sequenza va in pausa e, alla ripresa, ripete lo scatto
  dalla posizione corretta.

## Meccanica e motore

- **µm per passo**: si calcolano da passi motore per giro × microstep (letto dal firmware) × rapporto
  di riduzione e dalla corsa della micrometrica per giro. In alternativa si inseriscono a mano.
- **Motore**: microstep, velocità, bobine alimentate a motore fermo (tengono la posizione), inversione
  del verso, gioco del firmware (attivazione e passi IN/OUT, da 0 a 255). Il firmware compensa il gioco
  a ogni inversione, anche con i pulsanti fisici; la sequenza ha una sua compensazione: usa l'una o
  l'altra, non entrambe.
- **Temperatura**: grafico dell'ultima ora. Il valore di ogni scatto viene salvato in `sequence.json`.

## Focheggiatore: connessione

- Collega l'Arduino e scegli la porta `/dev/cu.usbserial-…`, `/dev/cu.wchusbserial…` o
  `/dev/cu.usbmodem…`. La velocità è 9600 baud.
- All'apertura della porta l'Arduino si resetta: la connessione richiede circa 2–3 s.
- Protocollo: driver INDI `myfocuserpro2` (`:00#` posizione, `:05xxxx#` vai a, `:27#` stop, …),
  implementato in `backend/focuser.py`.

## Visualizzatore scatti

Clic sull'ultimo scatto o su **Apri visualizzatore ↗**: si apre in una finestra separata, che puoi
spostare su un secondo monitor. Se il live view è acceso, il visualizzatore si apre già sul live.

| Comando | Tasto | Effetto |
|---|---|---|
| **−**&nbsp;/&nbsp;**+** | <kbd>−</kbd>&nbsp;/&nbsp;<kbd>+</kbd> | zoom |
| **Adatta**&nbsp;/&nbsp;**Reset** | <kbd>0</kbd>&nbsp;o&nbsp;<kbd>R</kbd> | immagine intera nella finestra |
| **100%** | <kbd>1</kbd> | un pixel del sensore = un pixel dello schermo. Oltre il 150% i pixel restano netti, senza sfocatura di interpolazione |
| Trascina&nbsp;con&nbsp;il&nbsp;mouse | — | sposta l'immagine |
| Rotella&nbsp;/&nbsp;pinch | — | zoom centrato sul cursore |
| Doppio&nbsp;clic | — | alterna adatta ↔ 100% |
| ◀&nbsp;▶,&nbsp;miniature | <kbd>←</kbd>&nbsp;<kbd>→</kbd> | scatto precedente o successivo |
| **●&nbsp;Live** | <kbd>L</kbd> | live view della fotocamera con zoom, 100% e spostamento; ◀ ▶ o una miniatura tornano agli scatti |
| **Segui&nbsp;ultimo** | <kbd>U</kbd> | mostra automaticamente ogni nuovo scatto |
| **Blocca&nbsp;vista** | <kbd>K</kbd> | mantiene zoom e posizione cambiando scatto, utile per confrontare la messa a fuoco nello stesso punto |
| **Ispettore** | <kbd>I</kbd> | pannello laterale in sola lettura, a blocchi che si possono nascondere e riordinare: **Vista** (capovolgi in orizzontale/verticale, un solo canale R, G o B), **Fuoco** (zone a fuoco colorate con sensibilità, colore e immagine scurita, anche solo nell'area dell'autofocus; nitidezza con la stessa misura dell'autofocus e il massimo visto), **Bruciati e neri** (segni, zebra o falsi colori; percentuali secondo una regola a scelta), istogramma, **forma d'onda** (luminosità, RGB sovrapposti o affiancati), valori sotto il puntatore e min/max/media/mediana dell'immagine intera. Funziona anche sul live view (cinque volte al secondo con gli aiuti sull'immagine accesi) |
| **⌖&nbsp;Autofocus** | <kbd>A</kbd>,&nbsp;<kbd>[</kbd>&nbsp;<kbd>]</kbd>,&nbsp;<kbd>Esc</kbd> | autofocus su un punto: clic sul dettaglio, poi Avvia. Il focheggiatore scorre nella direzione della pila, la curva della nitidezza (gradiente di Sobel nell'area) si riempie scatto per scatto e il focheggiatore torna sulla posizione più nitida dalla stessa parte (sovracorsa per il gioco), con uno scatto di verifica. Modi: Veloce (live view), Preciso (live view, poi 3 scatti veri di conferma; predefinito) e Scatti veri, ognuno con i suoi parametri; non si allontana dalla partenza più dell'escursione massima; ricerca ampia quando tutto è sfocato; l'area resta fissa o segue il soggetto se l'immagine scorre durante la scansione (macro); il pannello si sposta dove serve; impostazioni in Configurazione › Autofocus |
| Schermo&nbsp;intero | <kbd>F</kbd> | — |

L'Ispettore misura l'immagine a 8 bit mostrata a schermo (zone a fuoco, zebra e forma d'onda si calcolano su una copia di al massimo 2048 pixel sul lato lungo): per uno scatto RAW è la conversione per lo schermo,
e il RAW ha più margine nelle luci e nelle ombre (il pannello lo ricorda).

Gli scatti RAW vengono convertiti in JPEG con `sips` di macOS, prima un'anteprima e poi la piena risoluzione.
La conversione è in cache in `~/Library/Caches/MyFocuserStack`.

## Fotocamera

| Marca | Impostazioni sulla fotocamera |
|---|---|
| Sony | Menu USB → **PC Remote**; modo **M** |
| Nikon | modo **M**; disattiva la revisione immagine |
| Canon | modo **M**; lo scatto va in RAM, oppure sulla scheda se *Destinazione = card* |

- **Rileva** (⟳) e poi **Connetti**. Da qui si impostano tempo di posa, ISO, diaframma,
  formato e destinazione; dopo ogni modifica l'app rilegge il valore che la fotocamera ha
  effettivamente accettato.
- **Posa Bulb (s)** > 0 usa la posa B controllata dal computer, per tempi oltre i 30 s.
- **Ritardo specchio (reflex)**, da 0,5 a 2,5 s: attesa fra il sollevamento dello specchio e lo
  scatto, per far smorzare le vibrazioni. Nikon: l'app imposta il *ritardo di esposizione* della
  fotocamera al primo valore disponibile uguale o più lungo. Canon: attiva il *blocco dello specchio*
  nel menu della fotocamera; l'app solleva lo specchio, attende e poi scatta. Sony e mirrorless: non serve.
- **Se la connessione fallisce:** macOS (`ptpcamerad`) si appropria della fotocamera appena
  la colleghi. L'app termina quel processo prima di connettersi; se non basta, chiudi Foto,
  Anteprima, Acquisizione Immagine, EOS Utility e NX Studio, poi riprova.
- Lo **scatto di prova** finisce nella galleria e si apre nel visualizzatore come gli scatti della sequenza.
- **● Live** (scheda *Ultimo scatto*) mostra il live view della fotocamera, fino a 15 fotogrammi al
  secondo; il doppio clic lo porta a schermo intero e i comandi del focheggiatore, tastiera compresa,
  restano attivi. Durante la sequenza il live view viene spento e riprende alla fine; uno scatto di
  prova lo sospende solo per il tempo dello scatto. Il server legge i fotogrammi con
  `capture_preview` di libgphoto2 e li invia come MJPEG (`GET /api/camera/live`); se il live è aperto
  sia qui sia nel visualizzatore, le due finestre ricevono gli stessi fotogrammi. Canon e Nikon
  sollevano lo specchio finché il live è acceso. I Sony devono permettere il live view in *PC Remote*.

## Sequenza

| Campo | Significato |
|---|---|
| Nome della pila | in testa alla card, perché si cambia spesso. Ogni pila va nella sua cartella `<nome>_<data-ora>/`, quindi due pile possono avere lo stesso nome. A pila finita **＋ Nuova pila** riporta la sequenza a *Pronta* e seleziona il nome per cambiarlo (visualizzatore e file salvati non si toccano) |
| Inizio / Fine | posizioni in passi (⌖ copia la posizione attuale) |
| Passo / N. scatti | sono collegati: modificandone uno si ricalcola l'altro |
| Attesa dopo movimento | smorzamento delle vibrazioni prima dello scatto (1–3 s su un microscopio) |
| Pausa dopo lo scatto, per scheda e flash | dopo ogni scatto, prima del movimento successivo: tempo per scrivere sulla scheda e ricaricare il flash |
| Compensazione gioco | prima del primo scatto il motore arretra di N passi e poi avanza, così ogni scatto viene raggiunto dalla stessa direzione |
| Modalità | **Scarica sul Mac** (consigliata), **Solo scheda**, **Solo trigger** (più veloce; con questa imposta la destinazione su scheda) |

**Cartella di salvataggio:** nella scheda Sequenza, riga *Salva in*. **Scegli…** apre il pannello
"Scegli cartella" di macOS; **Apri** mostra la cartella nel Finder. Nell'app il pannello è quello
della finestra; un browser web non può leggere percorsi del disco, quindi lì il pannello lo apre il
server. Se la cartella non esiste viene creata e, prima di
salvarla, l'app verifica di poterci scrivere.

Gli scatti vengono salvati nella cartella scelta (predefinita `~/Pictures/FocusStack`), in una
sottocartella `<nome>_<data-ora>/`, con nomi
`<nome>_0001.ARW`, `_0002…`. Con **Scatti per posizione** maggiore di 1 (predefinito 1) la fotocamera scatta
più volte in ogni posizione e i file si chiamano `<nome>_0001_1.ARW`, `<nome>_0001_2.ARW`…: il software di
fusione ne fa la media per ridurre il rumore.

Nella stessa cartella c'è `sequence.json`, il manifesto della pila: posizioni in µm, orari, guida,
fotocamera, ottica, filtro e illuminazione (*Configurazione › Ottica, filtro e illuminazione*). Viene
riscritto dopo ogni scatto, quindi resta valido anche se la sequenza si interrompe; le immagini non vengono
mai modificate. Il formato è descritto (in inglese) in [docs/sequence-json.md](docs/sequence-json.md). Accanto c'è
`sequence.txt`, un breve riepilogo leggibile (nella lingua dell'app) della sequenza, delle impostazioni di scatto e
dell'ottica.
A fine sequenza **Apri nel Finder** apre la cartella della pila.

Pausa, ripresa e interruzione sono sempre disponibili; **STOP** ferma subito anche il motore. Se il focheggiatore o la
fotocamera spariscono dall'USB (cavo, batteria, calo di alimentazione) la sequenza va in pausa, l'app li ricollega appena
tornano e la pila riprende dallo stesso scatto.
Le sequenze si possono salvare come **preset**, ad esempio uno per obiettivo.

## Ottica: microscopio o macro fotografica

Ogni profilo ottico (tab *Ottica*) è **Microscopio** (ingrandimento dell'obiettivo × cambio intermedio ×
adattatore, NA dall'obiettivo) oppure **Macro fotografica**:

- **Obiettivo**: si cerca nel database [Lensfun](https://lensfun.github.io) (≈1160 obiettivi intercambiabili,
  CC BY-SA 3.0, vedi sotto), in alcune ottiche macro dedicate che Lensfun non ha (`web/data/lenses-extra.json`) e
  nel tuo **elenco personale** (*＋ Aggiungi al mio elenco*, salvato nelle impostazioni). Marca, modello, focale e
  diaframma più aperto si possono sempre scrivere a mano.
- **Rapporto di riproduzione dell'obiettivo** alla messa a fuoco usata (1 = 1:1, 0 = all'infinito) e
  **diaframma impostato**.
- **Tubi di prolunga / soffietto** (mm) e fino a tre **lenti addizionali** (diottrie; quelle comuni, come la
  Raynox DCR-250, sono suggerite).

L'ingrandimento è una stima con lenti sottili: m1 = m0 + tubi / f, poi m = m1 + ΣD/1000 · f · (1 + m1).
Il diaframma effettivo N·(1 + m1) e l'NA equivalente lato soggetto m / (2 N (1 + m1)) servono al calcolo del
passo dalla profondità di campo. Per la scala esatta misura i µm per pixel con un righello o un micrometro.
Il manifesto riceve `optics.kind = "macro"` e le chiavi della macro (vedi [docs/sequence-json.md](docs/sequence-json.md)).

**Aggiornare il database degli obiettivi.** L'app contiene una copia; gli obiettivi nuovi arrivano con la
release successiva dell'app:

```bash
git clone --depth 1 https://github.com/lensfun/lensfun.git /tmp/lensfun
python3 tools/lensfun_import.py /tmp/lensfun/data/db     # riscrive web/data/lenses-lensfun.json
git diff --stat web/data/                                # poi commit e pubblicazione come al solito
```

Il file registra il commit e la data di Lensfun da cui è stato generato. Gli obiettivi dell'elenco personale
stanno nelle impostazioni e un aggiornamento non li tocca.

## Frame di calibrazione ed esposizione automatica

Il tab **Calibrazione** ha quattro parti:

- **Esposizione dei light**: con il focheggiatore a metà della pila, scatta qualche foto di prova, misura i RAW
  e imposta il tempo di posa perché il canale più chiaro arrivi al livello obiettivo (predefinito: 99,5° percentile
  all'85 % della saturazione; oppure 99,9°, 99,99° o la media). L'esposizione si calcola una volta, prima della pila, mai
  per fotogramma. Con **Verifica in questo punto** si ripete la misura dove un riflesso va a fuoco: il tempo può solo
  accorciarsi. La scheda mostra i pixel già saturi nel RAW, canale per canale, e il risultato va nel `sequence.json`
  (`"exposure_check"`).
- **Frame di calibrazione**: dark (tappo, stessi ISO e tempo dei light), flat (campo illuminato in modo uniforme,
  tempo trovato da solo per un livello medio obiettivo, predefinito 50 %) e dark dei flat (tappo, ISO e tempo dei
  flat). Prima dei dark l'app chiede di mettere il tappo.
- **Libreria di calibrazione**: i set in `<cartella di salvataggio>/_calibrazione/` e quali userebbe la prossima pila. Un fotogramma molto diverso dagli altri del set (luce spenta o cambiata nei flat, luce che entra nei dark) viene segnalato subito durante la serie e poi nella tabella.
- **Analisi del sensore** (una volta per fotocamera): una procedura guidata scatta due flat a ogni ISO, chiede di
  mettere il tappo, scatta due dark con gli stessi ISO e tempi e misura guadagno, rumore di lettura, pieno pozzetto e
  gamma dinamica sui valori grezzi (curva di trasferimento dei fotoni). Consiglia l'ISO con la gamma più ampia, l'ISO
  da cui il rumore di lettura non scende più e quelli da evitare; oltre l'ISO da cui la fotocamera filtra il rumore
  nel RAW i valori sono segnati come non affidabili. Il risultato è il profilo del sensore della fotocamera in
  `<cartella di salvataggio>/_calibrazione/_sensore/`: i riepiloghi mostrano la gamma dinamica attesa all'ISO
  impostato e il `sequence.json` di ogni pila riporta i valori del suo ISO (`"sensor"`). Formato:
  [docs/sensor-json.md](docs/sensor-json.md).

I set sono condivisi da tutte le pile: il `sequence.json` di ogni pila indica i set più recenti adatti (stessa
fotocamera, ISO e tempo per i dark; stesso profilo ottico per i flat). Formato: [docs/calibration-json.md](docs/calibration-json.md).

Le misure le fa `fs-rawstat`, un piccolo programma compilato con **LibRaw 0.22.3** (sottomodulo `third_party/LibRaw`,
la stessa versione di Focus Fusion) che legge i valori dei RAW senza demosaicizzare; JPEG e PNG si leggono con ImageIO
di macOS e sono segnati come stime. In sviluppo si compila una volta:

```bash
git submodule update --init third_party/LibRaw
python3 tools/rawstat/build.py          # → build/rawstat/fs-rawstat (universale arm64 + x86_64)
```

`build_release.sh` lo compila dentro l'app (`Contents/Resources/app/bin`).

## Avanzamento da smartphone

*Configurazione › Avanzamento da smartphone* attiva una pagina di sola lettura sulla rete locale (porta 8766):
scatti fatti, tempo rimanente, ora di fine prevista e, a richiesta, un'anteprima piccola dell'ultimo scatto
(creata solo quando viene chiesta, circa 640 px). È un secondo server, separato da quello che comanda
l'hardware, e non ha comandi; ogni richiesta deve avere il codice del link (*Nuovo link* lo cambia). Sullo smartphone
si apre inquadrando il codice QR (generato da CoreImage di macOS). La prima volta il firewall di macOS chiede
se consentire le connessioni in entrata.

Con *Avvisami con un suono a fine sequenza* la pagina suona (Web Audio, sbloccato dal tocco come chiede iOS;
su Android vibra anche) quando la pila finisce o si ferma per un errore, e tiene lo schermo acceso (Wake Lock).
Anche il Mac suona a fine sequenza (suoni di sistema Glass / Basso), salvo che si tolga *Suono sul Mac a fine sequenza*.

## Pubblicare una nuova versione

Sul Mac di sviluppo servono `gh` autenticato (`gh auth login`), `arduino-cli` con il core
`arduino:avr` e le librerie di myFocuserPro2 in `~/Documents/Arduino/libraries`.

1. Aumenta il numero in `VERSION` (es. `1.0.0` → `1.0.1`).
2. Se hai modificato il firmware, aumenta anche `FSBUILD` in `firmware/myFP2F_DRV8825_330/fsbuild.h`:
   è il numero con cui l'app capisce che il focheggiatore va aggiornato.
3. Fai il commit e il push delle modifiche.
4. Esegui `./build_release.sh --publish`: compila il firmware, scarica Python per Apple Silicon e
   Intel, assembla l'app universale (~60 MB) e crea la release `v<VERSIONE>` su GitHub.
   Senza `--publish` crea solo `build/dist/FocusStack-<VERSIONE>.zip` per provarla.
5. Allega le guide PDF (`docs/*.pdf`) con `gh release upload` e scrivi le novità con `gh release edit --notes-file`.

I pacchetti per Linux li costruisce GitHub Actions (`.github/workflows/linux.yml`): pubblicando la release parte la
compilazione per `x86_64` e `aarch64`, i pacchetti vengono provati con i simulatori su Ubuntu, Debian e Fedora e poi
allegati alla release (circa 15 minuti). Firmware e guida si prendono dallo zip per Mac. Un push sul ramo `linux`
costruisce e prova senza pubblicare.

Le app installate vedono la nuova release entro 6 ore (o subito con *Controlla ora*).

## Firmware

`firmware/myFP2F_DRV8825_330` è myFocuserPro2 330 di Robert Brown (licenza MIT, vedi le note di
copyright nei file) per scheda DRV8825, con: pulsanti, sonda di temperatura, display OLED a tre
righe (Position, Target, Temp) senza sfarfallio; pulsanti con movimento continuo a velocità
crescente (`PB_SPEED*` in `focuserconfig.h`); rampa di accelerazione e decelerazione per i movimenti
comandati (`MOVE_*`); comando `:97#` che restituisce il numero di build (`fsbuild.h`) e `:98#` che
indica la scheda (0 = myFocuserPro2, 1 = Ardufocus); `:99#` (build 8) che spegne le bobine a motore fermo
senza cambiare l'impostazione salvata (l'app lo manda alla disconnessione e alla chiusura).

**Scheda Ardufocus:** con `ARDUFOCUSPCB` (riga in `focuserconfig.h`, oppure `-DARDUFOCUSPCB` come fa
`build_release.sh` per `firmware-ardufocus.hex`) lo stesso firmware usa i collegamenti del circuito
stampato Ardufocus rev1 con DRV8825: motore su D4 (DIR), D5 (STEP), D6 (SLEEP); pulsanti verso massa su
D2 (OUT) e D3 (IN). Sonda DS18B20, OLED, LED e buzzer sono disattivati. Le velocità sono più alte,
pensate per un NEMA 17 con riduttore 27:1.

## Struttura

```
backend/focuser.py   driver seriale myFocuserPro2 + simulatore
backend/camera.py    controllo fotocamera (python-gphoto2, sessione persistente) + simulatore
backend/sequence.py  motore delle sequenze
backend/autofocus.py autofocus su un punto (scansione, adattamento del picco, scatto di verifica)
backend/main.py      API REST + WebSocket di stato
backend/settings.py  impostazioni (Mac: ~/Library/Application Support/MyFocuserStack/, Linux: ~/.config/focus-stack/)
backend/paths.py     cartelle su ogni sistema; IS_MAC / IS_LINUX
backend/desktop.py   apertura delle cartelle, Cestino, suoni, fotocamera occupata, su ogni sistema
backend/images.py    anteprime e conversione dei RAW (sips su Mac; Pillow e fs-rawstat su Linux)
backend/power.py     tiene sveglio il computer durante una pila
backend/system_texts.py  testi che nominano il sistema, su Linux
tools/smoke_test.py  prova un'installazione con i simulatori
backend/updater.py   versione, aggiornamenti da GitHub, firmware incluso
backend/flasher.py   caricamento del firmware sull'Arduino (protocollo STK500 del bootloader)
packaging/           app per Mac (Swift), pacchetti per Linux (packaging/linux) e icona
build_release.sh     costruzione e pubblicazione dell'app universale
firmware/            sorgente del firmware del focheggiatore
web/index.html …     interfaccia principale (PWA, nessuna dipendenza esterna)
web/viewer.*         visualizzatore con zoom e pan
web/inspector.js     Ispettore del visualizzatore (zone a fuoco, zebra, falsi colori, istogrammi, forma d'onda)
backend/optics.py    ingrandimento (microscopio, macro) e ottica del manifesto
web/data/            database obiettivi (Lensfun, CC BY-SA 3.0) e ottiche macro aggiuntive
tools/lensfun_import.py rigenera web/data/lenses-lensfun.json da una copia di Lensfun
backend/calibration.py libreria di calibrazione, scatti di dark/flat, esposizione automatica
backend/rawstat.py   lancia fs-rawstat (livelli dei RAW, nitidezza di un'area)
backend/remote.py    pagina di avanzamento in sola lettura per la rete locale (smartphone)
tools/rawstat/       sorgente e compilazione di fs-rawstat (LibRaw)
third_party/LibRaw   LibRaw 0.22.3 (sottomodulo git)
third_party/stb      stb_image.h (lettura di JPEG e PNG per l'autofocus)
web/i18n.js, web/lang/ traduzioni dell'interfaccia e dei messaggi
backend/i18n.py      lingua corrente e traduzioni lato server
docs/guida/          generatore della guida in PDF e HTML (testo_<lingua>.py)
tools/i18n_check.py  controllo delle traduzioni
```

## Licenza

MIT (vedi `LICENSE`). Il firmware in `firmware/` deriva da myFocuserPro2 di Robert Brown e
collaboratori, anch'esso con licenza MIT: le note di copyright originali sono nei file.

`web/data/lenses-lensfun.json` deriva dal database degli obiettivi di [Lensfun](https://github.com/lensfun/lensfun)
e, come quello, ha licenza **Creative Commons Attribuzione - Condividi allo stesso modo 3.0** (CC BY-SA 3.0),
© i collaboratori di Lensfun. È un file di dati a parte: la licenza del codice dell'app non cambia.

`fs-rawstat` è collegato staticamente a [LibRaw](https://www.libraw.org/) 0.22.3 (sottomodulo in
`third_party/LibRaw`, non modificato), usata con licenza **CDDL 1.0** (LibRaw ha doppia licenza LGPL 2.1 / CDDL 1.0);
il sorgente di LibRaw è nel sottomodulo, © LibRaw LLC.
Include anche `stb_image.h` di Sean Barrett (`third_party/stb`, pubblico dominio o MIT, a scelta).
