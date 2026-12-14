"""Testo italiano della guida. Non è un modulo da importare: genera_guida.py lo esegue con exec()
in uno spazio di nomi che contiene già gli helper e i numeri comuni (fig, frac, table, num, diagram,
VERSION, ICON, IMG, UA, UB, GEAR17, um_step, dof, OBJ). Il testo riempie la lista H con le sezioni HTML.
"""
# ruff: noqa: F821  (i nomi arrivano da genera_guida.py)

META = {
    "lang": "it",
    "title": "Focus Stack — Guida all'uso",
    "footer": "Guida all'uso",
    "pdf": "IT Focus Stack - Guida.pdf",
}


def ui(s):
    """Nome di un comando dell'app (in italiano coincide con la chiave)."""
    return s


DIAGRAM_LABELS = {
    "motor": "Motore", "gearbox": "Riduttore", "pulleys": "Pulegge / ingranaggi", "knob": "Micrometrica", "stage": "Tavolino",
    "motor1": "passi per giro", "motor2": "× microstep",
    "gearbox1": "(se presente)", "gearbox2": "es. 26,85 : 1",
    "pulleys1": "denti condotta", "pulleys2": "÷ denti motrice",
    "knob1": "µm per giro", "knob2": "della manopola",
    "stage1": "si sposta", "stage2": "in µm",
    "ratio": "rapporto di riduzione totale = riduttore × pulegge",
    "steps": "passi del motore per un giro della manopola = passi/giro × microstep × rapporto",
}

# schema «Come li usa la fusione» (7.6): etichette dello SVG, testo semplice (&lt; per <)
CALIB_LABELS = {
    "col_dark": 'MASTER DARK',
    "col_stack": 'PILA DEL SOGGETTO',
    "col_flat": 'MASTER FLAT',
    "dark": 'Dark · N scatti',
    "dark1": 'tappo, stessi ISO e tempo',
    "mean": 'media pixel per pixel',
    "D": 'D: master dark',
    "flat": 'Flat · N scatti',
    "flat1": 'campo uniforme, stessa ottica',
    "flat_mean": 'media − dark dei flat',
    "norm": '÷ la sua media',
    "F": 'F: flat normalizzato',
    "F1": '&lt; 1 ai bordi e sulla polvere',
    "frame": 'Ogni fotogramma I',
    "frame1": 'RAW, luce lineare',
    "fusion": 'allineamento e fusione',
    "note1": 'Senza dark si salta la sottrazione,',
    "note2": 'senza flat la divisione.',
}

# grafico d'esempio dell'analisi del sensore (7.6)
SENSOR_LABELS = {
    "title_dr": 'Gamma dinamica (stop)',
    "title_rn": 'Rumore di lettura (elettroni)',
    "unreliable": 'non affidabile',
    "stops": 'stop',
    "dcg1": 'doppio guadagno:',
    "dcg2": 'da 3,0 a 1,2 e-',
    "dec": ',',
}

# tabella della profondità di campo (nomi degli obiettivi nella lingua della guida)
OBJ_NAMES = ["4× / 0,10", "10× / 0,25", "20× / 0,40", "40× / 0,65", "60× / 0,85", "100× / 1,25 olio"]
dof_rows = []
for name, (mag, na) in zip(OBJ_NAMES, OBJ):
    d = dof(na, mag, 3.9)
    s = d * 0.7
    dof_rows.append([name, num(d), num(s), str(max(1, round(s / UA))), str(max(1, round(s / UB)))])
dof_note = "per obiettivi a immersione in olio la formula dell'app (indice n = 1, aria) sottostima la profondità di campo: il passo calcolato è prudente."

H = []
add = H.append

add(f"""
<section class="cover">
  <div class="icon">{ICON}</div>
  <h1 class="title">Focus Stack</h1>
  <div class="sub">Guida all'uso<br>focheggiatore motorizzato e fotocamera per il focus stacking al microscopio</div>
  <div class="shot-c"><img src="{IMG}/sessione.jpg" alt=""></div>
  <div class="meta"><span>Versione dell'app {VERSION}</span><span>Novembre 2026</span></div>
</section>
""")

add("""
<h1 style="break-before:auto">Indice</h1>
<div class="toc"><ol>
<li><span>1</span>Che cos'è Focus Stack<em>come funziona, che cosa serve</em></li>
<li><span>2</span>Installazione, avvio e aggiornamenti</li>
<li><span>3</span>L'interfaccia in breve<em>le cinque schede, la barra superiore e la guida</em></li>
<li><span>4</span>Collegare il focheggiatore e la fotocamera<em>impostazioni della Nikon D5600 e delle altre fotocamere</em></li>
<li><span>5</span>Il focheggiatore: posizione, movimenti, STOP<em>movimento continuo a tratti, la slitta che non avanza</em></li>
<li><span>6</span>Fotocamera, scatto di prova e live view</li>
<li><span>7</span>La sequenza di stacking<em>profili ottici, macro fotografica, più scatti per posizione, i file della pila,
calibrazione (dark, flat, esposizione), avanzamento da smartphone</em></li>
<li><span>8</span>Il visualizzatore<em>zoom, live view, autofocus su un punto, Ispettore</em></li>
<li><span>9</span>Fine corsa di sicurezza</li>
<li><span>10</span>Configurazione meccanica: i calcoli<em>risoluzione in µm per passo, misura di verifica, corsa, velocità, gioco</em></li>
<li><span>11</span>Scegliere il passo della sequenza<em>profondità di campo, numero di scatti, durata</em></li>
<li><span>12</span>Motore, comandi manuali, autofocus, aggiornamenti, temperatura</li>
<li><span>13</span>Una sessione tipo, passo per passo</li>
<li><span>14</span>Se qualcosa non va</li>
<li><span>15</span>Scorciatoie da tastiera</li>
</ol></div>
""")

# 1
add("""
<h1><span class="n">1</span>Che cos'è Focus Stack</h1>
<p class="lead">Focus Stack comanda dal Mac un focheggiatore motorizzato, montato sulla vite micrometrica del
microscopio o su una slitta macro, e una fotocamera collegata via USB. Esegue in automatico sequenze <b>sposta → attendi →
scatta</b>: decine di foto a fuochi diversi, pronte da fondere in un'unica immagine tutta a fuoco con
<b>Helicon Focus</b> (o un programma simile).</p>
<h2>Come funziona</h2>
<p>L'app Focus Stack avvia sul Mac un piccolo programma (il <i>server</i>) che parla con il focheggiatore
(una scheda Arduino con il firmware myFocuserPro2) e con la fotocamera. L'interfaccia si apre nella
<b>finestra dell'app</b>: è una pagina web servita all'indirizzo <code>http://localhost:8765</code>, raggiungibile solo
da questo Mac (si può aprire anche in un browser).</p>
<ul>
<li>Il <b>focheggiatore</b> fa girare la manopola della messa a fuoco con un motore passo-passo. Ogni
  <i>passo</i> del motore sposta il tavolino (o l'obiettivo) di una frazione di micrometro: quanta, lo
  calcola la <b>configurazione meccanica</b> (capitolo 10).</li>
<li>La <b>fotocamera</b> viene comandata con lo stesso protocollo che usano i programmi dei produttori:
  tempo di posa, ISO, formato, scatto, scaricamento delle foto e live view.</li>
<li>I <b>pulsanti fisici</b> del focheggiatore continuano a funzionare anche con l'app aperta.</li>
</ul>
<h2>Che cosa serve</h2>
<ul>
<li>Un Mac con macOS 13 o successivo (Intel) oppure macOS 14 o successivo (Apple Silicon).</li>
<li>Un focheggiatore <b>myFocuserPro2</b> (versione con driver DRV8825) oppure <b>Ardufocus</b> (circuito rev1 con
  DRV8825), collegato con il suo cavo USB e alimentato (12 V).</li>
<li>Una fotocamera Nikon, Canon o Sony con il cavo USB. In questa guida l'esempio è una <b>Nikon D5600</b>.</li>
<li>Al microscopio, un adattatore che proietti l'immagine sul sensore (fototubo, raccordo T2 o simile). In
  <b>macro fotografica</b>, un obiettivo macro (con eventuali tubi o lenti addizionali) e una slitta mossa dal
  focheggiatore.</li>
</ul>
<div class="box warn"><span class="t">Focheggiatori supportati</span>Focus Stack funziona con le schede
<b>myFocuserPro2</b> e <b>Ardufocus</b>, con il firmware incluso nell'app. Un myFocuserPro2 con il firmware originale si
collega subito e l'app propone di aggiornarlo con un clic. Un Ardufocus con il firmware originale (protocollo Moonlite)
invece non viene riconosciuto: la prima volta il firmware di Focus Stack va caricato a mano (istruzioni nel README su
github.com/teoteo/focus-stack); dopo, anche l'Ardufocus si aggiorna dall'app.</div>
<div class="box tip"><span class="t">Senza hardware</span>Nelle schede Focheggiatore e Fotocamera c'è la casella
<span class="ui">Simulatore</span>: permette di provare tutta l'app senza collegare niente. Le schermate di questa
guida sono state fatte così.</div>
""")

# 2
add("""
<h1><span class="n">2</span>Installazione, avvio e aggiornamenti</h1>
<h2>Prima installazione</h2>
<ol class="steps">
<li>Scarica <code>FocusStack-&lt;versione&gt;.zip</code> dalla pagina
  <b>github.com/teoteo/focus-stack/releases</b> e aprilo: compare l'app <b>Focus Stack</b>.</li>
<li>Trascina Focus Stack nella cartella <b>Applicazioni</b>, prima di aprirla.</li>
<li>Aprila. macOS avvisa che non può verificare lo sviluppatore, perché l'app non è firmata da Apple.
  Apri <b>Impostazioni di Sistema › Privacy e sicurezza</b>, scorri in basso e premi <b>Apri comunque</b>.
  Serve solo la prima volta.</li>
</ol>
<p>L'app contiene già tutto quello che le serve: non bisogna installare altro.</p>
<h2>Avvio e chiusura</h2>
<ul>
<li>All'avvio Focus Stack apre la sua finestra e resta nel Dock. Chiudere la finestra (<kbd>⌘W</kbd>) la
  nasconde soltanto: l'app resta aperta e un clic sull'icona nel Dock la riporta. Il visualizzatore e la guida si
  aprono in finestre separate; i link a siti esterni si aprono nel browser.</li>
<li>Per chiudere: <kbd>⌘Q</kbd> sull'app, oppure <span class="ui">Esci</span> dal menu dell'icona nel Dock.
  Se c'è una sequenza in corso l'app chiede conferma, la interrompe e ferma il motore.</li>
<li>Durante una pila o una serie di calibrazione l'icona nel Dock mostra una <b>barra di avanzamento</b>. Quando
  finisce, o si ferma per un errore, mentre stai usando un'altra app arriva una <b>notifica</b>: la prima volta
  macOS chiede il permesso.</li>
</ul>
<h2>Aggiornamenti</h2>
<p>All'avvio, e poi ogni 6 ore, l'app controlla se c'è una versione nuova. Se c'è, in alto compare una
barra con <span class="ui">Aggiorna e riavvia</span>: l'app scarica la nuova versione, si chiude e si riapre da
sola. Lo stesso controllo si fa a mano in <span class="ui">Configurazione › Aggiornamenti › Controlla ora</span>.</p>
<p>Anche il <b>firmware del focheggiatore</b> si aggiorna dall'app (capitolo 12): quando quello sulla
scheda è più vecchio di quello incluso nell'app, la stessa barra lo segnala. Conviene installarlo: la build 5,
per esempio, rende il movimento continuo senza soste e ferma da sola il motore se il Mac smette di comunicare (capitolo 12).</p>
<h2>Lingua</h2>
<p>L'app parla italiano, inglese, francese, tedesco e spagnolo. Con <span class="ui">Automatica (lingua del sistema)</span> segue la lingua di macOS,
e per le altre lingue usa l'inglese; in <span class="ui">Configurazione › Lingua</span> si può scegliere una lingua
fissa. La scelta vale per l'interfaccia, i messaggi e il registro, e questa guida esiste nelle stesse lingue.</p>
""")

# 3
add(f"""
<h1><span class="n">3</span>L'interfaccia in breve</h1>
<p>La pagina ha cinque schede, che si scelgono in alto:</p>
<ul>
<li><b>Sessione</b>: il lavoro al microscopio. Focheggiatore, sequenza, fotocamera e ultimo scatto.</li>
<li><b>Ottica</b>: i <b>profili</b> di obiettivo, filtro e illuminazione, per il microscopio o per la macro
  fotografica, che finiscono nei dati di ogni pila, e il calcolo della profondità di campo (capitoli 7.2, 7.3 e 11).</li>
<li><b>Calibrazione</b>: l'esposizione dei light e i frame di calibrazione (dark, flat, dark dei flat) per il
  software di fusione (capitolo 7.6).</li>
<li><b>Configurazione</b>: fine corsa, meccanica, comandi manuali, motore, avanzamento da smartphone, lingua,
  aggiornamenti e temperatura. Si regola una volta e poi si tocca di rado.</li>
<li><b>Registro</b>: l'elenco di tutto quello che è successo nella sessione, con l'ora. È il primo posto
  dove guardare se qualcosa non va.</li>
</ul>
{fig("sessione", layout="full", caption="La scheda Sessione: a sinistra il focheggiatore, al centro la sequenza, a destra fotocamera e ultimo scatto.")}
<h2>Barra superiore</h2>
{fig("barra-superiore", [
    "<b>Schede</b> Sessione, Ottica, Calibrazione, Configurazione e Registro.",
    "<b>Stato dei collegamenti</b>: Server, Focheggiatore e Fotocamera. Verde = collegato, grigio = scollegato, rosso = errore.",
    "<b>Temperatura</b> letta dalla sonda del focheggiatore.",
    "<b>?</b> apre questa <b>guida</b> sul capitolo della scheda aperta.",
    "<b>Tema</b> scuro o chiaro. Il tema scuro stanca meno durante le sessioni lunghe al microscopio.",
], layout="full below-marks", anchors={1: "b", 2: "b", 3: "b", 4: "b", 5: "b"})}
<p>Sotto la barra possono comparire due fasce: quella blu degli <b>aggiornamenti</b> e quella rossa di
<b>allarme</b>, per esempio quando i pulsanti fisici portano il focheggiatore oltre un fine corsa.</p>
<div class="box tip"><span class="t">La guida dentro l'app</span>Oltre al <b>?</b> in alto, quasi ogni card ha un piccolo
<b>?</b> accanto al titolo: apre questa guida direttamente sulla parte che spiega quella card. La guida ha un indice
e una ricerca (tasto <kbd>/</kbd>) e si apre sempre nella stessa finestra.</div>
""")

