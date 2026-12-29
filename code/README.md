# Camera app

Pygame app for the camera: live preview on the 480 x 320 touch screen, shutter
button on GPIO 26, 8-LED WS2812 flash ring on GPIO 12, Raspberry Pi Camera Module 3.

## How it works

| Screen | What you do |
|---|---|
| Live view (`scenes/camera_view.py`) | Shutter button takes a photo. **Menu** bottom left, last-photo thumbnail bottom right opens the gallery. |
| Shoot (`scenes/shoot.py`) | Countdown over the live view (the ring fills as it counts), then the screen goes white and the ring flashes while the photo is saved. Strip mode repeats this 4 times and stacks the frames into one image. Press the shutter again to skip the countdown, **Cancel** to stop. |
| Review (`scenes/review.py`) | Shows the result. **Keep**, the shutter button, or waiting 10 s goes back. **Delete** removes it, **Print** prints it (automatic with auto-print on). |
| Menu (`scenes/menu.py`) | 2 x 4 tiles. Tap a setting to change it: mode (single / strip), self-timer (off, 3, 5, 10 s), flash on/off, auto-print on/off. The others open Gallery, Printer, Wi-Fi, or power off. Saved to `user_settings.json`. |
| Gallery (`scenes/gallery.py`) | Tap the left/right third or swipe to browse. **Print** sends the photo to the printer, **Delete** asks twice. |
| Wi-Fi (`scenes/wifi.py`) | Nearby networks, strongest first (drag to scroll). Tap one to join; if it needs a password, an on-screen keyboard comes up. |
| Printer (`scenes/printer.py`) | **Find printer** scans Bluetooth for the Canon Ivy 2 (turn it on first), tap it to pair. **Check** shows battery and paper, **Test print** prints the newest photo, **Forget** unpairs. |

Photos go to `photos/` (full size), with screen-size copies in `photos/.previews/`
and the single frames of each strip in `photos/.parts/`.

Code map: `main.py` starts it, `app.py` runs the loop and switches scenes,
`hardware/` wraps the button, camera and flash ring, `storage.py` saves and
loads photos, `ui.py` has the touch button and drawing helpers, `settings.py`
holds every fixed number (pins, sizes, colours, timings).

## Run it on a laptop

```bash
python -m venv .venv
.venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py              # add --camera fake for the test pattern
```

Space or Enter is the shutter button, the mouse is the touch screen, M opens the
menu, G the gallery, arrow keys browse the gallery, Esc quits. With
`opencv-python` installed it uses your webcam, otherwise a moving test pattern.

## Set it up on the Pi

The Pi runs Raspberry Pi OS Lite (Trixie, no desktop). The app draws straight
to the display through KMS/DRM, so no desktop is needed. Logged in as
`photobooth` (change `/home/photobooth` in `deploy/` if your user name is
different):

```bash
sudo apt update
sudo apt install -y --no-install-recommends python3-picamera2 python3-pygame \
    python3-gpiozero python3-lgpio python3-venv python3-dev gcc git
git clone --filter=blob:none --sparse https://github.com/noahtouchton/Photobooth.git ~/Photobooth
cd ~/Photobooth && git sparse-checkout set code && cd code
python3 -m venv --system-site-packages .venv   # so the venv sees the apt packages
.venv/bin/python main.py
```

`--system-site-packages` matters: picamera2 only installs through apt, and the
apt pygame is built against the system SDL, which has the KMS/DRM driver.

If the picture is upside down or mirrored wrong, change `CAMERA_HFLIP` /
`CAMERA_VFLIP` in `settings.py`. `rpicam-hello --list-cameras` should list the
camera; if it says "No cameras available", check the ribbon (contacts toward
the board at the camera end, blue stiffener toward the USB ports at the Pi).

### Flash ring

The ring needs root, so a small helper drives it and the app talks to it over
UDP. The helper gets its own venv in `/opt/flashd`. GPIO 12's PWM is shared
with analog audio, so audio is turned off (needs a reboot):

```bash
sudo python3 -m venv /opt/flashd
sudo /opt/flashd/bin/pip install rpi_ws281x
sudo sed -i 's/^dtparam=audio=on/dtparam=audio=off/' /boot/firmware/config.txt
sudo cp deploy/flashd.service /etc/systemd/system/
sudo systemctl enable --now flashd
```

Test: `echo -n on | nc -u -w0 127.0.0.1 5005`, then `off`. Brightness is
capped at 30% in `settings.py` (`RING_BRIGHTNESS`) to stay inside what the
power bank can supply. Without the helper the app still works, just with no ring.

### Printer (Canon Ivy 2)

The printer is driven by [ivy2](https://github.com/dtgreene/ivy2) (MIT), which
talks to it over a Bluetooth RFCOMM socket. Install it into the app's venv:

```bash
.venv/bin/pip install "git+https://github.com/dtgreene/ivy2.git"
```

Then on the camera: Menu, Printer, Find printer (printer switched on), tap it.
Pairing turns off Secure Simple Pairing first (`btmgmt ssp off`), as the ivy2
README says the printer needs. Landscape photos are turned a quarter turn to
fill the portrait 2 x 3 in paper; strips are printed whole.

### Wi-Fi

The Wi-Fi screen uses NetworkManager (`nmcli`) through `sudo`, so the
`photobooth` user needs password-free sudo:
`/etc/sudoers.d/010_photobooth-nopasswd` containing
`photobooth ALL=(ALL) NOPASSWD: ALL`. Power off needs it too.

### Start on boot

```bash
sudo cp deploy/photobooth.service /etc/systemd/system/
sudo systemctl enable --now photobooth
```

Logs: `journalctl -u photobooth -f`. Restart after an update:
`git pull && sudo systemctl restart photobooth`. **Power off** in the menu
shuts the Pi down cleanly. Do that before switching off the bank, or the SD
card can corrupt.

(On a Pi with the desktop instead of Lite, use `deploy/photobooth.desktop` in
`~/.config/autostart/` instead of the service.)