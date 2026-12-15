"""Driver seriale per myFocuserPro2 (Robert Brown) + simulatore.

Protocollo (riferimento: driver INDI drivers/focuser/myfocuserpro2.cpp):
  comando  ":" + 2 cifre + argomento opzionale + "#"   es. ":05012345#"
  risposta  1 carattere prefisso + valore + "#"          es. "P12345#"
  I comandi di impostazione/movimento NON restituiscono risposta.

Fine corsa: il firmware conosce solo 0 e "max passi". Questo driver aggiunge
limiti software (limit_min / limit_max): ogni movimento comandato dall'app
viene verificato prima di essere inviato. I pulsanti fisici del focheggiatore
non passano dall'app: per loro valgono solo 0 e il max del firmware, più il
watchdog del server che invia STOP se la posizione esce dai limiti.
"""
from __future__ import annotations

import asyncio
import errno
import glob
import math
import re
import termios
import threading
import time

import serial
from serial.tools import list_ports

from .i18n import tr
from .paths import IS_LINUX


def list_serial_ports() -> list[dict]:
    ports = []
    for p in list_ports.comports():
        if IS_LINUX and p.vid is None:
            continue   # ttyS0…ttyS31: le seriali della scheda madre, quasi sempre inesistenti
        # Su macOS usare /dev/cu.* (non /dev/tty.* che attende il carrier detect)
        dev = p.device.replace("/dev/tty.", "/dev/cu.")
        if "Bluetooth" in dev or "debug-console" in dev:
            continue
        ports.append({"device": dev, "description": p.description or "", "hwid": p.hwid or ""})
    known = {p["device"] for p in ports}
    for dev in sorted(glob.glob("/dev/cu.usb*") + glob.glob("/dev/cu.wchusb*")):
        if dev not in known:
            ports.append({"device": dev, "description": "", "hwid": ""})
    return ports


class FocuserError(Exception):
    pass


class LimitError(FocuserError):
    pass


class FocuserLost(FocuserError):
    """La porta seriale non funziona più: adattatore USB sparito (cavo, falso contatto, calo di alimentazione)."""


def find_port_again(port: str, hwid: str | None) -> str | None:
    """Porta da riaprire dopo che il focheggiatore è sparito dall'USB: la stessa se è tornata, altrimenti una con lo
    stesso hwid (lo stesso adattatore nella stessa presa USB) e lo stesso tipo di nome (cu.usbserial-… o
    cu.wchusbserial…: i due driver del CH340 creano due porte per lo stesso adattatore)."""
    ports = list_serial_ports()
    if any(p["device"] == port for p in ports):
        return port
    kind = re.sub(r"[-\d]+$", "", port)
    if hwid:
        for p in ports:
            if p["hwid"] == hwid and re.sub(r"[-\d]+$", "", p["device"]) == kind:
                return p["device"]
    return None


# Impostazioni motore del firmware: nome -> (comando get, formato comando set, tipo)
MOTOR_SETTINGS: dict[str, tuple[str, str, type]] = {
    "step_mode": (":29#", ":30{}#", int),          # 1,2,4,...,256 (microstep)
    "speed": (":43#", ":150{}#", int),             # 0 lenta, 1 media, 2 veloce
    "coil_power": (":11#", ":12{}#", bool),        # bobine alimentate a motore fermo
    "reverse": (":13#", ":14{}#", bool),           # inversione verso di rotazione
    "backlash_in_enabled": (":74#", ":73{}#", bool),
    "backlash_in_steps": (":78#", ":77{}#", int),
    "backlash_out_enabled": (":76#", ":75{}#", bool),
    "backlash_out_steps": (":80#", ":79{}#", int),
}


def check_motor_value(name: str, arg: int) -> None:
    if name == "step_mode" and arg not in (1, 2, 4, 8, 16, 32, 64, 128, 256):
        raise FocuserError(tr("Microstep non valido"))
    if name == "speed" and arg not in (0, 1, 2):
        raise FocuserError(tr("Velocità non valida"))
    if name in ("backlash_in_steps", "backlash_out_steps") and not 0 <= arg <= 255:
        raise FocuserError(tr("Il gioco del firmware va da 0 a 255 passi"))