# 4
add(f"""
<h1><span class="n">4</span>Collegare il focheggiatore e la fotocamera</h1>
<h2>Focheggiatore</h2>
{fig("connessione-focheggiatore", [
    "<b>Porta seriale</b> del focheggiatore. Di solito si chiama <code>/dev/cu.usbserial-…</code> oppure <code>/dev/cu.wchusbserial…</code>; il nome cambia se usi un'altra presa USB del Mac.",
    "<b>Aggiorna l'elenco</b> delle porte, dopo aver collegato il cavo.",
    "<b>Simulatore</b>: un focheggiatore finto, per provare l'app.",
    "<b>Connetti</b>. All'apertura della porta l'Arduino si riavvia: il collegamento richiede 2–3 secondi.",
], layout="side narrow")}
<h2>Fotocamera</h2>
{fig("connessione-fotocamera", [
    "<b>Fotocamera</b>: lascia <i>Rilevamento automatico</i> oppure scegli il modello trovato.",
    "<b>Rileva</b> le fotocamere collegate.",
    "<b>Simulatore</b>: una fotocamera finta che genera immagini di prova.",
    "<b>Connetti</b>. Prima di collegarsi l'app chiude i servizi di macOS che si appropriano della fotocamera.",
], layout="side narrow")}
<p>All'apertura l'app <b>si ricollega da sola</b> al focheggiatore e alla fotocamera usati l'ultima volta, se sono
collegati al Mac: basta averli collegati una volta con <b>Connetti</b>. Il focheggiatore si ricollega solo se è lo stesso
adattatore USB (un altro dispositivo con lo stesso nome di porta non viene toccato) e collegarsi non muove il motore. Se
un collegamento non riesce resta una riga nel registro, e <b>Connetti</b> funziona come sempre.</p>
<h3>Impostazioni sulla fotocamera</h3>
{table(["Fotocamera", "Cosa impostare"], [
    ["<b>Nikon D5600</b> e altre Nikon", "Ghiera dei modi su <b>M</b> (manuale). Nel menu di riproduzione disattiva la <b>revisione immagine</b>. Spegni SnapBridge/Wi-Fi e Bluetooth, che possono occupare il collegamento. Tieni una scheda di memoria inserita e la batteria carica (o l'alimentatore EH-5/EP-5A)."],
    ["Canon", "Modo <b>M</b>. Lo scatto va nella memoria della fotocamera o sulla scheda secondo <i>Destinazione</i>. Per il ritardo dello specchio attiva il <b>blocco dello specchio</b> nel menu."],
    ["Sony", "Menu USB › <b>PC Remote</b>; modo <b>M</b>. Per scaricare le foto sul Mac imposta la destinazione su <b>Solo PC</b> (MENU › Impostazione › Impostazioni Remote PC › Destinazione salvataggio foto). Per il live view la fotocamera deve permetterlo in PC Remote."],
])}
<div class="box warn"><span class="t">Se la fotocamera non si collega</span>macOS prova a impossessarsi della
fotocamera appena la colleghi. L'app chiude quel servizio da sola; se non basta, chiudi <b>Foto</b>,
<b>Anteprima</b>, <b>Acquisizione Immagine</b>, NX Studio, EOS Utility e riprova. Scollegare e ricollegare il
cavo con la fotocamera accesa aiuta spesso.</div>
""")

# 5
add(f"""
<h1><span class="n">5</span>Il focheggiatore: posizione, movimenti, STOP</h1>
{fig("focheggiatore", [
    "<b>Stato</b>: Fermo, In movimento, Disconnesso.",
    "<b>Collegamento</b>: porta, versione del firmware e massimo del firmware (la posizione più alta ammessa). <span class='ui'>Disconnetti</span> libera la porta.",
    "<b>Posizione</b> in passi del motore e, sotto, in millimetri o micrometri (se la meccanica è configurata).",
    "<b>Fine corsa</b> impostati e distanza che resta, verso il campione, prima del fine corsa.",
    "<b>Barra della corsa</b>: vedi la figura qui sotto.",
    "<b>Ampiezza del passo</b> dei pulsanti Allontana/Avvicina: 1, 10, 100… passi. Le ampiezze disponibili si scelgono in Configurazione › Comandi manuali.",
    "Lo stesso spostamento <b>in micrometri</b>.",
    "<b>Allontana / Avvicina</b>: un clic sposta dell'ampiezza scelta. Tenendo premuto il motore continua ad avanzare, a tratti (capitolo 12), e al rilascio rallenta fino a fermarsi.",
    "<b>Vai alla posizione</b>: scrivi un numero di passi e premi Vai.",
    "<b>STOP</b>: ferma subito il motore e l'eventuale sequenza. Da tastiera: <kbd>Esc</kbd>. Dopo lo STOP il motore resta fermo finché non premi di nuovo un pulsante.",
])}
<h2>La barra della corsa</h2>
{fig("binario", [
    "<b>Zone tratteggiate rosse</b>: fuori dai fine corsa, vietate.",
    "<b>Fascia blu</b>: l'intervallo della sequenza, con una tacca per ogni scatto.",
    "<b>Linea bianca</b>: la posizione attuale.",
], layout="side narrow")}
<p>Sotto la barra: il fine corsa inferiore, la freccia che indica <b>da che parte sta il campione</b> e il
fine corsa superiore. “Avvicina” muove sempre verso il campione, qualunque sia il verso dei numeri: lo
si imposta in Configurazione › Fine corsa (capitolo 9).</p>
<div class="box tip"><span class="t">Tastiera</span><kbd>↑</kbd> allontana, <kbd>↓</kbd> avvicina: un tocco fa un
passo, il tasto tenuto premuto muove di continuo fino al rilascio (come i pulsanti). <kbd>⇧</kbd> insieme alla freccia moltiplica il passo per 10, i tasti numerici <kbd>1</kbd> <kbd>2</kbd>
<kbd>3</kbd>… scelgono l'ampiezza, <kbd>Esc</kbd> è lo STOP. Funzionano nella scheda Sessione anche
mentre guardi il live view.</div>
<div class="box warn"><span class="t">Pulsanti fisici</span>I pulsanti sul focheggiatore muovono il motore senza
passare dall'app. L'app li sorveglia e, se la posizione esce dai fine corsa, invia STOP e mostra un
allarme; per una protezione completa leggi il capitolo 9. Se li premi durante una sequenza, la sequenza va
in pausa.</div>
<div class="box warn"><span class="t">Se la slitta non avanza con i passi piccoli</span>Con <span class="ui">Alimentazione bobine
motore › Sempre quando connesso</span> spento (Configurazione › Motore) il motore, a ogni fermata, perde la forza che lo tiene in
posizione: il carico (peso della fotocamera, una molla, la cinghia) può riportarlo indietro. Il contatore dei passi avanza,
ma la slitta resta dov'è e una pila viene tutta sullo stesso piano. Durante la sequenza l'app alimenta le bobine da sola
(capitolo 12); per i movimenti a mano di pochi passi accendile, oppure controlla nel live view che l'immagine si sposti
davvero.</div>
""")

# 6
add(f"""
<h1><span class="n">6</span>Fotocamera, scatto di prova e live view</h1>
{fig("fotocamera", [
    "<b>Stato</b>: Pronta, Scatto…, Disconnessa.",
    "<b>Modello</b> collegato e <span class='ui'>Disconnetti</span>.",
    "<b>Tempo di posa</b> e <b>ISO</b>.",
    "<b>Diaframma</b> e <b>Formato</b> (RAW, JPEG…). Al microscopio, senza obiettivo sulla fotocamera, il diaframma di solito non c'è.",
    "<b>Destinazione</b>: memoria della fotocamera o scheda.",
    "<b>Posa B</b> in secondi: 0 usa il tempo di posa; un valore maggiore di 0 fa una posa B comandata dal Mac, per tempi oltre i 30 s.",
    "<b>Ritardo specchio</b> (reflex), da 0,5 a 2,5 s: attesa fra il sollevamento dello specchio e lo scatto, per far smorzare le vibrazioni. Sulla Nikon D5600 l'app usa il <i>ritardo di esposizione</i> della fotocamera.",
    "<b>Rileggi</b> le impostazioni dalla fotocamera. Dopo ogni modifica l'app rilegge il valore che la fotocamera ha accettato davvero.",
    "<b>Scatto di prova</b>: una foto alla posizione attuale, che compare in Ultimo scatto e nel visualizzatore.",
])}
<p>Con le <b>Sony</b> tempo di posa e ISO cambiano a scatti, come girando la ghiera: un valore lontano può richiedere
qualche secondo. Per la <b>A6400</b> il menu dell'ISO arriva a 102400, il massimo che accetta. Se la fotocamera non
accetta un valore entro 12 secondi, l'app lo segnala: scollega e ricollega il cavo USB, oppure spegni e riaccendi la
fotocamera.</p>
<h2>Ultimo scatto e live view</h2>
<div class="two">
{fig("ultimo-scatto", [
    "<b>● Live</b>: mostra l'immagine dal vivo della fotocamera.",
    "<b>Apri visualizzatore</b> in una finestra separata (capitolo 8).",
    "<b>Ultimo scatto</b>: un clic lo apre nel visualizzatore.",
    "Nome del file, posizione e temperatura al momento dello scatto.",
], layout="stack")}
{fig("live", [
    "<b>■ Ferma live</b> spegne il live view.",
    "Stato: <b>LIVE</b>, oppure <b>SCATTO…</b> durante uno scatto di prova.",
    "Modello della fotocamera. Doppio clic sull'immagine: schermo intero.",
], layout="stack")}
</div>
<p>Il live view arriva fino a 15 immagini al secondo ed è il modo più comodo per trovare il punto di
partenza e di arrivo della sequenza mentre muovi il focheggiatore con la tastiera. Quando parte la sequenza il
live resta acceso mentre il focheggiatore torna al punto di partenza, così puoi controllarlo; arrivato lì si mette in
pausa (lo specchio deve scendere e la fotocamera deve scattare come al solito) e al primo scatto si chiude: il
riquadro torna a mostrare l'ultimo scatto, anche nel visualizzatore. Finita la pila lo riaccendi con
<span class="ui">● Live</span>. Sulle reflex lo specchio resta sollevato finché il live è acceso. Il live acceso dalla
finestra principale parte anche nel visualizzatore, se è aperto; <span class="ui">■ Ferma live</span> lo spegne in
tutte e due le finestre. Con <span class="ui">◉ Scatto di prova</span> a live acceso, il riquadro mostra lo scatto e il
live riparte da solo appena muovi il focheggiatore, dall'app o dai suoi pulsanti.</p>
<div class="box tip"><span class="t">Per mettere a fuoco con precisione</span>Apri il live nel
<b>visualizzatore</b>: puoi ingrandire al 100% e oltre e spostarti sul dettaglio che ti interessa
(capitolo 8).</div>
""")

