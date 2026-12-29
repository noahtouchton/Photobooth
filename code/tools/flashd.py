"""Flash ring helper. Runs as root (WS2812 on GPIO 12 needs it) and listens for
one-line UDP commands from the app on 127.0.0.1:5005:

    on            all LEDs white
    off           all LEDs dark
    progress N    first N LEDs dim warm white (countdown)

Install:  sudo pip3 install rpi_ws281x   (add --break-system-packages on Bookworm)
Test:     sudo python3 tools/flashd.py, then in another shell:
          echo -n on | nc -u -w0 127.0.0.1 5005
"""

import socket
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import settings  # noqa: E402

from rpi_ws281x import Color, PixelStrip  # noqa: E402

LED_PIN = 12                    # pin 32; the display covers pins 1-26 (2026-12-29)
LED_FREQ_HZ = 800000
LED_DMA = 10


def main():
    brightness = int(255 * min(settings.RING_BRIGHTNESS, 1.0))
    strip = PixelStrip(settings.RING_LED_COUNT, LED_PIN, LED_FREQ_HZ, LED_DMA, False, brightness)
    strip.begin()
    count = strip.numPixels()

    def show(lit, color):
        for i in range(count):
            strip.setPixelColor(i, color if i < lit else Color(0, 0, 0))
        strip.show()

    show(0, 0)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(settings.FLASHD_ADDRESS)
    print("flashd listening on %s:%d" % settings.FLASHD_ADDRESS, flush=True)
    try:
        while True:
            data, _ = sock.recvfrom(64)
            parts = data.decode(errors="ignore").split()
            if not parts:
                continue
            if parts[0] == "on":
                show(count, Color(255, 255, 255))
            elif parts[0] == "off":
                show(0, 0)
            elif parts[0] == "progress" and len(parts) == 2 and parts[1].isdigit():
                show(int(parts[1]), Color(90, 70, 40))
    finally:
        show(0, 0)


if __name__ == "__main__":
    main()
