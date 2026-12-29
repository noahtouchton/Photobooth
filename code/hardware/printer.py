"""Canon Ivy 2 mini photo printer over Bluetooth.

Uses the ivy2 library (github.com/dtgreene/ivy2, MIT), which talks to the
printer over a Bluetooth RFCOMM socket. Setup is one-time: find the printer,
pair and trust it (find_printers / pair below), then store its address.

Everything here blocks (Bluetooth scans take ~12 s, a print about a minute),
so the screens call it through tasks.run_async.
"""

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pygame

from events import PRINT_DONE
from tasks import run_async

SCAN_SECONDS = 12
_MAC = re.compile(r"^Device ((?:[0-9A-F]{2}:){5}[0-9A-F]{2}) (.+)$", re.IGNORECASE)


def library_available():
    try:
        import ivy2  # noqa: F401
        return True
    except ImportError:
        return False


def bluetooth_available():
    return shutil.which("bluetoothctl") is not None


def _run(*cmd, timeout=30):
    proc = subprocess.run(["sudo", "-n", *cmd], capture_output=True, text=True, timeout=timeout)
    return proc.returncode, (proc.stdout + proc.stderr)


def bluetooth_on():
    """Unblock the radio (Pi OS can boot with Bluetooth soft-blocked by rfkill)
    and power the adapter on."""
    for rfkill in Path("/sys/class/rfkill").glob("rfkill*"):
        try:
            if (rfkill / "type").read_text().strip() == "bluetooth" and (rfkill / "soft").read_text().strip() == "1":
                subprocess.run(["sudo", "-n", "tee", str(rfkill / "soft")], input="0", text=True,
                               capture_output=True, timeout=5)
        except OSError:
            pass
    _run("bluetoothctl", "power", "on")


def find_printers():
    """Scan for nearby Ivy printers. Returns [(mac, name)]."""
    bluetooth_on()
    _run("bluetoothctl", "--timeout", str(SCAN_SECONDS), "scan", "on", timeout=SCAN_SECONDS + 10)
    _, out = _run("bluetoothctl", "devices")
    found = []
    for line in out.splitlines():
        match = _MAC.match(line.strip())
        if match and re.search(r"printer|canon|ivy", match.group(2), re.IGNORECASE):
            found.append((match.group(1).upper(), match.group(2).strip()))
    return found


def pair(mac):
    """Pair and trust the printer. The ivy2 README turns off Secure Simple
    Pairing first, or the printer answers 'Invalid exchange'."""
    _run("btmgmt", "ssp", "off")
    code, out = _run("bluetoothctl", "pair", mac, timeout=40)
    if code != 0 and "AlreadyExists" not in out and "already" not in out.lower():
        raise RuntimeError("Pairing failed: is the printer on and close by?")
    _run("bluetoothctl", "trust", mac)


def unpair(mac):
    _run("bluetoothctl", "remove", mac)


def _friendly(exc):
    """A short message for the screen, from an ivy2 exception."""
    names = {
        "NoPaperError": "Printer is out of paper",
        "CoverOpenError": "Printer cover is open",
        "LowBatteryError": "Printer battery is low",
        "PaperJamError": "Printer paper jam",
        "WrongSmartSheetError": "Load the blue Smart Sheet",
        "PrinterBusyError": "Printer is busy",
        "ClientUnavailableError": "Printer not found: is it on?",
        "ReceiveTimeoutError": "Printer did not answer",
        "PrintTimeoutError": "Printing timed out",
    }
    if isinstance(exc, (ConnectionError, OSError, TimeoutError)):
        return "Printer not found: is it on?"
    return names.get(type(exc).__name__, f"Print failed: {exc}"[:40])


def _connect(mac):
    from ivy2 import Ivy2Printer

    bluetooth_on()
    printer = Ivy2Printer()
    printer.connect(mac)
    return printer


def get_status(mac):
    """Battery and paper state as a dict."""
    printer = _connect(mac)
    try:
        status = printer.get_status()
    finally:
        printer.disconnect()
    return {
        "battery": status[1],
        "cover_open": bool(status[3]),
        "no_paper": bool(status[4]),
        "wrong_sheet": bool(status[5]),
    }


def _prepare(photo):
    """The printer's paper is portrait (2 x 3 in). Turn landscape photos a
    quarter turn so they fill it instead of losing their sides."""
    image = pygame.image.load(str(photo))
    if image.get_width() <= image.get_height():
        return str(photo)
    rotated = pygame.transform.rotate(image, 90)
    tmp = Path(tempfile.gettempdir()) / "photobooth_print.jpg"
    pygame.image.save(rotated, str(tmp))
    return str(tmp)


def print_photo(mac, photo):
    from ivy2 import effects

    target = _prepare(photo)
    strip = Path(photo).name.startswith("STRIP")
    printer = _connect(mac)
    try:
        printer.print(target, auto_crop=not strip, wait=True,
                      process=getattr(effects, "canon_mini", None))
    finally:
        printer.disconnect()


class PrintService:
    """One print at a time, reported back with a PRINT_DONE event."""

    def __init__(self, app):
        self.app = app
        self.busy = False

    @property
    def configured(self):
        return bool(self.app.prefs["printer_mac"]) and library_available()

    def print_photo(self, photo):
        if not self.configured:
            self.app.show_toast("No printer set up: Menu > Printer")
            return
        if self.busy:
            self.app.show_toast("Already printing")
            return
        self.busy = True
        self.app.show_toast("Printing...", 4)
        run_async(PRINT_DONE, print_photo, self.app.prefs["printer_mac"], photo)

    def on_done(self, event):
        self.busy = False
        if event.error is None:
            self.app.show_toast("Printed")
        else:
            print("Print failed:", repr(event.error))
            self.app.show_toast(_friendly(event.error), 4)


friendly_error = _friendly