# 7
add(f"""
<h1><span class="n">7</span>La sequenza di stacking</h1>
<h2 style="margin-top:0">7.1 Impostare la sequenza</h2>
{fig("sequenza", [
    "<b>Stato</b>: Pronta, In corso, In pausa, Completata, Errore.",
    "<b>Nome della pila</b>: le foto vanno in una sottocartella <code>nome_data-ora</code>, con nomi <code>nome_0001</code>, <code>nome_0002</code>…",
    "<b>＋ Nuova pila</b>: finita una pila, prepara la successiva (lo stato torna Pronta). Anche con lo stesso nome, ogni pila va in una cartella nuova.",
    "<b>Cartella</b> della pila, sotto il nome: <code>…/nome_data-ora</code> nella cartella di salvataggio (passandoci sopra si vede il percorso intero). <span class='ui'>Scegli…</span> cambia la cartella di salvataggio con il pannello del Finder, <span class='ui'>Apri</span> la mostra nel Finder.",
    "<b>Inizio</b> e <b>Fine</b> in passi. <span class='ui'>⌖ qui</span> copia la posizione attuale.",
    "<b>Passo</b> fra uno scatto e il successivo, in passi del motore (capitolo 11).",
    "<b>Numero di scatti</b>. Se cambi Inizio, Fine o Passo si ricalcola il numero di scatti; se cambi il numero di scatti si ricalcola il passo. Quando il passo cambia da solo diventa arancione e mostra <span class='ui'>↺ era …</span>: un clic annulla la modifica.",
    "<b>Ottica e filtro (profilo)</b>: il profilo di obiettivo, filtro e illuminazione da scrivere nei dati della pila (7.2). <span class='ui'>Modifica</span> lo apre nella scheda Ottica, che passa da sola al profilo scelto qui (se non ha modifiche non salvate). Senza profilo la pila risulta «nessun filtro». Scegliere un profilo imposta anche il passo della pila salvato nel profilo (con «↺ era …» per tornare indietro) e, con un profilo macro che indica il diaframma, il diaframma della fotocamera; se poi diaframma o passo non coincidono, il riepilogo lo segnala.",
    "<b>Riepilogo</b>: scatti, escursione in passi e in µm, passo in µm e durata stimata. Un clic sul riepilogo (▶ a destra) mostra anche il profilo ottico usato e la calibrazione che verrà collegata alla pila. Se la sequenza esce dai fine corsa compare un avviso rosso e la sequenza non parte.",
    "<b>Attesa dopo il movimento</b>, nel riquadro richiudibile: tempo per far smorzare le vibrazioni prima dello scatto (1–3 s al microscopio).",
    "<b>Scatti per posizione</b>: quante foto fare a ogni posizione (predefinito 1). Con più scatti il software di fusione può farne la media e ridurre il rumore (7.4).",
    "<b>Pausa dopo lo scatto</b>: tempo per scrivere sulla scheda e ricaricare il flash.",
    "<b>Compensazione gioco</b>: prima del primo scatto il motore arretra di questi passi e poi avanza, così ogni scatto viene raggiunto dalla stessa direzione.",
    "<b>Modalità di scatto</b>: <i>Scarica sul Mac</i> (consigliata), <i>Solo sulla scheda</i>, <i>Solo trigger</i> (più veloce: imposta la destinazione su scheda).",
    "<b>Torna all'inizio</b> a fine sequenza.",
    "<b>Suono sul Mac a fine sequenza</b>: un suono chiaro se la pila è completata, uno grave se si è fermata per un errore o è andata in pausa da sola.",
    "<b>Preset</b>: salva e richiama le impostazioni della sequenza, per esempio uno per obiettivo.",
    "<b>Avanzamento</b>: scatti fatti sul totale, barra, tempo che resta; durante la pila sotto compaiono posizione e messaggi.",
    "<b>Avvia</b>, <b>Pausa</b>/<b>Riprendi</b> e <b>Interrompi</b>.",
    "<b>Apri</b>, accanto al contatore a fine sequenza: apre la cartella della pila, con le foto, <code>sequence.json</code> e <code>sequence.txt</code> (7.5).",
])}
<p>Attesa dopo il movimento, scatti per posizione, pausa dopo lo scatto, gioco, modalità, ritorno all'inizio e suono sono nel riquadro
richiudibile <span class="ui">Tempi, gioco e scatti per posizione</span>. Se le bobine del motore sono spente e
l'app non le alimenta durante la sequenza, sotto compare un avviso arancione (capitolo 12).</p>
<h2>Durante la sequenza</h2>
{fig("sequenza-in-corso", [
    "Lo stato diventa <b>In corso</b> (ambra).",
    "Scatti fatti sul totale, tempo stimato che resta e posizione attuale. Sulla barra della corsa le tacche degli scatti fatti cambiano colore.",
    "<b>Pausa</b> sospende dopo lo scatto in corso; <b>Interrompi</b> termina la sequenza. Lo <b>STOP</b> del focheggiatore ferma subito anche il motore.",
], layout="side narrow")}
<ul>
<li>Se premi i <b>pulsanti fisici</b> del focheggiatore, la sequenza va in pausa; alla ripresa torna alla
  posizione giusta e ripete lo scatto.</li>
<li><b>Se uno scatto non riesce</b> l'app riprova dopo 3 s; al secondo errore ricollega da sola la fotocamera e
  riprova ancora. Se non basta, la sequenza <b>va in pausa</b> (non si ferma) e il messaggio dice cosa controllare:
  sistema la fotocamera (batteria, cavo, scheda) e premi <span class="ui">Riprendi</span>. L'app ricollega la fotocamera,
  torna alla stessa posizione e ripete lo scatto; le foto continuano nella stessa cartella.</li>
<li><b>Se la fotocamera o il focheggiatore spariscono dall'USB</b> (cavo mosso, batteria, calo di alimentazione) la
  sequenza va in pausa, un avviso in alto lo segnala e l'app li ricollega da sola appena tornano: la pila riprende dallo
  stesso scatto. Aspetta te solo se il focheggiatore si è staccato durante un movimento e la posizione non torna: controlla
  la slitta e premi <span class="ui">Riprendi</span>.</li>
<li><b>Il Mac non va in stop</b> finché la sequenza è in corso: lo stop sospenderebbe l'USB e la fotocamera
  sparirebbe a metà pila. Lo schermo può spegnersi lo stesso. Attenzione: chiudendo il coperchio di un portatile
  senza monitor esterno il Mac va comunque in stop.</li>
<li>Se le bobine del motore sono spente a motore fermo, l'app le alimenta per tutta la pila e le rispegne dopo il
  ritorno all'inizio (capitolo 12).</li>
<li>I campi della sequenza sono bloccati finché la sequenza è in corso.</li>
<li>Ogni nuova foto arriva in Ultimo scatto e nel visualizzatore. Per seguire la pila lontano dal Mac c'è
  l'avanzamento da smartphone (7.7).</li>
</ul>

<h2>7.2 Ottica e filtro: i profili</h2>
<p>Il software di fusione lavora meglio se sa con che cosa sono state fatte le foto: con l'ingrandimento e il pixel
del sensore può dare la mappa di profondità e la vista 3D in micrometri veri. Questi dati si salvano nella scheda
<b>Ottica</b> come <b>profili</b> con un nome, uno per ogni combinazione di obiettivo, filtro e illuminazione
(per esempio «10× GFP», «4× campo chiaro»), e si scelgono nella sequenza (numero 8 della figura sopra). Ogni profilo
è di tipo <b>Microscopio</b> oppure <b>Macro fotografica</b> (7.3). Nella figura, un profilo per microscopio: un
obiettivo 10× con il cambio d'ingrandimento Optovar 1,6× e la fotocamera su un raccordo T2 senza lenti.</p>
{fig("ottica", [
    "<b>Profilo da modificare</b>: sceglilo per caricarne i valori; <i>— nuovo profilo —</i> parte da un modulo vuoto.",
    "<b>Salva come nuovo profilo…</b>, nella barra che compare in alto: chiede un nome e salva una copia, lasciando com'è il profilo di partenza.",
    "<b>Elimina profilo</b>, dopo una conferma. <b>Rinomina…</b> cambia il nome anche nella sequenza e nei flat della libreria di calibrazione.",
    "<b>Tipo di ottica</b>, le due schede in cima al pannello Ottica, che cambiano i campi sotto: <i>Microscopio</i> (obiettivo con ingrandimento e NA incisi) oppure <i>Macro fotografica</i> (obiettivo fotografico, tubi e lenti addizionali, 7.3).",
    "<b>Pixel del sensore</b> (pixel pitch) in µm. Nikon D5600: <b>3,9 µm</b> (23,5 mm ÷ 6000 pixel). Si trova nella scheda tecnica della fotocamera, su <b>digicamdb.com</b> (fotocamere fotografiche) o nel database dei sensori di <b>AstroBin</b> (camere dedicate, cercando per esempio IMX571).",
    "<b>Adattatore / oculare di proiezione</b> fra il microscopio e la fotocamera: nome e fattore, per esempio un adattatore C-mount 0,5× o 0,63×, un fotoculare 2,5×, un raccordo T2 senza lenti 1×. Vuoto = 1×.",
    "<b>Cambio d'ingrandimento intermedio</b>, se lo stativo ce l'ha: nome e fattore, per esempio <i>Optovar</i> 1,25×, 1,6× o 2×. Vuoto = 1×.",
    "<b>Obiettivo</b>: un nome libero, come è inciso sull'obiettivo.",
    "<b>Ingrandimento dell'obiettivo</b>: il primo numero inciso sull'obiettivo (<b>10</b>×/0,25).",
    "<b>Apertura numerica (NA)</b>: il secondo numero inciso sull'obiettivo (10×/<b>0,25</b>).",
    "<b>Immersione</b>: aria, acqua, olio, glicerina o silicone.",
    "<b>µm per pixel sul campione, misurati</b> con un micrometro oggetto: se c'è, vale più del calcolo.",
    "<b>Ingrandimento sul sensore</b> = obiettivo × cambio intermedio × adattatore (qui 10 × 1,6 × 1 = 16×) e <b>scala sul campione</b>: il valore misurato oppure pixel del sensore ÷ ingrandimento. Con la misura compare anche l'<b>ingrandimento reale</b> (pixel del sensore ÷ µm per pixel misurati), che comprende ciò che la catena non dice, come la distanza del sensore o il tubo foto; se lo scarto è grande, accanto all'adattatore compare il fattore <i>suggerito dalla misura</i>: un clic lo scrive nel campo.",
    "<b>Filtro</b>: <i>Non indicato</i> (non si sa), <i>Nessun filtro</i> oppure <i>Filtro montato</i>.",
    "<b>Nome</b> e <b>tipo</b> del filtro: passa banda, long pass, short pass, neutro, polarizzatore, altro.",
    "<b>Centro</b> e <b>larghezza di banda</b> in nm per un passa banda; per long pass e short pass la lunghezza d'onda di taglio.",
    "<b>Illuminazione</b> (testo libero, con suggerimenti), <b>intensità</b> in % e <b>temperatura di colore</b> in K (per esempio 4000 K per una luce neutra).",
    "<b>Note</b> libere, che finiscono nei dati della pila.",
    "<b>Salva profilo</b>, nella barra <i>Modifiche non salvate</i> che compare in alto appena cambi un valore, con <b>Annulla</b> (torna al profilo salvato): sovrascrive il profilo scelto; se è nuovo chiede il nome.",
    "Il <b>profilo</b> aperto; in ambra se ci sono modifiche non salvate.",
    "<b>Indice</b> delle sezioni, con la ricerca: un clic porta alla sezione. Con Microscopio o Macro mostra solo le sezioni di quel tipo.",
    "<b>Riepilogo</b>, sempre in vista mentre scrivi: ingrandimento sul sensore, scala sul campione (misurata o calcolata, con lo scarto), profondità di campo e passo consigliato.",
], layout="full")}
<p>Un campo vuoto vuol dire «non indicato» e non viene scritto. Se nella sequenza non scegli nessun profilo, la pila
risulta fatta <b>senza filtro</b> e senza dati ottici. Gli stessi valori di NA, ingrandimento e pixel servono anche al
calcolo della profondità di campo (capitolo 11). Ricorda di cambiare profilo quando cambi obiettivo o filtro: il
riepilogo della sequenza mostra sempre quello che verrà scritto.</p>

<h2>7.3 Macro fotografica</h2>
<p>Con il tipo <span class="ui">Macro fotografica</span> il profilo descrive un obiettivo fotografico invece di un
obiettivo da microscopio. L'app ne ricava l'ingrandimento sul sensore, il diaframma effettivo e una NA equivalente,
che servono alla scala in µm e alla profondità di campo esattamente come al microscopio.</p>
{fig("ottica-macro", [
    "<b>Macro fotografica</b>: mostra i campi dell'obiettivo fotografico al posto di quelli del microscopio.",
    "<b>Cerca nel database</b>: scrivi parte del nome (per esempio «90 macro») e scegli l'obiettivo. Il database è quello di <b>Lensfun</b> (1162 obiettivi), più alcune macro dedicate che Lensfun non ha (Canon MP-E 65, Laowa 25/90/100, OM 90) e il tuo elenco personale.",
    "<b>Marca</b> e <b>modello</b>: compilati dalla ricerca, oppure scritti a mano.",
    "<b>Focale</b> e <b>diaframma più aperto</b>. Con uno zoom indica la focale usata.",
    "<b>＋ Aggiungi al mio elenco</b>: salva un obiettivo che il database non ha, per ritrovarlo nella ricerca.",
    "<b>Rapporto di riproduzione dell'obiettivo</b>, letto sulla sua scala alla distanza di messa a fuoco usata: 1 = 1:1, 0,5 = 1:2, 0 = a fuoco all'infinito.",
    "<b>Diaframma impostato</b> sull'obiettivo.",
    "<b>Tubi di prolunga / soffietto</b>: la lunghezza totale aggiunta fra obiettivo e fotocamera, in mm.",
    "<b>Lenti addizionali</b> davanti all'obiettivo (Raynox e simili), fino a 3, con la loro potenza in diottrie.",
    "<b>Risultato</b>: ingrandimento sul sensore, diaframma effettivo, NA equivalente e scala sul campione in µm per pixel.",
], layout="full")}
<p>I conti sono quelli delle ottiche fotografiche ravvicinate, con <i>f</i> = focale, <i>m₀</i> = rapporto
dell'obiettivo, <i>e</i> = tubi in mm, <i>D</i> = diottrie delle lenti addizionali e <i>N</i> = diaframma impostato:</p>
<div class="formula">m₁ = m₀ + {frac("e", "f")} &nbsp;&nbsp;&nbsp; ingrandimento m = m₁ + {frac("ΣD", "1000")} · f · (1 + m₁)
<span class="lbl">diaframma effettivo = N · (1 + m₁) &nbsp;·&nbsp; NA equivalente = {frac("m", "2 · N · (1 + m₁)")}</span></div>
<div class="calc">Esempio: obiettivo 90 mm macro a 1:2 (m₀ = 0,5), f/8, nessun tubo, lente addizionale da +8 diottrie
m₁ = 0,5 + 0 = 0,5
m  = 0,5 + 8 ÷ 1000 × 90 × (1 + 0,5) = 0,5 + 1,08 = <b>1,58×</b>
diaframma effettivo = 8 × 1,5 = <b>f/12</b>      NA equivalente = 1,58 ÷ (2 × 8 × 1,5) = <b>0,066</b>
con un sensore da 3,9 µm: 3,9 ÷ 1,58 = <b>2,47 µm per pixel</b> sul campione</div>
<p>Come al microscopio, un valore misurato con un righello millimetrato (campo <span class="ui">µm per pixel sul campione,
misurati</span>) ha la precedenza sul calcolo, che con le lenti addizionali è solo una stima. In macro la profondità di
campo è spesso di decine o centinaia di µm: se un passo della slitta risulta più lungo del passo consigliato, la scheda
Ottica lo segnala e suggerisce il microstep adatto (capitolo 10.2).</p>

<h2>7.4 Più scatti per posizione</h2>
<p>Con <span class="ui">Scatti per posizione</span> maggiore di 1 la fotocamera scatta più volte a ogni posizione,
senza muovere il motore fra uno scatto e l'altro: l'attesa contro le vibrazioni si fa solo dopo il movimento, fra
gli scatti c'è solo la pausa dopo lo scatto. Il software di fusione ne fa la media: con 4 scatti il rumore si
dimezza. I file si chiamano <code>stack_0001_1</code>, <code>stack_0001_2</code>…; con un solo scatto restano
<code>stack_0001</code>, <code>stack_0002</code>… Il riepilogo mostra posizioni × scatti e la durata giusta.</p>

<h2>7.5 I file della pila</h2>
<p>Nella cartella della pila, accanto alle foto, l'app scrive due file. Li riscrive dopo ogni scatto, quindi sono
validi anche se la sequenza viene interrotta. Le foto non vengono mai modificate.</p>
<ul>
<li><code>sequence.json</code>: tutti i dati per il <b>software di fusione</b>: posizione di ogni scatto in passi
  e in µm, ora, temperatura, guida, fotocamera, profilo ottico (microscopio o macro), filtro, illuminazione e i set di
  calibrazione adatti (7.6). Il formato è descritto in <code>docs/sequence-json.md</code> su GitHub.</li>
<li><code>sequence.txt</code>: un <b>riepilogo da leggere</b>, nella lingua dell'app. Per esempio:</li>
</ul>
<div class="calc long">{SEQ_TXT}</div>

<h2>7.6 Calibrazione: esposizione, dark e flat</h2>
<p>La scheda <b>Calibrazione</b> prepara quello che serve al software di fusione per correggere le foto: un tempo di
posa giusto per la pila e i <b>frame di calibrazione</b>. I livelli si misurano sui <b>RAW veri</b>, senza conversione
del colore, con <i>fs-rawstat</i>, un piccolo programma incluso nell'app e basato su LibRaw; i pixel bruciati si
riconoscono canale per canale. Con il simulatore i livelli sono solo una stima.</p>
<h3>Esposizione dei light</h3>
{fig("calibrazione-esposizione", [
    "<b>Misura su</b>: <i>Luci</i> (il 99,5° percentile, cioè le parti più chiare), <i>Luci forti</i> (99,9°), <i>Punti più chiari</i> (99,99°) oppure <i>Media</i>. Più alto è il percentile, più si proteggono riflessi e punti chiari, ma il soggetto viene più scuro.",
    "<b>Livello obiettivo</b> in % della saturazione del sensore, per esempio 85% sulle luci.",
    "<b>Calcola e imposta il tempo</b>: l'app fa qualche foto di prova, misura i RAW e imposta il tempo di posa, preferendo i tempi senza pixel bruciati. ISO e diaframma restano quelli impostati.",
    "<b>Risultato</b>: tempo scelto, livello misurato e pixel bruciati.",
], layout="side")}
<p>Porta il focheggiatore a metà della pila e accendi l'illuminazione come per la sequenza. L'esposizione si
calcola <b>una volta, prima della pila</b>: cambiarla fra un piano e l'altro renderebbe diversa la luminosità dei
fotogrammi.</p>
<p><b>Verifica in altri punti.</b> Un riflesso sfocato a metà pila è più debole di quando va a fuoco. Dopo il calcolo porta
il focheggiatore dove il riflesso o il punto più chiaro è a fuoco e premi <span class="ui">Verifica in questo punto</span>:
se lì le luci superano l'obiettivo il tempo si accorcia, altrimenti resta quello. Si può ripetere in più punti; vale il più
chiaro.</p>
<p><b>Pixel saturi.</b> Dopo ogni misura la scheda mostra, per ogni canale, quanti pixel sono già saturi nel RAW e quanto è
chiaro il pixel più chiaro. Pochi pixel isolati possono essere pixel difettosi del sensore; se sono di più, scegli una
misura più severa o un livello più basso. Il risultato va anche nel <i>sequence.json</i> delle pile scattate con la stessa
fotocamera, ISO, diaframma e tempo.</p>
<h3>Frame di calibrazione</h3>
{fig("calibrazione-frame", [
    "<b>Tipo</b>: <i>Dark</i> (tappo sull'obiettivo, stessi ISO e tempo dei light: rumore termico e pixel caldi), <i>Flat</i> (campo illuminato in modo uniforme, stessa ottica e diaframma: vignettatura e polvere) o <i>Dark dei flat</i> (tappo, stessi ISO e tempo dei flat).",
    "<b>Fotogrammi</b> da scattare, per esempio 16.",
    "<b>Livello dei flat</b> in % della saturazione, per esempio 50%: il tempo di posa lo trova l'app.",
    "<b>Avanzamento</b>: fotogrammi fatti e livello misurato.",
    "<b>Scatta i frame</b> e <b>Interrompi</b>.",
], layout="side")}
<ul>
<li><b>Dark</b>: tappo sull'obiettivo e oculare del mirino coperto, stessi ISO e tempo di posa (o posa B) dei light,
  possibilmente alla stessa temperatura.</li>
<li><b>Flat</b>: campo illuminato in modo uniforme (un vetrino vuoto, un diffusore), con lo stesso profilo ottico e lo
  stesso diaframma della pila: correggono vignettatura e polvere solo se l'ottica è la stessa.</li>
<li><b>Dark dei flat</b>: subito dopo i flat, con il tappo: l'app usa da sola ISO e tempo dei flat più recenti.</li>
</ul>
<h3>Come li usa la fusione</h3>
<p>Focus Stack scatta i frame e li indica nel <code>sequence.json</code> della pila; la correzione la fa il software di
fusione (per esempio Focus Fusion) su ogni fotogramma, prima di allinearlo. Il dark si <b>sottrae</b>: toglie il
rumore termico e i pixel caldi. Il flat <b>divide</b>: riporta la luce dove la vignettatura e le ombre della polvere
l'avevano tolta.</p>
{calib_diagram(CALIB_LABELS)}
{fig("calibrazione-esempio", [
    '<b>Flat normalizzato</b> F, con il contrasto accentuato: gli angoli ricevono il 70% della luce del centro e ogni puntino è un granello di polvere sul sensore.',
    "<b>Uno scatto della pila</b> così com'è: lo sfondo scurisce verso gli angoli (64% del centro) e la stessa macchia di polvere si vede sul fondo (riquadro ingrandito 4×).",
    '<b>Lo stesso scatto corretto</b>, (I − D) ÷ F, con la stessa resa: angoli al 94% del centro e macchia sparita.',
], layout="full", caption='Una matita: Sony A6400 con 70-350 mm a 350 mm, lente addizionale +8 diottrie, f/20, ISO 400, 1/20 s; 10 flat, 10 dark e 10 dark dei flat.')}
<h3>La libreria di calibrazione</h3>
{fig("calibrazione-libreria", [
    "<b>Cartella</b> della libreria: <code>_calibrazione</code> dentro la cartella delle pile. <span class='ui'>Apri nel Finder</span> la mostra.",
    "<b>Set adatti</b> a una pila avviata adesso, con la fotocamera e le impostazioni attuali.",
    "<b>Tabella dei set</b>: tipo, data, fotocamera, ISO, tempo, profilo ottico, fotogrammi, livello medio e temperatura. <span class='ui'>Elimina</span> sposta il set nel Cestino del Mac (recuperabile dal Finder). Con le caselle davanti al tipo ne scegli più d'uno (quella in testa li seleziona tutti) e li elimini insieme con <span class='ui'>Elimina selezionati</span>: per sicurezza va scritta la parola ELIMINA.",
], layout="full")}
<p>Ogni set ha la sua cartella con i fotogrammi e un <code>calibration.json</code> (formato in
<code>docs/calibration-json.md</code>). All'avvio di una pila, <code>sequence.json</code> indica i set più recenti
adatti: per i dark stessa fotocamera, ISO e tempo; per i flat anche lo stesso profilo ottico. I fotogrammi non vengono
copiati. È la stessa libreria che usa <b>Focus Fusion</b>, che ci salva accanto i suoi «master».</p>
<p><b>Fotogrammi diversi dagli altri.</b> Un set va bene solo se i fotogrammi si somigliano: un flat scattato dopo che la
luce si è spenta o è cambiata, o un dark con il tappo tolto, rovina la media. Durante la serie l'app confronta ogni
fotogramma con quelli già fatti e, se è molto diverso (flat oltre ±10 % dal livello degli altri, dark più chiari di
oltre un punto), lo dice subito nella card e nel Registro, quando ti puoi ancora fermare. Nella tabella il set mostra
accanto al numero di fotogrammi ⚠ e quanti sono (passando sopra, quali); anche i riepiloghi lo segnalano. Conviene
rifare il set: i fotogrammi restano nella cartella, segnati in <code>calibration.json</code>.</p>

<p>A destra, il <b>riepilogo</b> resta in vista mentre lavori nella scheda.</p>
{fig("calibrazione-riepilogo", [
    "<b>Per la prossima pila</b>: per dark, flat e dark dei flat, ✓ con la data del set che verrebbe usato, oppure <i>manca</i> in arancione. Se manca un set, un pallino arancione compare anche accanto a <i>Libreria</i> nell'indice.",
    "<b>Temperatura</b> attuale della sonda.",
    "Andamento degli <b>ultimi 60 minuti</b>: confrontalo con la temperatura dei dark nella tabella.",
    "<b>Sensore</b>: gamma dinamica attesa all'ISO impostato, con il grafico (punti verdi gli ISO consigliati, cerchiato quello attuale). Compare dopo l'analisi del sensore.",
], layout="side narrow")}

<h3>Analisi del sensore</h3>
<p>Una volta per fotocamera, la procedura <b>Calibrazione › Sensore › Analisi del sensore</b> misura come si comporta il
sensore a ogni ISO: <b>guadagno</b> (quanti elettroni vale un'unità del RAW), <b>rumore di lettura</b>, <b>pieno
pozzetto</b> (quanta luce raccoglie un pixel prima di saturare) e <b>gamma dinamica</b> in stop. Per 19 ISO ci vogliono
circa 20 minuti.</p>
<ol>
<li><b>Prepara</b>: davanti all'obiettivo il diffusore illuminato, come per i flat; fotocamera in RAW e messa a fuoco
  manuale. Scegli l'intervallo di ISO (da 100 a 6400 a terzi di stop è un buon inizio) e quanti scatti per ISO (2 bastano).</li>
<li><b>Flat</b>: per ogni ISO l'app trova il tempo per un flat al 50% e scatta. Gli ISO che la fotocamera rifiuta compaiono barrati.</li>
<li><b>Tappo</b>: l'app si ferma e chiede di mettere il tappo; poi premi <i>Ho messo il tappo: scatta i dark</i>.</li>
<li><b>Dark</b>: stessi ISO e tempi, al buio.</li>
<li><b>Risultato</b>: due grafici, gamma dinamica e rumore di lettura per ISO, e gli ISO consigliati.</li>
</ol>
{fig("calibrazione-sensore", [
    '<b>Passi</b> della procedura: quello in corso in blu, quelli fatti con la spunta.',
    "<b>Grafici</b> di gamma dinamica e rumore di lettura per ISO: punti verdi gli ISO consigliati, cerchiato l'ISO impostato sulla fotocamera, fascia grigia e linea tratteggiata gli ISO non affidabili.",
    '<b>Consigliato</b>, <b>Consigliato con poca luce</b> e <b>Da evitare</b>, ognuno con il perché.',
    '<b>Tabella</b>: per ogni ISO il tempo dei flat, la gamma, il rumore, il pieno pozzetto e il guadagno.',
    "<b>Esporta CSV</b> salva la tabella in Download; <b>Rifai l'analisi</b> riparte dalla preparazione.",
], layout="full")}
<figure class="shot">{sensor_chart(SENSOR_LABELS)}<figcaption>Analisi del sensore di una Sony A6400: 19 ISO da 100 a 102400, 2 flat e 2 dark ciascuno. Cerchiato ISO 400.</figcaption></figure>
<p>Come si legge, con l'esempio di una Sony A6400. ISO 100 ha la gamma più ampia, 13,3 stop, perché raccoglie più luce.
A ISO 400 il sensore passa a un secondo guadagno e il rumore di lettura scende da 3 a 1,2 elettroni: 12,9 stop con tempi
quattro volte più brevi. Da lì in su il rumore non scende più e ogni raddoppio di ISO toglie uno stop: se manca luce
conviene restare a 400 e schiarire dopo. Gli ISO da 160 a 320 danno meno gamma di ISO 400 con tempi più lunghi: meglio
evitarli. Oltre 3200 la fotocamera filtra il rumore già nel RAW, e quei valori sono segnati come non affidabili.</p>
<p>Il risultato si salva come <b>profilo del sensore</b> della fotocamera, in <code>_calibrazione/_sensore</code>. Il riepilogo
della Calibrazione e quello della sequenza (aprendone i dettagli) mostrano la gamma dinamica attesa all'ISO impostato, con il punto sul grafico;
ogni pila scrive nel suo <code>sequence.json</code> i valori del suo ISO (<code>"sensor"</code>), che Focus Fusion può usare.
I fotogrammi dell'analisi stanno nella stessa cartella, fuori dalla libreria dei set, e non vengono mai scelti per una
pila. Rifai l'analisi se cambi fotocamera o ne aggiorni il firmware.</p>

<h2>7.7 Avanzamento da smartphone</h2>
<p>Per seguire una pila lunga lontano dal Mac, in <span class="ui">Configurazione › Avanzamento da smartphone</span> si
attiva una pagina <b>di sola lettura</b> sulla rete locale.</p>
{fig("smartphone", [
    "<b>Mostra l'avanzamento sulla rete locale</b>: accende la pagina (spenta finché non la attivi).",
    "<b>Codice QR</b>: inquadralo con la fotocamera dello smartphone, che deve essere sulla stessa rete Wi-Fi del Mac.",
    "<b>Nuovo link</b>: cambia il codice del link; quello vecchio smette di funzionare.",
], layout="side")}
{fig("smartphone-pagina", [
    "Nome della pila, stato, scatti fatti, tempo che resta e ora di fine prevista.",
    "<b>Avvisami con un suono a fine sequenza</b>: lo smartphone suona (e su Android vibra) quando la pila finisce, si ferma per un errore o va in pausa da sola; finché il suono è attivo lo schermo resta acceso.",
    "<b>Mostra / Aggiorna l'ultimo scatto</b>: l'ultima foto, a tutta larghezza.",
    "L'ultimo scatto: allarga con due dita, trascina o tocca due volte per ingrandire. Ingrandendo si carica un dettaglio ad alta risoluzione; lo zoom resta passando allo scatto successivo, per confrontare la stessa zona. <span class='ui'>Adatta</span> torna all'immagine intera.",
], layout="side narrow", width="70%")}
<p>Dalla pagina <b>non si comanda nulla</b> e senza il codice del link non si vede niente. La prima volta macOS chiede se
consentire le connessioni in entrata: rispondi <b>Consenti</b>. Per il suono, tieni la pagina aperta in primo piano:
finché il suono è attivo la pagina tiene acceso lo schermo. Se il telefono si blocca lo stesso, imposta il blocco
automatico su <b>Mai</b> mentre aspetti (iPhone: Impostazioni › Schermo e luminosità › Blocco automatico): un telefono
bloccato sospende le pagine web e il suono non arriva.</p>
""")

