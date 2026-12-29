"""The WS2812 flash ring.

Driving WS2812 LEDs from GPIO 18 needs root, and the app should not run as
root, so the LEDs are driven by a small helper (tools/flashd.py) that runs as a
root service. This class sends it one-line UDP commands. If the helper is not
running the packets are simply dropped, so the app works without a ring.
"""

import socket

import settings


class FlashRing:
    def __init__(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setblocking(False)
        self._last = None

    def _send(self, command):
        if command == self._last:  # don't repeat the same command every frame
            return
        self._last = command
        try:
            self.sock.sendto(command.encode(), settings.FLASHD_ADDRESS)
        except OSError:
            pass

    def on(self):
        self._send("on")

    def off(self):
        self._send("off")

    def progress(self, fraction):
        """Light part of the ring, 0.0 to 1.0, as a countdown indicator."""
        leds = round(max(0.0, min(1.0, fraction)) * settings.RING_LED_COUNT)
        self._send(f"progress {leds}")

    def close(self):
        self.off()
        self.sock.close()