class MyFocuserPro2:
    simulated = False

    def __init__(self, port: str, baud: int = 9600):
        self.port = port
        self.baud = baud
        self._ser: serial.Serial | None = None
        self._lock = threading.RLock()   # rientrante: la chiusura lo tiene mentre manda :48#
        self.position = 0
        self.moving = False
        self.temperature: float | None = None
        self.max_step: int | None = None
        self.firmware: str | None = None
        self.fs_build: int | None = None   # build del firmware Focus Stack (:97#); None = firmware originale
        self.board = "myfp2"               # scheda del firmware Focus Stack (:98#): "myfp2" o "ardufocus"
        self.has_temp_probe = False
        self.motor: dict = {}
        self.limit_min = 0
        self.limit_max: int | None = None
        # True mentre è in corso un movimento comandato dall'app (per distinguere i pulsanti fisici)
        self.commanded = False
        self._cmd_time = 0.0
        self._last_polled_position: int | None = None
        self._halts = 0   # cresce a ogni STOP: un movimento fermato non va ripetuto (vedi wait_idle)
        # True quando la porta è sparita dall'USB: il server la riapre da solo appena torna (main.focuser_watch)
        self.lost = False
        self.lost_reason = ""
        self.lost_while_moving = False

    def _mark_commanded(self) -> None:
        self.commanded = True
        self._cmd_time = time.monotonic()

    def _update_commanded(self) -> None:
        # Il movimento resta "comandato" finché il motore non è fermo anche nella posizione:
        # con le rampe del firmware l'ultimo tratto fra due letture può essere lungo e non va
        # scambiato per una pressione dei pulsanti fisici.
        settled = self.position == self._last_polled_position
        self._last_polled_position = self.position
        if self.commanded and not self.moving and settled and time.monotonic() - self._cmd_time > 0.8:
            self.commanded = False

    @property
    def connected(self) -> bool:
        return self._ser is not None and self._ser.is_open

    # ---------- I/O di basso livello (bloccante, eseguito in thread) ----------
    def _open(self) -> None:
        try:
            self._ser = serial.Serial(self.port, self.baud, timeout=2, write_timeout=2)
        except serial.SerialException as exc:
            if IS_LINUX and exc.errno == errno.EACCES:
                raise FocuserError(tr("Non hai i permessi per usare {port}. Installa le regole USB di Focus Stack (vedi la "
                                      "guida per Linux) e ricollega il cavo, oppure aggiungi il tuo utente al gruppo che "
                                      "possiede la porta (di solito dialout) ed esci e rientra nella sessione",
                                      port=self.port)) from exc
            raise
        # L'apertura della porta asserisce DTR e resetta l'Arduino: attendere il boot.
        time.sleep(2.0)
        self._ser.reset_input_buffer()

    def _lose(self, exc: Exception) -> FocuserLost:
        """La porta ha dato un errore del sistema (es. «[Errno 6] Device not configured»): l'adattatore USB è
        sparito, e ogni lettura successiva fallirebbe allo stesso modo anche quando torna (il descrittore vecchio
        non vale più). Si chiude senza scriverci e si segna come perso: il server la riaprirà."""
        with self._lock:
            ser, self._ser = self._ser, None
            if ser is not None:
                try:
                    ser.close()
                except Exception:  # noqa: BLE001
                    pass
            if not self.lost:
                self.lost_while_moving = self.moving   # la scheda può aver finito il movimento da sola
            self.lost = True
            self.lost_reason = str(exc)
            self.moving = False
        return FocuserLost(tr("Focheggiatore scollegato dal Mac ({exc})", exc=exc))

    def _not_connected(self) -> FocuserError:
        if self.lost:   # un comando mentre si aspetta che torni (es. Riprendi premuto prima del ricollegamento)
            return FocuserLost(tr("Focheggiatore scollegato dal Mac ({exc})", exc=self.lost_reason))
        return FocuserError(tr("Non connesso"))

    # errori che vogliono dire «porta sparita»; un timeout di scrittura invece no (scheda lenta o bloccata)
    @staticmethod
    def _is_port_gone(exc: Exception) -> bool:
        return isinstance(exc, (OSError, termios.error)) and not isinstance(exc, serial.SerialTimeoutException)

    def _query(self, cmd: str, timeout: float = 2.0) -> str:
        with self._lock:
            ser = self._ser
            if ser is None:
                raise self._not_connected()
            try:
                ser.timeout = timeout
                ser.reset_input_buffer()
                ser.write(cmd.encode("ascii"))
                ser.flush()
                raw = ser.read_until(b"#", 32)
            except Exception as exc:  # noqa: BLE001
                if self._is_port_gone(exc):
                    raise self._lose(exc) from exc
                raise
        if not raw.endswith(b"#"):
            raise FocuserError(tr("Nessuna risposta a {cmd}", cmd=cmd))
        return raw.decode("ascii", "replace")[:-1]

    def _send(self, cmd: str) -> None:
        with self._lock:
            if self._ser is None:
                raise self._not_connected()
            try:
                self._ser.reset_input_buffer()
                self._ser.write(cmd.encode("ascii"))
                self._ser.flush()
            except Exception as exc:  # noqa: BLE001
                if self._is_port_gone(exc):
                    raise self._lose(exc) from exc
                raise

    def _value(self, cmd: str, timeout: float = 2.0) -> str:
        # Rimuove esattamente un carattere di prefisso (alcuni prefissi sono cifre).
        return self._query(cmd, timeout)[1:]

    def _connect_blocking(self) -> None:
        self._open()
        last_exc: Exception | None = None
        for _ in range(3):
            try:
                reply = self._query(":03#")
                if reply.startswith("F"):
                    self.firmware = reply[1:]
                    break
            except FocuserError as exc:
                last_exc = exc
                time.sleep(0.5)
        else:
            self._close_blocking()
            raise FocuserError(tr("Il dispositivo non risponde come myFocuserPro2 ({exc})", exc=last_exc))
        self._send(":16#")  # temperatura in °C
        self.max_step = int(self._value(":08#"))
        try:
            self.fs_build = int(self._value(":97#", 0.8))  # i firmware non Focus Stack non rispondono
        except (FocuserError, ValueError):
            self.fs_build = None
        self.board = "myfp2"
        if self.fs_build is not None:
            try:  # le build fino alla 2 non rispondono: erano solo per la scheda myFocuserPro2
                self.board = "ardufocus" if self._value(":98#", 0.8) == "1" else "myfp2"
            except FocuserError:
                pass
        try:
            self.has_temp_probe = self._value(":83#", 0.8) == "1"
        except FocuserError:
            self.has_temp_probe = False
        self._read_motor_blocking()
        self._poll_blocking(with_temp=True)

    def _read_motor_blocking(self) -> dict:
        out = {}
        for name, (get_cmd, _, kind) in MOTOR_SETTINGS.items():
            try:
                raw = self._value(get_cmd, 0.8)
                out[name] = (raw == "1") if kind is bool else int(raw)
            except (FocuserError, ValueError):
                continue  # firmware più vecchi non implementano tutti i comandi
        self.motor = out
        return out

    def _close_blocking(self, release_coils: bool = False) -> None:
        # Tutto sotto il lock: una lettura periodica in un altro thread non deve usare la porta mentre si chiude
        # (dava "Bad file descriptor" nel registro).
        with self._lock:
            ser, self._ser = self._ser, None
            if ser is None:
                return
            # Il firmware salva posizione e impostazioni nella EEPROM solo 10 s dopo l'ultimo movimento; chiudere la
            # porta resetta la scheda (DTR) e chi si ricollega prima ritrova la posizione VECCHIA (contatore diverso dalla
            # slitta, fine corsa sbagliati). :48# salva subito (c'è anche nel firmware myFocuserPro2 originale).
            # Con il cavo staccato la porta dà errori di ogni tipo (anche termios.error, che non è un OSError):
            # la chiusura deve riuscire comunque.
            try:
                ser.reset_input_buffer()
                ser.write(b":48#")
                ser.flush()
                time.sleep(0.3)   # scrittura della EEPROM prima del reset
                if release_coils and self.can_release_coils:
                    ser.write(b":99#")   # dopo :48#: nella EEPROM resta l'impostazione delle bobine com'era
                    ser.flush()
                    time.sleep(0.05)
            except Exception:  # noqa: BLE001
                pass
            try:
                ser.close()
            except Exception:  # noqa: BLE001
                pass

    def _poll_blocking(self, with_temp: bool = False) -> None:
        self.position = int(self._value(":00#"))
        self.moving = self._value(":01#") == "1"
        self._update_commanded()
        if with_temp and self.has_temp_probe:
            try:
                self.temperature = float(self._value(":06#"))
            except (FocuserError, ValueError):
                pass

    # ---------- limiti ----------
    def bounds(self) -> tuple[int, int | None]:
        lo = max(0, int(self.limit_min or 0))
        hi_candidates = [v for v in (self.limit_max, self.max_step) if v is not None]
        hi = min(hi_candidates) if hi_candidates else None
        return lo, hi

    def check(self, pos: int) -> int:
        lo, hi = self.bounds()
        if pos < lo or (hi is not None and pos > hi):
            raise LimitError(tr("Posizione {pos} fuori dai fine corsa ({lo} – {hi})", pos=pos, lo=lo,
                                hi=hi if hi is not None else "∞"))
        return int(pos)

    def check_move(self, pos: int) -> int:
        """Come check(), ma se la posizione attuale è già fuori dai fine corsa permette di muoversi
        verso l'intervallo (senza superarlo dall'altra parte): così si può rientrare a piccoli passi."""
        lo, hi = self.bounds()
        if hi is not None and self.position > hi and pos < self.position and pos >= lo:
            return int(pos)
        if self.position < lo and pos > self.position and (hi is None or pos <= hi):
            return int(pos)
        return self.check(pos)

    def check_direction(self, direction: int) -> None:
        """Rifiuta un movimento che allontana ancora di più da un fine corsa già superato."""
        lo, hi = self.bounds()
        if direction > 0 and hi is not None and self.position > hi:
            raise LimitError(tr("La posizione {pos} è oltre il fine corsa superiore ({lim}): usa l'altro pulsante "
                                "per rientrare, o cambia i fine corsa in Configurazione", pos=self.position, lim=hi))
        if direction < 0 and self.position < lo:
            raise LimitError(tr("La posizione {pos} è sotto il fine corsa inferiore ({lim}): usa l'altro pulsante "
                                "per rientrare, o cambia i fine corsa in Configurazione", pos=self.position, lim=lo))

    def jog_target(self, delta: int) -> tuple[int, bool]:
        """Destinazione di uno spostamento relativo, sempre nel verso chiesto: si ferma al fine corsa
        verso cui si va e non salta mai a quello opposto (anche se la posizione ne è già fuori).
        Restituisce (destinazione, fermato_al_fine_corsa)."""
        lo, hi = self.bounds()
        pos = self.position
        target = pos + int(delta)
        self.check_direction(1 if delta > 0 else -1)
        if delta > 0:
            if hi is not None and pos >= hi:
                raise LimitError(tr("Fine corsa raggiunto"))
            if hi is not None and target > hi:
                return hi, True
        elif delta < 0:
            if pos <= lo:
                raise LimitError(tr("Fine corsa raggiunto"))
            if target < lo:
                return lo, True
        return target, False

    # ---------- API asincrona ----------
    async def connect(self) -> None:
        await asyncio.to_thread(self._connect_blocking)

    async def reopen(self, port: str) -> None:
        """Riapre la porta dopo che l'adattatore USB era sparito (lo stesso oggetto: sequenza, autofocus e
        calibrazione ne tengono un riferimento). Aprire la porta riavvia la scheda, che riprende posizione e
        impostazioni dalla EEPROM: chi chiama confronta la posizione con quella di prima."""
        def run() -> None:
            self.port = port
            self._connect_blocking()
            self.lost, self.lost_reason = False, ""
        await asyncio.to_thread(run)

    async def disconnect(self, release_coils: bool = False) -> None:
        """Chiude la porta. release_coils: spegne prima le bobine del motore (:99#, firmware build 8) senza
        cambiare l'impostazione «Bobine alimentate a motore fermo»: a motore staccato dall'app non scalda."""
        await asyncio.to_thread(self._close_blocking, release_coils)

    # firmware build 8: :99# spegne le bobine a motore fermo senza toccare l'impostazione salvata (:12x# la
    # scrive nella EEPROM); il movimento successivo le riaccende da solo
    RELEASE_BUILD = 8

    @property
    def can_release_coils(self) -> bool:
        return (self.fs_build or 0) >= self.RELEASE_BUILD

    async def poll(self, with_temp: bool = False) -> None:
        await asyncio.to_thread(self._poll_blocking, with_temp)

    # movimento sorvegliato (:96#, firmware Focus Stack build 4): il firmware si ferma da solo se il Mac
    # smette di mandare comandi per 1,5 s. Solo per il "tieni premuto": "Vai" e la sequenza usano :05#
    SUPERVISED_BUILD = 4

    @property
    def supervised(self) -> bool:
        return (self.fs_build or 0) >= self.SUPERVISED_BUILD

    async def move_to(self, pos: int, wait: bool = False, timeout: float = 600, supervised: bool = False) -> None:
        pos = self.check_move(pos)
        self._mark_commanded()
        cmd = "96" if supervised and self.supervised else "05"
        await asyncio.to_thread(self._send, f":{cmd}{pos}#")
        self.moving = True
        if wait:
            await self.wait_idle(timeout, target=pos)

    # firmware build 5: :96# durante un movimento sorvegliato sposta la meta più avanti nello stesso verso, senza
    # fermarsi. Il tieni premuto lo usa a ogni conferma della pagina: niente soste fra un tratto e l'altro.
    EXTEND_BUILD = 5

    @property
    def extendable(self) -> bool:
        return (self.fs_build or 0) >= self.EXTEND_BUILD

    async def extend_to(self, pos: int) -> None:
        """Allunga il movimento sorvegliato in corso fino a pos. Il firmware ignora la richiesta se il movimento
        è finito, è stato fermato (STOP o Mac muto) o andrebbe nell'altro verso."""
        pos = self.check_move(pos)
        self._mark_commanded()
        await asyncio.to_thread(self._send, f":96{pos}#")

    # Il firmware accetta :05# solo nel suo ciclo principale, che a volte resta occupato qualche decimo di secondo
    # (lettura della sonda di temperatura, display): letto subito dopo il comando può dire «fermo» con la posizione
    # di prima, come se il movimento fosse finito nel posto sbagliato (capitato con l'autofocus, che fa molti
    # movimenti piccoli: «Movimento terminato a 369996 invece di 369995»). Fermo ma non arrivato: si aspetta fino a
    # START_GRACE_S; se non è ancora partito si rimanda il comando una volta (mai dopo uno STOP).
    START_GRACE_S = 2.0

    async def wait_idle(self, timeout: float = 600, target: int | None = None) -> None:
        deadline = time.monotonic() + timeout
        halts = self._halts
        await asyncio.sleep(0.15)
        idle_since: float | None = None
        resent = False
        while True:
            await self.poll()
            if not self.moving:
                if target is None or self.position == target:
                    return
                now = time.monotonic()
                idle_since = idle_since or now
                if self._halts != halts or now - idle_since > self.START_GRACE_S:
                    if self._halts == halts and not resent:
                        resent = True
                        idle_since = None
                        self._mark_commanded()
                        await self._resend_move(int(target))
                        await asyncio.sleep(0.15)
                        continue
                    raise FocuserError(tr("Movimento terminato a {pos} invece di {target}", pos=self.position, target=target))
            else:
                idle_since = None
            if time.monotonic() > deadline:
                raise FocuserError(tr("Timeout movimento"))
            await asyncio.sleep(0.1)

    async def _resend_move(self, pos: int) -> None:
        await asyncio.to_thread(self._send, f":05{pos}#")

    async def halt(self) -> None:
        self._mark_commanded()   # la frenata dopo lo STOP (rampa del firmware) non è un movimento dai pulsanti
        self._halts += 1
        await asyncio.to_thread(self._send, ":27#")

    async def sync(self, pos: int) -> None:
        self._mark_commanded()   # il salto del contatore non è un movimento dai pulsanti
        await asyncio.to_thread(self._send, f":31{max(0, int(pos))}#")
        await self.poll()

    async def set_max_step(self, value: int) -> None:
        await asyncio.to_thread(self._send, f":07{int(value):06d}#")
        await asyncio.sleep(0.1)
        self.max_step = int(await asyncio.to_thread(self._value, ":08#"))

    async def read_motor(self) -> dict:
        return await asyncio.to_thread(self._read_motor_blocking)

    async def set_motor(self, name: str, value) -> dict:
        if name not in MOTOR_SETTINGS:
            raise FocuserError(tr("Impostazione motore sconosciuta: {name}", name=name))
        _, set_fmt, kind = MOTOR_SETTINGS[name]
        arg = int(bool(value)) if kind is bool else int(value)
        check_motor_value(name, arg)
        await asyncio.to_thread(self._send, set_fmt.format(arg))
        await asyncio.sleep(0.1)
        return await self.read_motor()

    def describe(self) -> dict:
        lo, hi = self.bounds()
        return {
            "connected": self.connected, "simulated": self.simulated, "port": self.port,
            "position": self.position, "moving": self.moving, "temperature": self.temperature,
            "has_temp_probe": self.has_temp_probe, "max_step": self.max_step, "firmware": self.firmware,
            "fs_build": self.fs_build, "board": self.board, "can_release_coils": self.can_release_coils,
            "motor": self.motor, "bounds": [lo, hi], "lost": self.lost,
        }


