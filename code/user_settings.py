"""Choices the user makes in the on-screen menu, saved to a JSON file so they
survive a reboot."""

import json

import settings

MODES = ["single", "strip"]
MODE_NAMES = {"single": "Single", "strip": f"Strip x{settings.STRIP_SHOTS}"}

DEFAULTS = {
    "mode": "single",
    "timer": 3,      # seconds; 0 = shoot as soon as the button is pressed
    "flash": True,
    "auto_print": False,  # print every photo as soon as it is taken
    "printer_mac": None,  # Bluetooth address of the paired Canon Ivy 2
    "printer_name": "",
}


class UserSettings:
    def __init__(self, path=settings.USER_SETTINGS_FILE):
        self.path = path
        self.values = dict(DEFAULTS)
        try:
            saved = json.loads(self.path.read_text())
            for key in DEFAULTS:
                if key in saved:
                    self.values[key] = saved[key]
        except (OSError, ValueError):
            pass  # first run or a damaged file: use the defaults
        if self.values["mode"] not in MODES:
            self.values["mode"] = DEFAULTS["mode"]
        if self.values["timer"] not in settings.TIMER_CHOICES:
            self.values["timer"] = DEFAULTS["timer"]

    def __getitem__(self, key):
        return self.values[key]

    def __setitem__(self, key, value):
        self.values[key] = value
        self.save()

    def save(self):
        try:
            self.path.write_text(json.dumps(self.values, indent=2))
        except OSError as exc:
            print("Could not save settings:", exc)