# 8
add(f"""
<h1><span class="n">8</span>Il visualizzatore</h1>
<p>Si apre con <span class="ui">Apri visualizzatore ↗</span> o con un clic sull'ultimo scatto, in una finestra
separata. Con due monitor si apre da solo sull'altro, a tutto schermo; si può disattivare in
<span class="ui">Configurazione › Visualizzatore</span>. Mostra le foto a piena risoluzione (anche i RAW, convertiti
al volo) con zoom e spostamento, e il live view della fotocamera.</p>
{fig("visualizzatore", [
    "<b>◀ ▶</b> scatto precedente e successivo (frecce <kbd>←</kbd> <kbd>→</kbd>).",
    "<b>Contatore della pila</b>: durante la sequenza l'ultimo scatto fatto sul totale (per esempio 75/115, <i>in corso</i>), poi <i>completata</i>; con gli scatti di prova, quanti sono. Accanto il nome del file e, sotto, numero dello scatto, posizione, temperatura e ora. Durante la pila una linea azzurra sul bordo superiore della finestra mostra l'avanzamento.",
    "<b>● Live</b> (<kbd>L</kbd>): il live view nella stessa finestra, con zoom e spostamento.",
    "<b>Zoom</b> − e + (<kbd>−</kbd> <kbd>+</kbd>) e livello di ingrandimento.",
    "<b>Adatta</b> (<kbd>0</kbd>), <b>100%</b> (<kbd>1</kbd>: un pixel del sensore = un pixel dello schermo), <b>Reset</b> (<kbd>R</kbd>).",
    "<b>Segui ultimo</b> (<kbd>U</kbd>): mostra da solo ogni nuovo scatto. Come i due pulsanti seguenti è un'icona, evidenziata quando è attiva; all'apertura è attivo.",
    "<b>Blocca vista</b> (<kbd>K</kbd>): cambiando scatto mantiene zoom e posizione, per confrontare la messa a fuoco nello stesso punto. Attivo all'apertura.",
    "<b>Guide di composizione</b> (<kbd>G</kbd>): a ogni clic terzi, incrocio al centro, terzi e centro, nessuna. Linee di 1 pixel che seguono zoom e spostamento; funzionano anche nel live view.",
    "<b>Ispettore</b> (<kbd>I</kbd>): zone a fuoco, zebra e falsi colori, istogramma, forma d'onda, valori sotto il puntatore, vista capovolta o su un solo canale (vedi sotto). Aperto all'apertura del visualizzatore.",
    "<b>Schermo intero</b> (<kbd>F</kbd>).",
    "<b>?</b>: questa guida, al capitolo del visualizzatore.",
    "<b>Miniature</b>: un clic apre lo scatto. <i>P</i> = scatto di prova, <i>C</i> = frame di calibrazione, <i>E</i> = foto per l'esposizione, <i>AF</i> = scatti dell'autofocus, i numeri sono gli scatti della sequenza. La striscia mostra solo la sequenza in corso o l'ultima: all'avvio di una sequenza si svuota, e il primo scatto di prova fatto dopo ne inizia una nuova. I file restano nella cartella.",
    "<b>Svuota</b>, in fondo a destra nella striscia delle miniature quando ci sono scatti: ricomincia da capo. Gli scatti escono dal visualizzatore e la sequenza torna Pronta; i file restano nella cartella.",
], layout="full", anchors={n: "bb" if n in (7, 9, 11) else "b" for n in range(1, 12)})}
<p>Con il mouse: trascina per spostare l'immagine, rotella (o pizzico sul trackpad) per lo zoom centrato
sul cursore, doppio clic per passare da “adatta” al 100% e viceversa. Oltre il 150% i pixel restano netti,
senza sfocatura.</p>
{fig("visualizzatore-live", [
    "<b>■ Ferma live</b> torna alle foto; anche ◀ ▶ o un clic su una miniatura escono dal live.",
    "Stato del live: LIVE, SCATTO…, IN PAUSA durante la sequenza.",
], layout="full", anchors={1: "b"}, caption="Il live view nel visualizzatore, qui con il simulatore a fuoco (la scacchiera è nitida). Al 100% il live view ha la risoluzione dell'anteprima della fotocamera, più bassa di quella delle foto.")}
<h2>Autofocus su un punto</h2>
<p>L'autofocus trova da solo la posizione del focheggiatore in cui un dettaglio scelto è più nitido: un marker, un
pelo, il bordo di una struttura. Serve per esempio a fissare con precisione l'inizio o la fine della pila.</p>
<ol class="steps">
<li>Premi <span class="ui">⌖ Autofocus</span> (tasto <kbd>A</kbd>) e fai clic sul dettaglio: compare un quadrato azzurro,
  l'area misurata. Il lato si cambia con il cursore <b>Area</b> o con <kbd>[</kbd> <kbd>]</kbd>; un altro clic sposta il
  quadrato. Trascinare e lo zoom funzionano come sempre.</li>
<li>Scegli il <b>modo</b> (Veloce, Preciso o Scatti veri) e controlla la <b>corsa</b>: la barra e la riga sotto dicono
  quanto si muoverà il focheggiatore e fin dove arriverà verso il campione. Poi premi <span class="ui">Avvia</span>: il
  focheggiatore si muove nella stessa direzione della pila e la curva della nitidezza si allunga di un punto per volta.</li>
<li>Alla fine il focheggiatore torna sulla posizione più nitida: passa prima oltre, della <b>sovracorsa</b>, e ci arriva
  nello stesso verso della scansione, così il gioco della meccanica non sposta il fuoco. Poi fa uno <b>scatto di
  verifica</b>, il rombo verde sul grafico. Nella riga sotto, <span class="ui">Usa il fuoco come</span>
  <span class="ui">Inizio pila</span> o <span class="ui">Fine pila</span> scrive la posizione nella sequenza, nella finestra principale.</li>
</ol>
{fig("visualizzatore-autofocus", [
    "<b>⌖ Autofocus</b> (<kbd>A</kbd>): apre il pannello; il clic sull'immagine sceglie l'area. <kbd>Esc</kbd> lo chiude. Il pannello si sposta trascinando la barra del titolo; doppio clic sulla barra: torna nell'angolo.",
    "<b>Area misurata</b>: tratteggiata durante l'autofocus. Resta sullo stesso punto anche cambiando scatto o passando al live. Con <i>Segue il soggetto</i> si sposta insieme al soggetto durante la misura.",
    "<b>Modo</b>: <i>Veloce</i>, <i>Preciso</i> (predefinito) o <i>Scatti veri</i>; sotto, che cosa farà. <b>Ricerca ampia</b> la accende per quando l'immagine è tutta sfocata. <b>Area</b>: lato del quadrato in pixel del sensore. La <b>barra della corsa</b> va da − a + l'escursione massima attorno alla partenza: in chiaro la corsa prevista, più scuro il tratto già percorso, la linea è la posizione attuale. Accanto, due icone: <b>Area fissa</b> misura sempre lo stesso punto dell'immagine, <b>Segue il soggetto</b> sposta l'area con il soggetto quando l'immagine scorre mentre il fuoco cambia (vedi sotto).",
    "<b>Curva della nitidezza</b>: un punto per misura, in orizzontale la posizione del focheggiatore; sotto, il passo. Le passate precedenti restano più tenui sotto quella in corso, e il grafico si ingrandisce sulla zona della passata fine. I quadrati arancioni sono gli scatti veri di conferma, la linea verde la posizione scelta, il rombo verde lo scatto di verifica. Con il puntatore su un punto si leggono posizione e nitidezza (in % del massimo).",
    "<b>Stato</b>: passata, scatto in corso e posizione, poi il risultato con la verifica e la larghezza del picco, oppure il motivo per cui non ha trovato il fuoco.",
    "<b>Rifai</b> e, sotto, <b>Usa il fuoco come Inizio pila / Fine pila</b>, finché il focheggiatore resta sulla posizione trovata. <b>Rifai</b> ripete l'autofocus; un clic su un altro punto sposta l'area senza chiudere il pannello. Durante la misura c'è <b>Ferma</b>.",
], layout="full", anchors={6: "r"})}
<p>A ogni scatto l'app misura quanto sono netti i bordi dentro l'area (il gradiente della luminosità, diviso per la
luminosità media, così non conta l'esposizione). Lontano dal fuoco la curva è piatta, vicino sale in un picco
stretto: l'app adatta una curva ai punti attorno al massimo, quindi la posizione trovata può cadere anche fra due
scatti. La passata si ferma da sola appena il picco è superato; se il picco è oltre l'ultimo scatto continua, se è
prima del primo riparte più indietro. Con i RAW misura l'anteprima JPEG dentro il file: nelle prove su pile vere dà lo
stesso fuoco del RAW sviluppato.</p>
<div class="box tip"><span class="t">Scegliere l'area</span>Un dettaglio contrastato, tutto alla stessa profondità. Se
nell'area ci sono due cose a fuoco diverso (la zampa e il corpo di un insetto) la curva ha due picchi e l'app lo
segnala in arancione: rimpicciolisci l'area sul dettaglio che ti interessa. Su uno sfondo uniforme non c'è niente da
misurare e l'autofocus si ferma con un messaggio.</div>
<h3>I modi</h3>
<p>Il <b>live view</b> è più veloce, ma il suo fotogramma è piccolo e compresso, e con poca luce è rumoroso; gli
<b>scatti veri</b> misurano la foto come sarà nella pila, ma richiedono qualche secondo l'uno. I modi combinano le due
cose:</p>
<ul>
<li><b>Veloce</b>: solo live view, una passata. Per cercare il fuoco e per le prove.</li>
<li><b>Preciso</b> (predefinito): due passate col live view, poi <b>3 scatti veri di conferma</b> attorno al fuoco
  trovato. Il fuoco si ricalcola su questi scatti (se il più nitido è al bordo se ne aggiungono uno o due) e anche lo
  scatto di verifica è uno scatto vero. È il modo per fissare l'inizio o la fine di una pila.</li>
<li><b>Scatti veri</b>: tutta la scansione con scatti veri. Il più sicuro e il più lento.</li>
</ul>
<p>Ogni modo ricorda i suoi parametri (passo, scatti per passata, passate, immagini, scatti di conferma), che si
cambiano in <span class="ui">Configurazione › Autofocus</span>.</p>
<p>Con gli scatti veri (<i>Preciso</i> e <i>Scatti veri</i>) il live view si spegne prima del primo scatto, come
per uno scatto di prova, e resta spento fino alla fine dell'autofocus: la fotocamera non passa di continuo dal live
allo scatto. Riparte da solo quando muovi il focheggiatore. Se la fotocamera si scollega durante uno scatto, l'app
riprova e la ricollega; se gli scollegamenti si ripetono controlla l'alimentazione: una batteria finta (<i>dummy
battery</i>) che non regge il picco dello scatto stacca la fotocamera dall'USB.</p>
<div class="box warn"><span class="t">Escursione massima: protegge il soggetto</span>L'autofocus non si allontana mai dalla
posizione di partenza più dell'<b>escursione massima</b> (± passi, nella barra della corsa). Se la passata dovesse
allungarsi oltre, perché il fuoco è più lontano del previsto, si ferma e lo dice invece di continuare verso il
campione. Il valore calcolato copre la corsa prevista con un margine; abbassalo se il campione è vicino all'obiettivo.</div>
<div class="box warn"><span class="t">Verifica bassa: il gioco</span>Se lo scatto di verifica ha molta meno nitidezza del
massimo della curva (sotto l'80 %), l'app lo segnala in arancione: di solito il gioco della meccanica è più grande della
sovracorsa. Aumentala in <span class="ui">Configurazione › Autofocus</span>; in partenza vale la compensazione del gioco
della sequenza, ma almeno una larghezza del picco.</div>
<p>Tutti i valori sono in <span class="ui">Configurazione › Autofocus</span>, capitolo 12.</p>
<h2>Ispettore</h2>
<p>Il pannello <span class="ui">Ispettore</span> (tasto <kbd>I</kbd>) raccoglie gli aiuti per la messa a fuoco e per l'esposizione, come quelli dei monitor da ripresa. È di sola lettura: non modifica le foto. Funziona anche sul live view: con zone a fuoco, zebra o forma d'onda accese si aggiorna cinque volte al secondo.</p>
{fig("ispettore", [
    "<b>Blocchi</b> (pulsante in alto a destra): quali blocchi mostrare e in che ordine (caselle e frecce ↑ ↓; <span class='ui'>Ripristina</span> torna all'inizio). Un blocco nascosto non cambia l'immagine.",
    "<b>Vista</b>: capovolgi in orizzontale o in verticale (con entrambi l'immagine è ruotata di 180°), per esempio per vederla come nell'oculare; un solo canale R, G o B, in grigio. Cambia solo la vista: i file restano come sono.",
    "<b>Fuoco</b>: <span class='ui'>Evidenzia le zone a fuoco</span> colora i contorni netti (focus peaking), con sensibilità da 1 a 15, cinque colori e l'immagine sotto a colori, grigia, scura o nera. <span class='ui'>Solo nell'area dell'autofocus</span> limita tutto al riquadro scelto col tasto <kbd>A</kbd>.",
    "<b>Nitidezza</b>: la stessa misura dell'autofocus, con la barra rispetto al massimo visto e <span class='ui'>Azzera</span>.",
], layout="full")}
<p>Con il live view gira la messa a fuoco finché la barra arriva al 100 %: è il punto più nitido per quell'inquadratura. Il massimo riparte da solo quando cambi area, risoluzione o canale, o passi dal live agli scatti, perché quei valori non sono confrontabili. Con l'immagine <span class="ui">Scura</span>, durante la sequenza si vede la fascia a fuoco avanzare scatto dopo scatto: se fra due scatti salta, il passo è troppo grande.</p>
<div class="box tip"><span class="t">Un solo canale e aberrazione cromatica</span>Con un solo canale anche le zone a fuoco e la nitidezza usano quel canale. Metti a fuoco su R, poi su B: la differenza di posizione è l'aberrazione cromatica assiale dell'obiettivo. Quando la vista è capovolta o su un solo canale, un'etichetta in alto a destra sull'immagine lo dice, anche a Ispettore chiuso; un clic sull'etichetta riporta l'immagine normale.</div>
{fig("ispettore-esposizione", [
    "<b>Evidenzia sull'immagine</b>, in tre modi: <i>Segni</i> (bruciati in rosso e neri in blu, alla piena risoluzione), <i>Zebra</i> e <i>Falsi colori</i>. La tabella sotto dà la percentuale di pixel bruciati e neri con ogni regola.",
    "<b>Zebra</b>: righe bianche e nere dove il canale più alto arriva alla soglia (<span class='ui'>Luci da</span>); a richiesta righe azzurre sui <span class='ui'>Toni medi</span>, valore ± tolleranza. <span class='ui'>= mediana</span> li centra sulla mediana dell'immagine: con un flat, le zone senza righe sono quelle illuminate diversamente.",
    "<b>Istogrammi</b> di rosso, verde, blu e luminanza. Con il puntatore su un livello si legge quanti pixel ci sono.",
    "<b>Forma d'onda</b>: in orizzontale la posizione nell'immagine, come si vede; in verticale il livello da 0 a 100 %. Luminosità, RGB sovrapposti o affiancati. Una luce non uniforme fa una cresta inclinata o curva.",
    "<b>Sotto il puntatore</b>: i valori R, G, B e la luminanza del pixel su cui si trova il mouse.",
], layout="full")}
<p>I <i>Falsi colori</i> danno un colore a ogni fascia di luminosità (legenda nel pannello): viola il nero, blu le ombre profonde, verde i toni medi, giallo le luci, arancione le luci quasi bruciate, rosso il bruciato; il resto resta grigio. Zebra, falsi colori e forma d'onda usano l'immagine a 8 bit mostrata, dopo la curva della fotocamera: con le foto RAW è l'anteprima convertita. Per il livello esatto del sensore usa <span class="ui">Esposizione dei light</span> (7.6), che misura i RAW veri.</p>
""")