class SimulatedFocuser(MyFocuserPro2):
    """Simula motore (circa 400 passi/s), sonda di temperatura e impostazioni del firmware."""
    simulated = True
    SPEED = 400.0

    def __init__(self):
        super().__init__("simulatore")
        self._open_flag = False
        self._target = 5000
        self._pos = 5000.0
        self._t = time.monotonic()
        self.max_step = 50000
        self.firmware = "SIM"
        self.temperature = 21.5
        self.has_temp_probe = True
        self.motor = {"step_mode": 1, "speed": 2, "coil_power": True, "reverse": False,
                      "backlash_in_enabled": False, "backlash_in_steps": 0,
                      "backlash_out_enabled": False, "backlash_out_steps": 0}

    @property
    def connected(self) -> bool:
        return self._open_flag

    def _advance(self) -> None:
        now = time.monotonic()
        dt, self._t = now - self._t, now
        delta = self._target - self._pos
        step = self.SPEED * dt
        self._pos = float(self._target) if abs(delta) <= step else self._pos + step * (1 if delta > 0 else -1)
        self.position = int(round(self._pos))
        self.moving = self.position != self._target

    def simulate_button(self, delta: int) -> None:
        """Simula la pressione dei pulsanti fisici (ignora i limiti software, rispetta 0 e max)."""
        self._advance()
        self._target = max(0, min(self.max_step, self.position + delta))

    async def connect(self) -> None:
        await asyncio.sleep(0.3)
        self._open_flag = True
        self._t = time.monotonic()
        self._advance()

    @property
    def can_release_coils(self) -> bool:
        return True   # il simulatore fa come il firmware più recente

    async def disconnect(self, release_coils: bool = False) -> None:
        self._open_flag = False
        self.coils_released = release_coils

    async def poll(self, with_temp: bool = False) -> None:
        self._advance()
        self._update_commanded()
        if with_temp:
            self.temperature = round(21.5 + 0.6 * math.sin(time.time() / 300), 2)

    async def move_to(self, pos: int, wait: bool = False, timeout: float = 600, supervised: bool = False) -> None:
        pos = self.check_move(pos)
        self._mark_commanded()
        self._advance()
        self._target = pos
        self.moving = self._target != self.position
        if wait:
            await self.wait_idle(timeout, target=self._target)

    @property
    def extendable(self) -> bool:
        return True

    async def extend_to(self, pos: int) -> None:
        pos = self.check_move(pos)
        self._advance()
        ahead, wanted = self._target - self.position, pos - self.position
        if self.moving and ahead * wanted > 0 and abs(wanted) > abs(ahead):
            self._mark_commanded()
            self._target = pos

    async def halt(self) -> None:
        self._mark_commanded()
        self._halts += 1
        self._advance()
        self._target = self.position
        self._pos = float(self.position)

    async def _resend_move(self, pos: int) -> None:
        self._advance()
        self._target = pos

    async def sync(self, pos: int) -> None:
        self._mark_commanded()
        self._advance()
        self._target = self.position = max(0, int(pos))
        self._pos = float(self._target)

    async def set_max_step(self, value: int) -> None:
        self.max_step = int(value)

    async def read_motor(self) -> dict:
        return self.motor

    async def set_motor(self, name: str, value) -> dict:
        if name not in MOTOR_SETTINGS:
            raise FocuserError(tr("Impostazione motore sconosciuta: {name}", name=name))
        kind = MOTOR_SETTINGS[name][2]
        value = bool(value) if kind is bool else int(value)
        check_motor_value(name, int(value))
        self.motor[name] = value
        return self.motor
