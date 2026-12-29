"""Settings menu. Tap a row to change it; changes are saved straight away.
The shutter button goes back to the live view."""

import pygame

import settings
import ui
from events import BUTTON_PRESSED, FLASH_TEST_END
from scenes.base import Scene
from user_settings import MODE_NAMES, MODES


def next_in(choices, current):
    """The item after current in choices, wrapping around at the end."""
    return choices[(choices.index(current) + 1) % len(choices)]


class MenuScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        width, height = app.screen.get_size()
        self.confirming = False

        self.back_button = ui.Button((8, 6, 84, 40), "Back", self.back, size=24)
        self.title = ui.text("Settings", 30)

        row_h, gap, top = 46, 6, 54
        row_w = width - 16

        def row(i):
            return (8, top + i * (row_h + gap), row_w, row_h)

        self.mode_row = ui.Button(row(0), "", self.toggle_mode)
        self.timer_row = ui.Button(row(1), "", self.toggle_timer)
        self.flash_row = ui.Button(row(2), "", self.toggle_flash)
        self.gallery_row = ui.Button(row(3), "Gallery", lambda: app.change_scene("gallery"))
        power_label = "Power off" if app.on_pi else "Quit"
        self.power_row = ui.Button(row(4), power_label, self.ask_power_off, color=settings.DANGER)
        self.rows = [self.mode_row, self.timer_row, self.flash_row, self.gallery_row, self.power_row]
        self.refresh_labels()

        # power-off confirmation
        self.confirm_text = ui.text(f"{power_label}?", 36)
        self.confirm_yes = ui.Button((width // 2 + 8, height // 2 + 10, 140, 50), power_label,
                                     app.request_power_off, color=settings.DANGER)
        self.confirm_no = ui.Button((width // 2 - 148, height // 2 + 10, 140, 50), "Cancel",
                                    self.cancel_power_off)

    def refresh_labels(self):
        prefs = self.app.prefs
        self.mode_row.set_label(f"Mode: {MODE_NAMES[prefs['mode']]}")
        timer = f"{prefs['timer']} s" if prefs["timer"] else "Off"
        self.timer_row.set_label(f"Self-timer: {timer}")
        self.flash_row.set_label(f"Flash: {'On' if prefs['flash'] else 'Off'}")

    def toggle_mode(self):
        self.app.prefs["mode"] = next_in(MODES, self.app.prefs["mode"])
        self.refresh_labels()

    def toggle_timer(self):
        self.app.prefs["timer"] = next_in(settings.TIMER_CHOICES, self.app.prefs["timer"])
        self.refresh_labels()

    def toggle_flash(self):
        self.app.prefs["flash"] = not self.app.prefs["flash"]
        self.refresh_labels()
        if self.app.prefs["flash"]:  # short blink so you can see it works
            self.app.flash.on()
            pygame.time.set_timer(FLASH_TEST_END, 300, 1)

    def ask_power_off(self):
        self.confirming = True

    def cancel_power_off(self):
        self.confirming = False

    def back(self):
        self.app.change_scene("camera")

    def handle_event(self, event):
        if event.type == FLASH_TEST_END:
            self.app.flash.off()
        elif event.type == BUTTON_PRESSED:
            self.back()
        elif self.confirming:
            if not self.confirm_yes.handle_event(event):
                self.confirm_no.handle_event(event)
        else:
            if self.back_button.handle_event(event):
                return
            for button in self.rows:
                if button.handle_event(event):
                    return

    def draw(self, screen):
        screen.fill(settings.BG_COLOR)
        self.back_button.draw(screen)
        screen.blit(self.title, self.title.get_rect(center=(screen.get_width() // 2, 26)))
        for button in self.rows:
            button.draw(screen)
        if self.confirming:
            area = screen.get_rect()
            ui.panel(screen, area, settings.BLACK, alpha=210, radius=0)
            screen.blit(self.confirm_text, self.confirm_text.get_rect(center=(area.centerx, area.centery - 30)))
            self.confirm_yes.draw(screen)
            self.confirm_no.draw(screen)

    def on_exit(self):
        self.app.flash.off()
