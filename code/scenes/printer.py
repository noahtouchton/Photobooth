"""Printer setup: find the Canon Ivy 2 over Bluetooth, pair it, check its
battery and paper, or forget it."""

import pygame

import settings
import ui
from events import BUTTON_PRESSED, PRINTER_RESULT
from hardware import printer
from scenes.base import Scene
from tasks import run_async


class PrinterScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.width, self.height = app.screen.get_size()
        self.state = "idle"       # idle, searching, pairing, checking, results
        self.found = []
        self.result_buttons = []
        self.status_line = ""

        self.back_button = ui.Button((8, 6, 84, 40), "Back", lambda: app.change_scene("menu"), size=24)
        self.title = ui.text("Printer", 30)
        half = (self.width - 24) // 2
        y = self.height - 108
        self.find_button = ui.Button((8, y, half, 46), "Find printer", self.search)
        self.check_button = ui.Button((16 + half, y, half, 46), "Check", self.check)
        self.test_button = ui.Button((8, y + 54, half, 46), "Test print", self.test_print)
        self.forget_button = ui.Button((16 + half, y + 54, half, 46), "Forget", self.forget,
                                       color=settings.DANGER)

        if not printer.library_available():
            self.status_line = "Printer support (ivy2) is not installed"
        elif not printer.bluetooth_available():
            self.status_line = "Bluetooth setup works on the Pi only"

    @property
    def mac(self):
        return self.app.prefs["printer_mac"]

    def ready(self):
        return printer.library_available() and printer.bluetooth_available() and self.state == "idle"

    # --- actions ----------------------------------------------------------------
    def search(self):
        if not self.ready():
            return
        self.state = "searching"
        run_async(PRINTER_RESULT, printer.find_printers, action="find")

    def check(self):
        if not self.ready() or not self.mac:
            return
        self.state = "checking"
        run_async(PRINTER_RESULT, printer.get_status, self.mac, action="status")

    def choose(self, mac, name):
        self.state = "pairing"
        self.pairing_name = name
        run_async(PRINTER_RESULT, printer.pair, mac, action="pair", mac=mac, name=name)

    def test_print(self):
        from storage import list_photos

        photos = list_photos()
        if not self.mac:
            self.app.show_toast("Find a printer first")
        elif not photos:
            self.app.show_toast("Take a photo first")
        else:
            self.app.printer.print_photo(photos[0])

    def forget(self):
        if self.mac and printer.bluetooth_available():
            run_async(PRINTER_RESULT, printer.unpair, self.mac, action="forget")
        self.app.prefs["printer_mac"] = None
        self.app.prefs["printer_name"] = ""
        self.status_line = ""
        self.app.show_toast("Printer forgotten")

    # --- results ----------------------------------------------------------------
    def on_result(self, event):
        if event.action == "find":
            self.state = "idle"
            if event.error:
                self.app.show_toast("Bluetooth scan failed")
                print("Printer scan failed:", repr(event.error))
                return
            self.found = event.result
            if not self.found:
                self.app.show_toast("No printer found: is it on?", 3)
                return
            self.state = "results"
            self.result_buttons = []
            for i, (mac, name) in enumerate(self.found[:4]):
                rect = (8, 96 + i * 50, self.width - 16, 44)
                self.result_buttons.append(
                    ui.Button(rect, name[:30], lambda m=mac, n=name: self.choose(m, n), size=22))
        elif event.action == "pair":
            self.state = "idle"
            if event.error:
                self.app.show_toast(str(event.error)[:40], 4)
                return
            self.app.prefs["printer_mac"] = event.mac
            self.app.prefs["printer_name"] = event.name
            self.app.show_toast("Printer ready")
        elif event.action == "status":
            self.state = "idle"
            if event.error:
                self.status_line = printer.friendly_error(event.error)
                return
            s = event.result
            paper = "No paper" if s["no_paper"] else ("Cover open" if s["cover_open"] else "Paper OK")
            self.status_line = f"Battery {s['battery']}%   |   {paper}"

    # --- scene interface -----------------------------------------------------
    def handle_event(self, event):
        if event.type == PRINTER_RESULT:
            self.on_result(event)
        elif event.type == BUTTON_PRESSED:
            self.app.change_scene("camera")
        elif self.back_button.handle_event(event):
            pass
        elif self.state == "results":
            for button in self.result_buttons:
                if button.handle_event(event):
                    return
            if event.type == pygame.MOUSEBUTTONUP:
                self.state = "idle"  # tapped outside the list: close it
        elif self.state == "idle":
            for button in (self.find_button, self.check_button, self.test_button, self.forget_button):
                if button.handle_event(event):
                    return

    def draw(self, screen):
        screen.fill(settings.BG_COLOR)
        self.back_button.draw(screen)
        screen.blit(self.title, self.title.get_rect(center=(self.width // 2, 26)))
        cx = self.width // 2

        if self.state == "results":
            hint = ui.text("Tap your printer", 22, settings.GREY)
            screen.blit(hint, hint.get_rect(center=(cx, 72)))
            for button in self.result_buttons:
                button.draw(screen)
            return

        name = self.app.prefs["printer_name"] or ("Printer " + self.mac if self.mac else "No printer set up")
        screen.blit(ui.text(name, 26), ui.text(name, 26).get_rect(center=(cx, 80)))
        if self.mac:
            mac = ui.text(self.mac, 18, settings.GREY)
            screen.blit(mac, mac.get_rect(center=(cx, 106)))

        busy = {"searching": "Searching... turn the printer on",
                "pairing": "Pairing...",
                "checking": "Asking the printer..."}.get(self.state)
        line = busy or self.status_line
        if line:
            text = ui.text(line, 22, settings.ACCENT if busy else settings.GREY)
            screen.blit(text, text.get_rect(center=(cx, 146)))

        for button in (self.find_button, self.check_button, self.test_button, self.forget_button):
            button.draw(screen)