# 9
add(f"""
<h1><span class="n">9</span>Fine corsa di sicurezza</h1>
<p class="lead">I fine corsa impediscono che l'obiettivo tocchi il vetrino o che la meccanica arrivi a
battuta. Vanno impostati prima di tutto, con calma.</p>
<p>La scheda <b>Configurazione</b> è una pagina unica, divisa nei gruppi Focheggiatore, App e Sistema. Le schede
Ottica e Calibrazione sono fatte allo stesso modo.</p>
{fig("configurazione", [
    "<b>Cerca</b>: scrivi parte di un nome (per esempio «gioco») e restano solo le righe che lo contengono.",
    "<b>Indice</b>: un clic porta alla sezione; la voce evidenziata segue lo scorrimento. Un pallino segnala modifiche non salvate o un aggiornamento disponibile.",
    "<b>Titolo della sezione</b>; il <b>?</b> apre la guida in quel punto.",
    "<b>Dettagli</b>: le spiegazioni più lunghe, chiuse all'inizio.",
    "<b>Riepilogo</b>, sempre in vista: risoluzione, corsa utile, firmware, versione dell'app e avanzamento da smartphone.",
], layout="full")}
<p>Quasi tutto si salva da solo appena cambi un valore: le impostazioni del motore vanno subito al firmware, la
meccanica e le altre opzioni nelle impostazioni dell'app. Fanno eccezione i fine corsa, qui sotto.</p>
{fig("fine-corsa", [
    "<b>Fine corsa inferiore</b> in passi; <span class='ui'>⌖ Usa posizione attuale</span> lo prende dalla posizione del focheggiatore.",
    "<b>Fine corsa superiore</b>. Vuoto = il massimo del firmware.",
    "<b>Verso il campione</b>: se avvicinandosi al campione i passi diminuiscono o aumentano. Serve a etichettare giusti Avvicina/Allontana.",
    "<b>Salva fine corsa</b>, nella barra <i>Modifiche non salvate</i> che compare quando cambi un valore; <b>Annulla</b> torna ai valori salvati. È l'unica parte della Configurazione che non si salva da sola.",
    "<b>Imposta qui lo zero</b>: la posizione attuale diventa 0; fine corsa e sequenza vengono traslati di conseguenza.",
    "<b>Scrivi il massimo nel firmware</b>: il fine corsa superiore diventa il limite del firmware.",
], layout="full")}
<h2>Che cosa protegge che cosa</h2>
<ul>
<li><b>Movimenti comandati dall'app</b> (vai a, Allontana/Avvicina, sequenza, compensazione del gioco):
  l'app li controlla <i>prima</i> di muovere il motore. Il movimento continuo si ferma al fine corsa; una
  sequenza che uscirebbe dai limiti non parte.</li>
<li><b>Pulsanti fisici</b>: l'app legge la posizione ogni 0,2–0,5 s; se esce dai limiti invia STOP e mostra
  l'allarme. Fra una lettura e l'altra il motore può però superare il limite di qualche decina di passi.</li>
</ul>
<h2>Protezione consigliata: limiti nel firmware</h2>
<p>Il firmware applica i suoi limiti anche ai pulsanti fisici: non scende mai sotto 0 e non sale mai oltre
il suo massimo.</p>
<ol class="steps">
<li>Con un obiettivo a secco e senza vetrino, oppure con grande prudenza, porta il tavolino alla posizione
  <b>più vicina al campione che sia ancora sicura</b> e premi <span class="ui">Imposta qui lo zero</span>.</li>
<li>Porta il tavolino alla posizione più lontana utile, premi <span class="ui">⌖ Usa posizione attuale</span>
  sul fine corsa superiore, poi <span class="ui">Salva fine corsa</span> e <span class="ui">Scrivi il massimo nel firmware</span>.</li>
<li>Verifica una volta, a mano e lentamente con i pulsanti fisici, che il focheggiatore si fermi davvero a 0
  e al massimo.</li>
</ol>
<div class="box danger"><span class="t">Attenzione</span>Il fine corsa “verso il campione” dipende dall'obiettivo e dallo
spessore del vetrino: con un obiettivo a corta distanza di lavoro (40×, 100×) il margine è di pochi decimi di
millimetro. Ricontrolla i fine corsa quando cambi obiettivo, e dopo aver cambiato il <b>microstep</b>, che
cambia la scala delle posizioni.</div>
""")

