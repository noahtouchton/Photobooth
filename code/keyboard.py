"""On-screen keyboard for typing a Wi-Fi password on the touch screen.

Fills the screen below `top`: a text field, then five rows of keys. Every row
is 10 units wide; letters are 1 unit, the special keys share what is left.
A physical keyboard also works (handy on a laptop).
"""

import pygame

import settings
import ui

LAYERS = {
    "lower": ["1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm"],
    "upper": ["1234567890", "QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"],
    "symbols": ["1234567890", "!@#$%^&*()", "-_=+;:'\"/?", "~`\\|{}[]"],
}
PRESS_FLASH = 0.12  # seconds a tapped key stays lit


class Keyboard:
    def __init__(self, width, top, on_submit, submit_label="Join"):
        self.on_submit = on_submit
        self.submit_label = submit_label
        self.text = ""
        self.masked = True
        self.layer = "lower"
        self.field = pygame.Rect(8, top, width - 16, 40)
        self.keys_top = top + 46
        self.width = width
        self.pressed = None
        self.pressed_left = 0.0
        self.layout()

    # --- layout --------------------------------------------------------------
    def layout(self):
        """Build self.keys: a list of (rect, label, action) for the current layer."""
        unit = (self.width - 4) / 10
        row_h, gap = 40, 4
        rows = LAYERS[self.layer]
        self.keys = []

        def add_row(y, items):
            # items: list of (label, action, width_in_units); centered if short
            total = sum(w for _, _, w in items)
            x = 2 + (10 - total) * unit / 2
            for label, action, w in items:
                rect = pygame.Rect(round(x) + 1, y, round(w * unit) - 2, row_h)
                self.keys.append((rect, label, action))
                x += w * unit

        y = self.keys_top
        for i, chars in enumerate(rows):
            items = [(c, ("char", c), 1) for c in chars]
            if i == 3:
                side = (10 - len(chars)) / 2
                shift_label = "abc" if self.layer == "upper" else ("ABC" if self.layer == "symbols" else "Shift")
                items = [(shift_label, ("shift",), side)] + items + [("Del", ("back",), side)]
            add_row(y, items)
            y += row_h + gap
        mode_label = "abc" if self.layer == "symbols" else "?123"
        add_row(y, [
            (mode_label, ("symbols",), 1.5),
            (",", ("char", ","), 1),
            ("space", ("char", " "), 3),
            (".", ("char", "."), 1),
            ("Show" if self.masked else "Hide", ("mask",), 1.5),
            (self.submit_label, ("submit",), 2),
        ])
        self.labels = {label: ui.text(label, 22 if len(label) == 1 else 18) for _, label, _ in self.keys}

    # --- input ---------------------------------------------------------------
    def press(self, action):
        kind = action[0]
        if kind == "char":
            if len(self.text) < 63:  # WPA passphrases are at most 63 characters
                self.text += action[1]
            if self.layer == "upper":
                self.layer = "lower"  # shift applies to one letter
                self.layout()
        elif kind == "back":
            self.text = self.text[:-1]
        elif kind == "shift":
            self.layer = "lower" if self.layer != "lower" else "upper"
            self.layout()
        elif kind == "symbols":
            self.layer = "lower" if self.layer == "symbols" else "symbols"
            self.layout()
        elif kind == "mask":
            self.masked = not self.masked
            self.layout()
        elif kind == "submit":
            self.on_submit(self.text)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            for rect, label, action in self.keys:
                if rect.collidepoint(event.pos):
                    self.pressed, self.pressed_left = rect, PRESS_FLASH
                    self.press(action)
                    return True
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.press(("back",))
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.press(("submit",))
            elif event.unicode and event.unicode.isprintable():
                self.press(("char", event.unicode))
            return True
        return False

    def update(self, dt):
        self.pressed_left = max(0.0, self.pressed_left - dt)

    # --- drawing -------------------------------------------------------------
    def draw(self, screen):
        pygame.draw.rect(screen, settings.WHITE, self.field, border_radius=8)
        shown = "*" * len(self.text) if self.masked else self.text
        caret = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
        field_text = ui.text(shown + caret, 26, settings.BG_COLOR)
        # keep the end of a long password visible
        clip = field_text.get_rect(midleft=(self.field.x + 10, self.field.centery))
        if clip.width > self.field.width - 20:
            clip.right = self.field.right - 10
        screen.set_clip(self.field.inflate(-8, 0))
        screen.blit(field_text, clip)
        screen.set_clip(None)

        for rect, label, action in self.keys:
            lit = self.pressed_left > 0 and rect == self.pressed
            if action[0] == "submit":
                color = settings.ACCENT
            elif lit:
                color = settings.GREY
            else:
                color = settings.PANEL
            pygame.draw.rect(screen, color, rect, border_radius=6)
            label_surface = self.labels[label]
            if action[0] == "submit":
                label_surface = ui.text(label, 18, settings.BG_COLOR)
            screen.blit(label_surface, label_surface.get_rect(center=rect.center))
