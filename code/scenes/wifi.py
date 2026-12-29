"""Wi-Fi settings: list nearby networks, tap one to join, type its password on
the on-screen keyboard if it needs one."""

import pygame

import settings
import ui
from events import BUTTON_PRESSED, WIFI_RESULT
from hardware import wifi
from keyboard import Keyboard
from scenes.base import Scene
from tasks import run_async

ROW_H, ROW_GAP, LIST_TOP = 44, 4, 80
DRAG_MIN = 10  # pixels before a press counts as scrolling instead of a tap


def draw_signal(screen, right, cy, signal, color):
    """Four bars, as many lit as the signal strength deserves."""
    lit = 1 + min(3, signal // 25)
    for i in range(4):
        h = 6 + i * 4
        bar = pygame.Rect(right - (4 - i) * 7, cy + 11 - h, 5, h)
        pygame.draw.rect(screen, color if i < lit else (70, 70, 80), bar)


def draw_lock(screen, x, cy, color):
    pygame.draw.rect(screen, color, (x, cy - 2, 12, 9), border_radius=2)
    pygame.draw.arc(screen, color, (x + 2, cy - 9, 8, 12), 0, 3.15, 2)


class WifiScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.width, self.height = app.screen.get_size()
        self.wants_text = False
        self.toast_bottom = None
        self.networks = []
        self.state = "list"  # rescan() below switches to "scanning"
        self.message = ""
        self.connected, self.ip = None, None
        self.scroll = 0
        self.press_pos = None
        self.dragging = False
        self.keyboard = None
        self.target = None

        self.back_button = ui.Button((8, 6, 84, 40), "Back", self.back, size=24)
        self.rescan_button = ui.Button((self.width - 108, 6, 100, 40), "Rescan", self.rescan, size=24)
        self.cancel_button = ui.Button((8, 4, 84, 38), "Cancel", self.cancel_password, size=22)
        self.title = ui.text("Wi-Fi", 30)
        self.status_text = None
        self.labels = []

        if wifi.available():
            self.rescan()
        else:
            self.state = "message"
            self.message = "Wi-Fi setup works on the Pi only"

    # --- actions ----------------------------------------------------------------
    def rescan(self):
        if self.state in ("scanning", "connecting"):
            return
        self.state = "scanning"
        self.message = "Looking for networks..."
        run_async(WIFI_RESULT, lambda: (wifi.scan(), wifi.status()), action="scan")

    def back(self):
        self.app.change_scene("menu")

    def choose(self, net):
        if net["active"]:
            self.app.show_toast(f"Already on {net['ssid']}")
            return
        self.target = net["ssid"]
        self.connect(None)

    def connect(self, password):
        self.wants_text = False
        self.toast_bottom = None
        self.keyboard = None
        self.state = "connecting"
        self.message = f"Connecting to {self.target}..."
        run_async(WIFI_RESULT, wifi.connect, self.target, password, action="connect", had_password=bool(password))

    def ask_password(self):
        self.state = "password"
        self.wants_text = True  # let space and enter type instead of firing the shutter
        self.toast_bottom = 84  # messages over the text field, not over the keys
        self.keyboard = Keyboard(self.width, 48, self.connect)
        self.prompt = ui.text(f"Password for {self.target}", 22)

    def cancel_password(self):
        self.wants_text = False
        self.toast_bottom = None
        self.keyboard = None
        self.state = "list"

    # --- results ----------------------------------------------------------------
    def on_result(self, event):
        if event.action == "scan":
            if event.error:
                self.state = "message"
                self.message = f"Scan failed: {event.error}"
                return
            self.networks, (self.connected, self.ip) = event.result
            self.build_rows()
            self.state = "list"
        elif event.action == "connect":
            if event.error is None:
                self.app.show_toast(f"Connected to {self.target}")
                self.state = "list"
                self.rescan()
            elif isinstance(event.error, wifi.NeedsPassword):
                self.ask_password()
            else:
                self.app.show_toast(str(event.error)[:40], 3)
                self.state = "list"
                if event.had_password and str(event.error) == "Wrong password":
                    self.ask_password()

    def build_rows(self):
        self.scroll = 0
        self.labels = []
        for net in self.networks:
            color = settings.ACCENT if net["active"] else settings.WHITE
            self.labels.append(ui.text(net["ssid"][:28], 24, color))
        if self.connected:
            line = f"Connected to {self.connected}" + (f"   {self.ip}" if self.ip else "")
        else:
            line = "Not connected"
        self.status_text = ui.text(line, 20, settings.GREY)

    def row_rect(self, i):
        return pygame.Rect(8, LIST_TOP + i * (ROW_H + ROW_GAP) - self.scroll, self.width - 16, ROW_H)

    def max_scroll(self):
        content = len(self.networks) * (ROW_H + ROW_GAP)
        return max(0, content - (self.height - LIST_TOP))

    # --- scene interface -----------------------------------------------------
    def handle_event(self, event):
        if event.type == WIFI_RESULT:
            self.on_result(event)
            return
        if event.type == BUTTON_PRESSED:
            self.app.change_scene("camera")
            return
        if self.state == "password":
            if not self.cancel_button.handle_event(event):
                self.keyboard.handle_event(event)
            return
        if self.back_button.handle_event(event) or self.rescan_button.handle_event(event):
            return
        if self.state != "list":
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.press_pos = event.pos
            self.press_scroll = self.scroll
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.press_pos is not None:
            dy = event.pos[1] - self.press_pos[1]
            if abs(dy) > DRAG_MIN:
                self.dragging = True
            if self.dragging:
                self.scroll = max(0, min(self.max_scroll(), self.press_scroll - dy))
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if not self.dragging and event.pos[1] >= LIST_TOP:
                for i, net in enumerate(self.networks):
                    if self.row_rect(i).collidepoint(event.pos):
                        self.choose(net)
                        break
            self.press_pos = None
            self.dragging = False

    def update(self, dt):
        if self.keyboard is not None:
            self.keyboard.update(dt)

    def draw(self, screen):
        screen.fill(settings.BG_COLOR)
        if self.state == "password":
            self.cancel_button.draw(screen)
            screen.blit(self.prompt, self.prompt.get_rect(midleft=(102, 23)))
            self.keyboard.draw(screen)
            return

        self.back_button.draw(screen)
        self.rescan_button.draw(screen)
        screen.blit(self.title, self.title.get_rect(center=(self.width // 2, 26)))

        if self.state == "list":
            if self.status_text is not None:
                screen.blit(self.status_text, (10, 54))
            screen.set_clip(pygame.Rect(0, LIST_TOP, self.width, self.height - LIST_TOP))
            for i, net in enumerate(self.networks):
                rect = self.row_rect(i)
                if rect.bottom < LIST_TOP or rect.top > self.height:
                    continue
                pygame.draw.rect(screen, settings.PANEL, rect, border_radius=8)
                label = self.labels[i]
                screen.blit(label, label.get_rect(midleft=(rect.x + 12, rect.centery)))
                color = settings.ACCENT if net["active"] else settings.WHITE
                draw_signal(screen, rect.right - 10, rect.centery, net["signal"], color)
                if net["secure"]:
                    draw_lock(screen, rect.right - 54, rect.centery, settings.GREY)
            screen.set_clip(None)
            if not self.networks:
                msg = ui.text("No networks found", 26, settings.GREY)
                screen.blit(msg, msg.get_rect(center=(self.width // 2, self.height // 2 + 20)))
        else:
            msg = ui.text(self.message, 24, settings.GREY)
            screen.blit(msg, msg.get_rect(center=(self.width // 2, self.height // 2 + 10)))