# 10 — meccanica
add(f"""
<h1><span class="n">10</span>Configurazione meccanica: i calcoli</h1>
<p class="lead">L'app ragiona in <b>passi del motore</b>. Per mostrarti spostamenti, escursioni e passi della
sequenza in <b>micrometri</b>, e per calcolare il passo giusto dalla profondità di campo, deve sapere quanti
micrometri vale un passo. Questo numero si chiama <b>risoluzione</b> (µm/passo) e dipende da come il motore
è collegato alla micrometrica.</p>
{fig("meccanica", [
    "<b>Modalità</b>: <i>Calcola dalla meccanica</i> (dai dati qui sotto) oppure <i>Inserisci µm/passo</i> (un valore misurato).",
    "<b>Passi motore per giro</b>: 200 per un motore da 1,8°, 400 per uno da 0,9°.",
    "<b>Microstep</b>: letto dal firmware, non si modifica qui (vedi Motore).",
    "<b>Rapporto di riduzione</b>: quanti giri fa il motore per un giro della manopola.",
    "<b>Corsa per giro manopola</b>: di quanti µm si sposta il tavolino a ogni giro della manopola micrometrica.",
    "<b>Risultato</b>: µm per passo, passi per µm, µm ogni 1000 passi. Le modifiche si salvano da sole.",
])}
<h2>10.1 La catena della trasmissione</h2>
<p>Dal motore al tavolino il movimento passa per alcuni stadi, e ognuno moltiplica o divide:</p>
<p><b>Area fissa o che segue il soggetto.</b> In macro, se la slitta non è proprio allineata all'asse dell'obiettivo, l'immagine scorre un po' a ogni passo: con l'area fissa il dettaglio scelto può uscire dal riquadro e la misura finire sullo sfondo, con una curva senza picco o con il picco sbagliato. Con <i>Segue il soggetto</i> ogni immagine si confronta con quella della posizione più vicina già misurata, dove il fuoco è quasi uguale, e l'area va dove è andato il dettaglio; alla fine resta lì. Se il dettaglio non si ritrova più, l'autofocus si ferma con «Soggetto perso». Al microscopio, o con trame tutte uguali (righe fitte, retini), conviene l'area fissa.</p>
{diagram(DIAGRAM_LABELS)}
<div class="formula">
  risoluzione (µm/passo) = {frac("corsa per giro della manopola (µm)", "passi per giro × microstep × rapporto di riduzione")}
  <span class="lbl">È esattamente il calcolo che fa l'app in “Calcola dalla meccanica”.</span>
</div>
<h2>10.2 I quattro numeri, uno per uno</h2>
<h3>Passi motore per giro</h3>
<p>Si ricava dall'angolo di passo scritto sull'etichetta o sulla scheda tecnica del motore:</p>
<div class="formula">passi per giro = {frac("360°", "angolo di passo")}
<span class="lbl">1,8° → 200 passi · 0,9° → 400 passi · 7,5° → 48 passi</span></div>
<p>Il NEMA 14 OMC 14HM11-0404S del focheggiatore myFocuserPro2 è da 0,9°: <b>400</b>. Il NEMA 17
17HS13-0404S-PG27 con riduttore è da 1,8°: <b>200</b>, e il riduttore va nel rapporto (sotto), non qui.</p>
<h3>Microstep</h3>
<p>Il driver può dividere ogni passo in 2, 4, 8, 16 o 32 micro-passi. Con il microstep 1/8 un giro del
motore richiede 8 volte più passi e la risoluzione diventa 8 volte più fine (ma la coppia per micro-passo
cala e la velocità massima in µm/s si riduce di 8 volte).</p>
<ul>
<li><b>myFocuserPro2</b>: il microstep lo imposta il firmware e si cambia in Configurazione › Motore. L'app lo
  legge e lo usa da sola nel calcolo.</li>
<li><b>Ardufocus</b>: il microstep è fissato sulla scheda (ponticelli o collegamenti del driver) e il firmware
  non lo comanda. Imposta in Configurazione › Motore <b>lo stesso valore della scheda</b>, altrimenti il calcolo
  è sbagliato dello stesso fattore. Se non sai qual è, misuralo (10.4).</li>
</ul>
<h3>Rapporto di riduzione</h3>
<p>È il numero di giri del motore per <b>un</b> giro della manopola. Si moltiplicano fra loro tutti gli stadi:</p>
<div class="formula">rapporto = riduttore × {frac("denti della puleggia sulla manopola", "denti della puleggia sul motore")}
<span class="lbl">con ruote a frizione o O-ring: al posto dei denti, i diametri</span></div>
<ul>
<li><b>Accoppiamento diretto</b> (motore sull'asse della manopola, senza riduttore): rapporto 1.</li>
<li><b>Cinghia dentata</b> da una puleggia GT2 da 20 denti sul motore a una da 60 sulla manopola: 60 ÷ 20 = <b>3</b>.</li>
<li><b>Riduttore epicicloidale</b>: il rapporto scritto sul motore. Il PG27 del 17HS13 è 26 103/121 = 26 + 103 ÷ 121
  = <b>26,851</b> (non esattamente 27: usa il valore preciso). Con accoppiamento diretto il rapporto è 26,851; con
  una cinghia 20 → 40 denti diventa 26,851 × 2 = 53,70.</li>
</ul>
<h3>Corsa per giro della manopola</h3>
<p>Di quanto si sposta il tavolino (o il tubo, sui microscopi che muovono l'obiettivo) a ogni giro della
manopola che il motore fa girare, di solito la <b>micrometrica</b>. Molti microscopi hanno 100 µm per giro,
alcuni 200 µm o valori diversi. Il modo più sicuro per saperlo è contare le tacche della manopola:</p>
<div class="formula">corsa per giro = numero di tacche sulla manopola × µm per tacca
<span class="lbl">esempio: 100 tacche da 1 µm = 100 µm per giro · 50 tacche da 2 µm = 100 µm per giro</span></div>
<p>Il valore per tacca è spesso inciso sulla manopola o sul corpo del microscopio (“1 µm”, “2 µm”) o scritto
nel manuale. Se il motore muove la <b>macrometrica</b> invece della micrometrica, la corsa per giro è di
alcuni millimetri: la risoluzione è molto più grossolana e va verificata con cura.</p>

<h2>10.3 Esempi svolti</h2>
<h3>Esempio A: myFocuserPro2 con NEMA 14 e cinghia</h3>
<div class="calc">motore 0,9°            → passi per giro = 360 ÷ 0,9 = 400
microstep              → 1 (passo intero)
pulegge 20 → 60 denti  → rapporto = 60 ÷ 20 = 3
micrometrica           → 100 µm per giro

passi per giro della manopola = 400 × 1 × 3 = 1200
risoluzione = 100 ÷ 1200 = <b>{num(UA, 4)} µm/passo</b>   (12 passi = 1 µm; 1000 passi = {num(UA * 1000, 1)} µm)</div>
<p>È la configurazione delle schermate di questa guida. Con il microstep 1/8 lo stesso focheggiatore darebbe
100 ÷ (400 × 8 × 3) = <b>{num(um_step(100, 400, 8, 3), 4)} µm/passo</b>.</p>
<h3>Esempio B: Ardufocus con NEMA 17 e riduttore PG27</h3>
<div class="calc">motore 1,8°              → passi per giro = 200
microstep (sulla scheda) → 1
riduttore 26 103/121     → 26,851, accoppiamento diretto alla manopola
micrometrica             → 100 µm per giro

passi per giro della manopola = 200 × 1 × 26,851 = {num(200 * GEAR17, 0)}
risoluzione = 100 ÷ {num(200 * GEAR17, 0)} = <b>{num(UB, 4)} µm/passo</b>   (1 µm = {num(1 / UB, 1)} passi)</div>
<p>Il riduttore rende la risoluzione circa 4,5 volte più fine dell'esempio A e dà molta più coppia, ma servono
molti più passi per lo stesso spostamento: per questo l'app permette ampiezze fino a 100 000 passi
(capitolo 12).</p>

<h2>10.4 Verificare con una misura</h2>
<p>Il calcolo vale se tutti i dati sono giusti e se nulla slitta (cinghia lenta, puleggia che gira
sull'asse). Conviene sempre una verifica, ed è indispensabile se non conosci uno dei numeri.</p>
<h3>Con le tacche della micrometrica</h3>
<ol class="steps">
<li>Avvicina sempre dalla stessa direzione (per escludere il gioco): fai qualche centinaio di passi in un
  verso, poi annota la tacca della manopola allineata al riferimento.</li>
<li>Con <span class="ui">Vai alla posizione</span> sposta di un numero di passi <b>N</b> grande, nello stesso verso,
  in modo che la manopola faccia almeno mezzo giro (esempio A: N = 1000; esempio B: N = 5000).</li>
<li>Conta le tacche percorse <b>T</b> e moltiplica per i µm per tacca.</li>
</ol>
<div class="formula">risoluzione misurata = {frac("T × µm per tacca", "N")}</div>
<div class="calc">Esempio A: N = 1000 passi, la manopola avanza di 83 tacche da 1 µm
risoluzione = 83 × 1 ÷ 1000 = <b>0,083 µm/passo</b>   (il calcolo dava {num(UA, 4)}: torna)</div>
<h3>Con un comparatore</h3>
<p>Un comparatore centesimale o millesimale appoggiato al tavolino misura direttamente lo spostamento. Muovi di
N passi (sempre dalla stessa direzione) e dividi lo spostamento in µm per N. Più grande è N, più precisa la misura.</p>
<h3>Se la misura non torna</h3>
<ul>
<li>Differenza di un fattore 2, 4, 8, 16: il <b>microstep</b> non è quello che pensi (tipico dell'Ardufocus).</li>
<li>Differenza di un fattore 2 esatto: motore da 0,9° scambiato per 1,8° o viceversa.</li>
<li>Differenza irregolare, che cambia da una misura all'altra: qualcosa <b>slitta</b> (cinghia, grano della
  puleggia) o il motore <b>perde passi</b> (velocità troppo alta, corrente troppo bassa).</li>
<li>Se i dati della meccanica sono incerti ma la misura è ripetibile, scegli <span class="ui">Inserisci µm/passo</span>
  e scrivi il valore misurato.</li>
</ul>
{fig("meccanica-manuale", [
    "<b>Inserisci µm/passo</b>: per usare un valore misurato.",
    "<b>µm per passo</b> misurati.",
    "Il risultato si aggiorna mentre scrivi.",
], layout="side narrow")}

<h2>10.5 Altri conti utili</h2>
<h3>Corsa utile in millimetri</h3>
<div class="calc">corsa (µm) = (fine corsa superiore − fine corsa inferiore) × risoluzione
esempio A: (45 000 − 2 000) × {num(UA, 4)} = <b>{num(43000 * UA, 0)} µm ≈ {num(43000 * UA / 1000, 2)} mm</b></div>
<h3>Velocità in µm al secondo</h3>
<div class="calc">velocità (µm/s) = passi al secondo × risoluzione
esempio A, firmware a 400 passi/s:   400 × {num(UA, 4)} ≈ <b>{num(400 * UA, 0)} µm/s</b>
esempio B, firmware a 2000 passi/s: 2000 × {num(UB, 4)} ≈ <b>{num(2000 * UB, 0)} µm/s</b></div>
<p>Serve a capire quanto tempo richiede uno spostamento lungo: 1 mm nell'esempio A richiede circa
{num(1000 / (400 * UA), 0)} secondi.</p>
<h3>Il gioco (backlash) in passi</h3>
<p>Quando il motore inverte il verso, per qualche passo la manopola non si muove: è il <b>gioco</b> della
trasmissione (cinghia, denti, riduttore, filettatura della micrometrica). Si compensa in passi, quindi
conviene misurarlo in passi:</p>
<ol class="steps">
<li>Apri il live nel visualizzatore al 100% o più, su un dettaglio piccolo e ben contrastato.</li>
<li>Muovi di qualche centinaio di passi in un verso, poi inverti con l'ampiezza 1 o 10.</li>
<li>Conta i passi dopo l'inversione prima che l'immagine cominci a muoversi: quello è il gioco. Ripeti
  qualche volta e prendi il valore più alto, con un piccolo margine.</li>
</ol>
<p>Dal gioco angolare dichiarato si può stimare l'ordine di grandezza. Il riduttore PG27 dichiara al massimo
1° di gioco all'uscita, cioè 1/360 di giro della manopola:</p>
<div class="calc">gioco in passi = (1° ÷ 360°) × passi per giro della manopola = {num(200 * GEAR17, 0)} ÷ 360 ≈ <b>{num(200 * GEAR17 / 360, 0)} passi</b>
gioco in µm    = (1° ÷ 360°) × 100 µm ≈ <b>{num(100 / 360, 2)} µm</b></div>
<p>Il gioco della cinghia e della micrometrica si aggiunge a questo: la misura col live view resta il dato buono.
Il valore va poi in <b>uno solo</b> dei due posti: la <b>compensazione della sequenza</b> (capitolo 7) oppure il
<b>gioco IN/OUT del firmware</b> (capitolo 12, al massimo 255 passi), non in entrambi.</p>
<h3>Quanto deve essere fine la risoluzione</h3>
<p>Il passo della sequenza (capitolo 11) dovrebbe valere almeno una decina di passi del motore, così gli
arrotondamenti al passo intero contano poco. Con l'esempio A e un obiettivo 60× il passo consigliato è di
circa 7 passi: si può fare, ma per gli obiettivi molto forti conviene una risoluzione più fine (microstep o
riduzione maggiore).</p>
""")

