"""Start the camera app.

    python main.py                  fullscreen on a Pi, a window elsewhere
    python main.py --windowed       force a window
    python main.py --camera fake    test pattern instead of a real camera
"""

import argparse
from pathlib import Path


def running_on_pi():
    try:
        return "Raspberry Pi" in Path("/proc/device-tree/model").read_text()
    except OSError:
        return False


def main():
    parser = argparse.ArgumentParser(description="Photobooth camera")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--fullscreen", action="store_true")
    group.add_argument("--windowed", action="store_true")
    parser.add_argument("--camera", default="auto", choices=["auto", "picamera2", "opencv", "fake"])
    args = parser.parse_args()

    on_pi = running_on_pi()
    fullscreen = args.fullscreen or (on_pi and not args.windowed)

    from app import App  # imported here so --help works without pygame
    App(fullscreen=fullscreen, camera=args.camera, on_pi=on_pi).run()


if __name__ == "__main__":
    main()