# 11 — passo della sequenza
add(f"""
<h1><span class="n">11</span>Scegliere il passo della sequenza</h1>
<p class="lead">Ogni foto è nitida solo in uno strato sottile del campione, la <b>profondità di campo</b>. Per
avere tutto a fuoco dopo lo stacking, fra uno scatto e il successivo il fuoco non deve spostarsi più di
quello strato, con un po' di sovrapposizione.</p>
<p>Il calcolo è in fondo alla scheda <b>Ottica</b>, nel gruppo <b>Strumenti</b> (il risultato compare anche nel riepilogo a destra), e usa l'apertura numerica, l'ingrandimento sul sensore (obiettivo ×
cambio intermedio × adattatore) e il pixel del sensore del profilo aperto (capitolo 7.2).</p>
{fig("profondita", [
    "<b>Sovrapposizione</b> fra uno strato nitido e il successivo; il 20–30% è un buon valore.",
    "<b>Risultato</b>: profondità di campo, passo consigliato in µm e in passi del motore.",
    "<b>Usa come passo della sequenza</b>: copia il valore in passi nel campo Passo della sequenza.",
    "<b>Passo della pila</b> nel profilo, in passi del motore: <span class='ui'>Consigliato</span> ci scrive il passo calcolato qui sopra, <span class='ui'>Dalla Sessione</span> quello della sequenza. Si salva col profilo; vuoto = il profilo non cambia il passo.",
], layout="full", anchors={4: "b"})}
<p>Il passo giusto dipende dal diaframma e dall'ingrandimento, cioè dal profilo: salvato nel profilo, scegliere il profilo nella Sessione imposta insieme diaframma e passo. Un preset della sequenza invece tiene il suo passo.</p>
<h2>11.1 La formula</h2>
<p>L'app usa la formula di Berek, la più usata in microscopia:</p>
<div class="formula">profondità di campo (µm) = {frac("λ · n", "NA²")} + {frac("n · e", "M · NA")}
<span class="lbl">λ = lunghezza d'onda = 0,55 µm (luce verde) · n = indice del mezzo fra obiettivo e vetrino = 1 (aria) ·
e = dimensione del pixel del sensore (µm) · M = ingrandimento sul sensore</span></div>
<p>Il primo termine è il limite dell'ottica (diffrazione), il secondo quello del sensore. Poi:</p>
<div class="formula">passo (µm) = profondità di campo × (1 − sovrapposizione) &nbsp;&nbsp;&nbsp; passo (passi motore) = {frac("passo (µm)", "risoluzione (µm/passo)")}</div>
<h3>Esempio svolto: obiettivo 10×/0,25, Nikon D5600, adattatore 1×</h3>
<div class="calc">primo termine    = 0,55 × 1 ÷ 0,25²       = 0,55 ÷ 0,0625 = 8,80 µm
secondo termine  = 1 × 3,9 ÷ (10 × 0,25)  = 3,9 ÷ 2,5     = 1,56 µm
profondità di campo = 8,80 + 1,56 = <b>10,36 µm</b>
passo con il 30% di sovrapposizione = 10,36 × 0,70 = <b>7,25 µm</b>
in passi, esempio A: 7,25 ÷ {num(UA, 4)} = 87,0 → <b>87 passi</b>   esempio B: 7,25 ÷ {num(UB, 4)} → <b>{max(1, round(dof(.25, 10, 3.9) * .7 / UB))} passi</b></div>
<h3>Valori tipici (D5600, adattatore 1×, sovrapposizione 30%)</h3>
{table(["Obiettivo", "Profondità di campo (µm)", "Passo (µm)", "Passi, esempio A", "Passi, esempio B"], dof_rows, right=(1, 2, 3, 4))}
<p style="font-size:9pt;color:#5a6b80">Esempio A = {num(UA, 4)} µm/passo; esempio B = {num(UB, 4)} µm/passo (capitolo 10.3). Nota: {dof_note}</p>
<div class="box tip"><span class="t">Optovar, adattatori e oculari di proiezione</span>Nel profilo ottico (capitolo 7.2)
indica il fattore del cambio d'ingrandimento intermedio e quello dell'adattatore o dell'oculare di proiezione: l'app
li moltiplica per l'ingrandimento dell'obiettivo. Per esempio 10× con Optovar 1,6× e adattatore 0,63× = 10 × 1,6 × 0,63
≈ 10,1× sul sensore. Cambia solo il secondo termine della formula, che con gli obiettivi deboli conta di più. Per una
scala esatta in µm misura i µm per pixel con un micrometro oggetto: i fattori scritti sugli accessori sono nominali.</div>

<h2>11.2 Inizio, fine e numero di scatti</h2>
<ol class="steps">
<li>Accendi il live (meglio nel visualizzatore, ingrandito) e porta il fuoco <b>appena sopra</b> la parte più
  alta del soggetto che vuoi nitida: premi <span class="ui">⌖ qui</span> accanto a <b>Inizio</b>.</li>
<li>Scendi fino <b>appena sotto</b> la parte più bassa e premi <span class="ui">⌖ qui</span> accanto a <b>Fine</b>.</li>
<li>Scrivi il passo (o usa <span class="ui">Usa come passo della sequenza</span>): l'app calcola il numero di scatti.</li>
</ol>
<div class="formula">numero di scatti = {frac("|fine − inizio|", "passo")} + 1
<span class="lbl">arrotondato per difetto, più uno scatto finale esatto sulla fine se la divisione non è intera</span></div>
<div class="calc">esempio: inizio 24 000, fine 26 000, passo 87
2000 ÷ 87 = 22,99 → 22 + 1 = 23, più lo scatto finale su 26 000 = <b>24 scatti</b>
escursione = 2000 × {num(UA, 4)} = <b>{num(2000 * UA, 1)} µm</b></div>
<p>Al contrario, se scrivi il <b>numero di scatti</b>, l'app ricalcola il passo: passo = escursione ÷ (scatti − 1),
arrotondato al passo intero.</p>
<h2>11.3 Durata stimata</h2>
<p>Per ogni scatto l'app somma:</p>
<div class="formula">attesa dopo il movimento + pausa dopo lo scatto + ritardo specchio + tempo di posa + 1,5 s + {frac("passo", "400")} s</div>
<p>dove 1,5 s è una stima del tempo di scatto e trasferimento e passo ÷ 400 il tempo di spostamento. Con
l'esempio (1,5 s + 0,5 s + 0 + 1/60 s + 1,5 s + 0,22 s ≈ 3,7 s per scatto × 24 scatti) la durata è di circa
<b>1 minuto e mezzo</b>, come nella schermata del capitolo 7. Durante la sequenza la stima viene aggiornata con i
tempi reali.</p>
<div class="box warn"><span class="t">L'attesa dopo il movimento conta</span>Un microscopio vibra per un
po' dopo ogni spostamento. Se le foto risultano mosse o “doppie”, aumenta l'attesa (2–3 s) e, sulle reflex,
il ritardo dello specchio, prima di cercare altre cause.</div>
""")

# 12
add(f"""
<h1><span class="n">12</span>Motore, comandi manuali, autofocus, aggiornamenti, temperatura</h1>
<h2>Motore (firmware)</h2>
{fig("motore", [
    "<b>Microstep</b>: passo intero, 1/2 … 1/32 (vedi 10.2). Cambiarlo cambia la scala delle posizioni: dopo, ricontrolla i fine corsa.",
    "<b>Velocità</b> del firmware: lenta, media, veloce. Con il myFocuserPro2 e il firmware build 7 la massima dei movimenti è 80, 200 e 400 passi al secondo; ogni movimento parte a 40 passi al secondo e accelera.",
    "<b>Alimentazione bobine motore</b>: con <b>Sempre quando connesso</b> il motore tiene la posizione a motore fermo, ma scalda. <b>Anche quando viene disconnesso o si spegne l'applicazione</b> (spenta in partenza; vale solo con la prima accesa): se resta spenta, quando disconnetti il focheggiatore o chiudi l'app le bobine si spengono e il motore non scalda per ore; il primo movimento le riaccende. Accendila se il peso può far scendere una slitta verticale. Serve il firmware build 8.",
    "<b>Alimentale comunque durante la sequenza</b> (compare con le bobine spente; attiva in partenza): le bobine si accendono all'avvio della pila e si rispengono dopo il ritorno all'inizio.",
    "<b>Inverti verso di rotazione</b>.",
    "<b>Compensa il gioco IN / OUT</b>: a ogni inversione verso posizioni più basse (IN) o più alte (OUT) il firmware fa dei passi in più senza contarli, anche con i pulsanti fisici.",
    "<b>Gioco IN / OUT</b> in passi, da 0 a 255 (vedi 10.5).",
    "<b>Rileggi</b> i valori dal firmware.",
])}
<div class="box warn"><span class="t">Bobine spente: la slitta può non avanzare</span>Senza corrente a motore fermo, a ogni
fermata il carico può riportare indietro la slitta, e con il microstep il motore torna anche sul passo intero più vicino:
il contatore avanza ma la slitta no. Per questo, con le bobine spente, l'app le accende durante la sequenza (numero 4) e un
avviso arancione lo ricorda se togli l'opzione. Se il motore scalda troppo, abbassa la corrente sul driver invece di
spegnere le bobine.</div>
<h2>Comandi manuali</h2>
{fig("comandi-manuali", [
    "<b>Ampiezze</b> dei pulsanti Allontana/Avvicina: per decine fino a 1000, 10 000 o 100 000 passi. Con un riduttore servono ampiezze grandi.",
    "<b>Tieni premuto per muovere senza fermarti</b>: al rilascio il motore rallenta e si ferma; si ferma comunque al fine corsa e, se la pagina smette di rispondere, dopo circa un secondo.",
    "<b>Tratto massimo per comando</b>: tenendo premuto, il motore non va mai più di un tratto (500 passi in partenza) oltre l'ultima conferma della pagina che il pulsante è ancora premuto.",
], layout="side")}
<p>Il movimento continuo è fatto così per sicurezza: se la comunicazione si interrompe (rete, app bloccata, cavo) il motore
percorre al massimo un tratto. Con il <b>firmware build 5</b> a ogni conferma la meta si sposta un tratto più avanti e il
motore non si ferma mai; con firmware più vecchi avanza un tratto alla volta, con una breve sosta fra un tratto e l'altro
(tratti corti sono più sicuri ma più a scatti). Dalla <b>build 4</b> c'è una protezione in più: durante il movimento
continuo il focheggiatore si ferma da solo se per 1,5 s non riceve più comandi dal Mac. <span class="ui">Vai</span>, i pulsanti con un singolo clic e la sequenza
invece arrivano sempre a destinazione, anche se il movimento dura molti secondi.</p>
<h2>Autofocus</h2>
<p>Le impostazioni dell'autofocus su un punto (capitolo 8): prima il modo e i suoi parametri, poi quelli comuni a tutti
i modi. I campi vuoti usano il valore predefinito, scritto in grigio nel campo; passi e scatti si calcolano dalla
<b>larghezza del picco</b>, cioè dall'intervallo di passi in cui la nitidezza resta sopra metà del massimo.</p>
{fig("autofocus-config", [
    "<b>Modo</b> usato dal visualizzatore, con il riassunto di che cosa fa. Si sceglie anche nel pannello.",
    "<b>Parametri del modo</b>: immagini (live view o scatti veri), passo e scatti della passata fine, passate. Vuoto = predefinito del modo o calcolato dalla larghezza del picco. <b>Ripristina il modo</b> torna ai valori iniziali.",
    "<b>Conferma con scatti veri</b> (solo con il live view): quanti scatti veri attorno al fuoco trovato; 0 = nessuna conferma.",
    "<b>Ricerca ampia</b> se l'immagine è tutta sfocata, con l'ampiezza (± passi) e il passo, una larghezza del picco: pochi scatti molto distanziati.",
    "<b>Escursione massima ±</b> dalla posizione di partenza: oltre, l'autofocus si ferma. Sotto, attesa dopo il movimento e <b>sovracorsa per il gioco</b>.",
    "<b>Larghezza del picco</b> usata per i calcoli e da dove viene. <b>Dimentica la misura</b> torna alla stima.",
], layout="side", anchors={2: "r", 4: "r"})}
<p>La prima volta la larghezza del picco si stima dalla profondità di campo del profilo ottico scelto nella sequenza e
dalla meccanica (µm per passo); senza profilo, dall'escursione fra i fine corsa. Dopo ogni autofocus riuscito l'app
salva la larghezza misurata per quel profilo e la usa le volte seguenti. La stima iniziale è approssimativa: se il
picco è più largo del previsto la passata si allunga da sola, se è più stretto ripete la misura con un passo più fine.
La <b>sovracorsa per il gioco</b> è quanto il focheggiatore va oltre una posizione prima di tornarci: deve superare il
gioco della meccanica. <span class="ui">Ripristina valori calcolati</span> svuota i campi comuni scritti a mano. Se la
ricerca ampia è spenta e il fuoco è lontano, l'autofocus si ferma e suggerisce di accenderla.</p>
<h2>Aggiornamenti</h2>
{fig("aggiornamenti", [
    "Versione dell'<b>app</b> e stato dell'ultimo controllo.",
    "Versione del <b>firmware</b> sul focheggiatore.",
    "<b>Aggiorna firmware</b>: circa 20 secondi, le impostazioni del focheggiatore restano. Non scollegare il cavo; se qualcosa va storto, basta ripetere. La build 5 rende continuo il movimento con il pulsante tenuto premuto; dalla build 4 c'è l'arresto automatico se il Mac smette di comunicare. La build 7 fa partire i movimenti più piano (40 passi al secondo) e dimezza la velocità lenta del myFocuserPro2.",
    "<b>Controlla ora</b> se ci sono aggiornamenti dell'app.",
], layout="side")}
<p>L'app sceglie da sola il firmware adatto alla scheda (myFocuserPro2 o Ardufocus). L'<b>Ardufocus</b> non si
riavvia dal cavo USB: durante l'aggiornamento l'app chiede di premere il <b>tasto reset</b> della scheda.</p>
<p>La scheda salva posizione e impostazioni nella sua memoria permanente solo una decina di secondi dopo l'ultimo
movimento. Per non perdere la posizione, l'app la fa salvare subito ogni volta che chiude la connessione (Disconnetti,
uscita dall'app, aggiornamento).</p>
<h2>Temperatura</h2>
<p>La temperatura attuale della sonda è nella barra in alto. Il grafico degli ultimi 60 minuti sta nel riepilogo della
scheda <b>Calibrazione</b> (capitolo 7.6), accanto ai dark. La temperatura di ogni scatto viene salvata in
<code>sequence.json</code> e riassunta in <code>sequence.txt</code>: utile perché il fuoco si sposta con la dilatazione
termica.</p>
""")

# 13
add("""
<h1><span class="n">13</span>Una sessione tipo, passo per passo</h1>
<h2>Una volta sola (o quando cambia la meccanica)</h2>
<ol class="steps">
<li><b>Meccanica</b>: inserisci i dati e controlla la risoluzione con una misura (capitolo 10).</li>
<li><b>Verso del campione</b> e <b>fine corsa</b>, con i limiti scritti nel firmware (capitolo 9).</li>
<li><b>Gioco</b>: misuralo col live view e scegli dove compensarlo (sequenza oppure firmware).</li>
<li><b>Motore</b>: controlla le bobine (capitolo 12) e, se l'app lo propone, aggiorna il firmware.</li>
<li><b>Profili ottici</b>: nella scheda Ottica salva un profilo per ogni combinazione di obiettivo, filtro e
  illuminazione, al microscopio o in macro (capitoli 7.2 e 7.3).</li>
<li><b>Preset</b>: per ogni obiettivo calcola il passo dalla profondità di campo e salva un preset; il preset
  ricorda anche il profilo ottico.</li>
</ol>
<h2>A ogni sessione</h2>
<ol class="steps">
<li>Accendi il focheggiatore e la fotocamera (modo M), collega i cavi e apri Focus Stack.</li>
<li>Il focheggiatore e la fotocamera si collegano da soli; se non succede, premi <b>Connetti</b> nella scheda Sessione.</li>
<li>Imposta tempo di posa, ISO e formato; fai uno <b>scatto di prova</b> e controllalo nel visualizzatore al 100%.</li>
<li>Scegli il <b>preset</b> dell'obiettivo (oppure il passo) e controlla il <b>profilo ottico</b> nella sequenza.</li>
<li>Con il <b>live</b> e la tastiera trova la <b>fine</b> e l'<b>inizio</b> della sequenza e premi ⌖ qui.</li>
<li>Se servono, prepara i <b>dark</b> e i <b>flat</b> e calcola l'esposizione dei light (capitolo 7.6).</li>
<li>Controlla il riepilogo: numero di scatti, escursione, durata, nessun avviso rosso.</li>
<li><b>Avvia sequenza</b>. Non toccare il microscopio: le vibrazioni rovinano gli scatti. Per seguirla da
  lontano usa l'avanzamento da smartphone (capitolo 7.7).</li>
<li>A fine sequenza premi <b>Apri nel Finder</b> e apri la cartella nel software di fusione.</li>
</ol>
""")

# 14
add(f"""<h1><span class="n">14</span>Se qualcosa non va</h1>
<p>Il <b>Registro</b> (l'ultima scheda) elenca con l'ora ogni collegamento, movimento, scatto ed errore: quando
qualcosa non va, leggilo per primo. In alto puoi cercare delle parole e mostrare solo gli avvisi (⚠) e gli errori (✖).
Se segnali un problema premi <b>Esporta</b>: il registro viene salvato in un file di testo nella cartella Download,
con le versioni dell'app e del firmware e i dati di focheggiatore e fotocamera, senza la chiave del link per lo
smartphone né il tuo nome utente. Allega quel file alla segnalazione.</p>
""")
add(table(["Problema", "Che cosa fare"], [
    ["La fotocamera non si collega", "Chiudi Foto, Anteprima, Acquisizione Immagine, NX Studio, EOS Utility; scollega e ricollega il cavo con la fotocamera accesa; controlla che sia in modo M e che Wi-Fi/SnapBridge siano spenti."],
    ["Il live view non parte (Nikon D5600)", "Ghiera su <b>M</b> (con le modalità scena il live da USB può essere bloccato), scheda inserita, batteria carica, revisione immagine spenta. Il messaggio esatto compare in basso e nel <b>Registro</b> (“Live view interrotto: …”): è la prima cosa da guardare. Controlla anche di avere l'ultima versione dell'app."],
    ["Il live è lento con due finestre aperte", "Aggiorna l'app: dalla versione 1.0.6 la finestra principale e il visualizzatore ricevono tutti i fotogrammi."],
    ["Il focheggiatore non compare fra le porte", "Premi ⟳ dopo aver collegato il cavo; prova un'altra presa USB o un altro cavo (alcuni cavi caricano soltanto)."],
    ["Il motore vibra ma non gira, o perde passi", "Velocità troppo alta per il carico o corrente del driver troppo bassa; controlla anche che la puleggia non slitti sull'asse."],
    ["Le distanze in µm non tornano", "Rifai la misura del capitolo 10.4; per l'Ardufocus controlla il microstep."],
    ["Allarme rosso “fuori dai fine corsa”", "Un pulsante fisico ha portato il focheggiatore oltre un limite. Riporta la posizione dentro i limiti con Allontana/Avvicina; per evitarlo scrivi i limiti nel firmware (capitolo 9)."],
    ["La sequenza non parte", "Leggi l'avviso rosso nel riepilogo: di solito la sequenza, con la compensazione del gioco, esce dai fine corsa."],
    ["Foto mosse o doppie", "Aumenta l'attesa dopo il movimento e il ritardo specchio; usa la posa B o lo scatto silenzioso se la fotocamera lo permette."],
    ["“Focus Stack è chiuso” nella pagina", "L'app è stata chiusa: riaprila e la pagina si ricarica da sola."],
    ["La pila è tutta sullo stesso piano: la slitta non avanza", "Le bobine del motore sono spente e il carico riporta indietro la slitta a ogni fermata (capitolo 12): lascia attiva <i>Alimentale comunque durante la sequenza</i>. Prova con un movimento piccolo guardando il live view."],
    ["La sequenza è andata in pausa da sola", "Lo scatto non è riuscito nemmeno dopo aver ricollegato la fotocamera. Leggi il messaggio, controlla batteria, cavo e scheda, poi premi <i>Riprendi</i>: lo scatto si ripete dalla stessa posizione. Se il messaggio dice che la fotocamera o il focheggiatore sono scollegati, basta che tornino sull'USB: la sequenza riprende da sola."],
    ["La fotocamera sparisce a metà pila", "Di solito il Mac è andato in stop e ha sospeso l'USB. Durante la sequenza l'app lo impedisce, ma non se chiudi il coperchio di un portatile senza monitor esterno. Controlla anche la batteria della fotocamera."],
    ["Focheggiatore o fotocamera si scollegano spesso", "Controlla i cavi e collegali direttamente al Mac o a un hub USB con il suo alimentatore: un hub senza alimentatore può non reggere entrambi. Se la fotocamera si alimenta o si ricarica dall'USB, disattiva l'opzione nel suo menu."],
    ["Lo smartphone non apre la pagina dell'avanzamento", "Il telefono deve essere sulla stessa rete Wi-Fi del Mac; al primo avvio macOS chiede di consentire le connessioni in entrata (rispondi Consenti). Dopo <i>Nuovo link</i> il codice vecchio non vale più."],
]))

# 15
add("""<h1><span class="n">15</span>Scorciatoie da tastiera</h1>
<div class="two">
<div class="keep"><h2 style="margin-top:0">Scheda Sessione</h2>
<table><tbody>
<tr><td><kbd>↑</kbd></td><td>allontana l'obiettivo dal campione</td></tr>
<tr><td><kbd>↓</kbd></td><td>avvicina l'obiettivo al campione</td></tr>
<tr><td><kbd>↑</kbd>/<kbd>↓</kbd> tenuti premuti</td><td>movimento continuo fino al rilascio</td></tr>
<tr><td><kbd>⇧</kbd> + <kbd>↑</kbd>/<kbd>↓</kbd></td><td>passo × 10</td></tr>
<tr><td><kbd>1</kbd> <kbd>2</kbd> <kbd>3</kbd> …</td><td>ampiezza del passo: 1, 10, 100 …</td></tr>
<tr><td><kbd>Esc</kbd></td><td>STOP</td></tr>
</tbody></table></div>
<div class="keep"><h2 style="margin-top:0">Visualizzatore</h2>
<table><tbody>
<tr><td><kbd>←</kbd> <kbd>→</kbd></td><td>scatto precedente / successivo</td></tr>
<tr><td><kbd>L</kbd></td><td>live view acceso / spento</td></tr>
<tr><td><kbd>−</kbd> <kbd>+</kbd></td><td>zoom</td></tr>
<tr><td><kbd>0</kbd> o <kbd>R</kbd></td><td>adatta alla finestra</td></tr>
<tr><td><kbd>1</kbd></td><td>100%</td></tr>
<tr><td><kbd>U</kbd></td><td>segui ultimo</td></tr>
<tr><td><kbd>K</kbd></td><td>blocca vista</td></tr>
<tr><td><kbd>I</kbd></td><td>Ispettore</td></tr>
<tr><td><kbd>G</kbd></td><td>guide di composizione</td></tr>
<tr><td><kbd>A</kbd></td><td>autofocus: apre il pannello, poi clic sul dettaglio</td></tr>
<tr><td><kbd>[</kbd> <kbd>]</kbd></td><td>area dell'autofocus più piccola / più grande</td></tr>
<tr><td><kbd>Esc</kbd></td><td>chiude l'autofocus</td></tr>
<tr><td><kbd>F</kbd></td><td>schermo intero</td></tr>
</tbody></table></div>
</div>
<p style="margin-top:8mm;color:#5a6b80;font-size:9pt">Focus Stack è software libero (licenza MIT) ·
github.com/teoteo/focus-stack · Il firmware deriva da myFocuserPro2 di Robert Brown (licenza MIT).</p>
""")
